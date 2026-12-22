#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- benchmark of the encoders (hit@k, MRR, AP).
# Paper section: 3.3, 4.1.  Part of step 2 of the pipeline (see README.md).
r"""
evaluate_baselines.py -- compare embedding models on the ESCO ground truth built by build_esco_pairs.py.

Two tasks, both on skills the models have NEVER been trained on (the test split):
  1. Synonym retrieval: query = an alternative label of a skill; the candidates are the preferred labels of all skills of
     the split. Metrics: Hit@1, Hit@5, Hit@10, MRR (higher is better).
  2. Related-skill ranking: pairs of skills from the same ESCO group (label 1) vs. other skills (label 0).
     Metric: Average Precision of the cosine similarity; reported for all negatives, hard negatives only, easy negatives only.
Each retrieval metric is reported for all queries, for healthcare vocabulary skills only, and for the HARD queries that share no word
with the gold label (these cannot be solved by lexical overlap, so they show what an embedding adds beyond BM25).

Models (--models name=huggingface_id, add :cls for CLS pooling, default is mean pooling). The special name `bm25` is a
lexical baseline (no neural model). A model that cannot be downloaded is skipped with a message.
Fine-tuned models are added with --models mymodel=data/work/models/<saved model>.

Run:   python scripts/2_encoders/evaluate_baselines.py                    (test split, all default models)
       python scripts/2_encoders/evaluate_baselines.py --split dev --models bm25 minilm=sentence-transformers/all-MiniLM-L6-v2
       python scripts/2_encoders/evaluate_baselines.py --max-queries 3000   (faster, random subset of queries)
"""
import argparse, csv, math, random, re, time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from escobio.paths import WORK, ESCO

REV = WORK
DEFAULT_MODELS = [
    "bm25",
    "minilm=sentence-transformers/all-MiniLM-L6-v2",
    "multilingual_minilm=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    "biobert=dmis-lab/biobert-base-cased-v1.1",
    "pubmedbert=microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext",
    "sapbert=cambridgeltl/SapBERT-from-PubMedBERT-fulltext:cls",
    "jobbert_v2=TechWolf/JobBERT-v2",
    "escoxlmr=jjzha/esco-xlm-roberta-large",
]


# ---------------------------------------------------------------- scorers -------------------------------------------
class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.tok = lambda s: re.findall(r"\w+", s.lower())
        self.docs = [self.tok(d) for d in docs]
        self.N, self.k1, self.b = len(docs), k1, b
        self.avg = sum(len(d) for d in self.docs) / max(self.N, 1)
        df = Counter(t for d in self.docs for t in set(d))
        self.idf = {t: math.log(1 + (self.N - n + 0.5) / (n + 0.5)) for t, n in df.items()}
        self.tf = [Counter(d) for d in self.docs]
        self.inv = defaultdict(list)
        for i, c in enumerate(self.tf):
            for t in c:
                self.inv[t].append(i)

    def scores(self, q):
        s = np.zeros(self.N, dtype=np.float32)
        for t in set(self.tok(q)):
            for i in self.inv.get(t, ()):
                f = self.tf[i][t]
                s[i] += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(self.docs[i]) / self.avg))
        return s


def local_copy_with_model_type(path, model_type="bert"):
    """Some repositories (e.g. dmis-lab/biobert-*) have a config.json without `model_type`, which current versions of
    transformers refuse to load. Download the repository, add the missing key to the LOCAL copy and return its folder."""
    import json, os
    folder = path if os.path.isdir(path) else None
    if folder is None:
        from huggingface_hub import snapshot_download
        folder = snapshot_download(path)
    cfg_file = os.path.join(folder, "config.json")
    with open(cfg_file, encoding="utf-8") as f:
        cfg = json.load(f)
    if "model_type" not in cfg:
        cfg["model_type"] = model_type
        os.chmod(cfg_file, 0o666)
        with open(cfg_file, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
        print(f"  (added model_type={model_type!r} to the local copy of {path})")
    return folder


def load_encoder(spec_id, device):
    from sentence_transformers import SentenceTransformer, models
    cls = spec_id.endswith(":cls")
    path = spec_id[:-4] if cls else spec_id

    def build(p):
        if cls:
            tr = models.Transformer(p, max_seq_length=64)
            dim = tr.get_embedding_dimension() if hasattr(tr, "get_embedding_dimension") else tr.get_word_embedding_dimension()
            return SentenceTransformer(modules=[tr, models.Pooling(dim, pooling_mode="cls")], device=device)
        return SentenceTransformer(p, device=device)

    try:
        return build(path)
    except ValueError as e:
        if "model_type" not in str(e):
            raise
        return build(local_copy_with_model_type(path))


def encode(model, texts, batch):
    return np.asarray(model.encode(texts, batch_size=batch, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False))


# ---------------------------------------------------------------- metrics -------------------------------------------
def retrieval_metrics(ranks):
    r = np.asarray(ranks)
    if len(r) == 0:
        return {}
    return {"hit@1": float((r <= 1).mean()), "hit@5": float((r <= 5).mean()), "hit@10": float((r <= 10).mean()),
            "mrr": float((1.0 / r).mean()), "n": int(len(r))}


def average_precision(labels, scores):
    labels, scores = np.asarray(labels), np.asarray(scores)
    if labels.sum() == 0:
        return float("nan")
    order = np.argsort(-scores, kind="stable")
    y = labels[order]
    prec = np.cumsum(y) / (np.arange(len(y)) + 1)
    return float((prec * y).sum() / y.sum())


def evaluate_scores_matrix(sim, gold_idx):
    """sim: queries x pool similarity; rank of the gold candidate (1 = best); ties count against the model"""
    g = sim[np.arange(len(gold_idx)), gold_idx]
    return (sim > g[:, None]).sum(axis=1) + 1


def run_model(name, encode_fn, bm25, pool_texts, queries, gold_idx, hc_mask, rel, batch, nov_mask):
    t0 = time.time()
    res = []
    ranks = np.zeros(len(queries), dtype=int)
    if bm25 is not None:
        for i, q in enumerate(queries):
            s = bm25.scores(q)
            ranks[i] = (s > s[gold_idx[i]]).sum() + 1
        rel_scores = None
    else:
        P = encode_fn(pool_texts)
        Q = encode_fn(queries)
        for s0 in range(0, len(queries), 2048):
            sim = Q[s0:s0 + 2048] @ P.T
            ranks[s0:s0 + 2048] = evaluate_scores_matrix(sim, gold_idx[s0:s0 + 2048])
        texts = sorted(set(rel["text_a"]) | set(rel["text_b"]))
        E = dict(zip(texts, encode_fn(texts)))
        rel_scores = np.array([float(E[a] @ E[b]) for a, b in zip(rel["text_a"], rel["text_b"])])
    for subset, mask in (("all", np.ones(len(queries), bool)), ("healthcare", hc_mask),
                         ("no shared word with gold", nov_mask)):
        m = retrieval_metrics(ranks[mask])
        res.append((name, "synonym_retrieval", subset, m))
    if rel_scores is not None:
        lab, kind = rel["label"].to_numpy(), rel["kind"].to_numpy()
        for sub, keep in (("all negatives", np.ones(len(lab), bool)), ("hard negatives", kind != "easy_neg"),
                          ("easy negatives", kind != "hard_neg")):
            res.append((name, "related_AP", sub, {"ap": average_precision(lab[keep], rel_scores[keep])}))
    print(f"  {name}: done in {time.time() - t0:.0f}s")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs-dir", default=str(REV / "esco_pairs"))
    ap.add_argument("--out-dir", default=str(REV / "esco_results"))
    ap.add_argument("--split", default="test", choices=["dev", "test"])
    ap.add_argument("--models", nargs="*", default=DEFAULT_MODELS)
    ap.add_argument("--max-queries", type=int, default=0)
    ap.add_argument("--max-related", type=int, default=0, help="subsample related pairs (0 = all)")
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--device", default=None)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--tag", default="", help="added to the output file name, e.g. _biobert, so an earlier result is not overwritten")
    a = ap.parse_args()
    d, out = Path(a.pairs_dir), Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    sk = pd.read_csv(d / "esco_skills_split.csv", dtype={"id": str}).fillna("")
    sk = sk[sk.split == a.split].reset_index(drop=True)
    pool_texts = sk["label"].tolist()
    pos = {i: k for k, i in enumerate(sk["id"])}
    hc = dict(zip(sk["id"], sk["healthcare"]))
    q = pd.read_csv(d / f"retrieval_{a.split}.csv", dtype=str).fillna("")
    if a.max_queries and len(q) > a.max_queries:
        q = q.sample(a.max_queries, random_state=a.seed).reset_index(drop=True)
    queries = q["query"].tolist()
    gold_idx = np.array([pos[g] for g in q["gold_id"]])
    hc_mask = np.array([hc[g] == 1 for g in q["gold_id"]])
    tok = lambda x: set(re.findall(r"\w+", x.lower()))
    nov_mask = np.array([not (tok(qq) & tok(pool_texts[g])) for qq, g in zip(queries, gold_idx)])
    rel = pd.read_csv(d / f"related_pairs_{a.split}.csv", dtype={"label": int}).fillna("")
    if a.max_related and len(rel) > a.max_related:
        rel = rel.sample(a.max_related, random_state=a.seed).reset_index(drop=True)
    print(f"split {a.split}: pool {len(pool_texts):,} skills; {len(queries):,} queries ({int(hc_mask.sum()):,} healthcare, "
          f"{int(nov_mask.sum()):,} with no word shared with the gold label); "
          f"{len(rel):,} related pairs")

    results = []
    for spec in a.models:
        name, _, mid = spec.partition("=")
        try:
            if name == "bm25":
                results += run_model(name, None, BM25(pool_texts), pool_texts, queries, gold_idx, hc_mask, rel, a.batch, nov_mask)
            else:
                m = load_encoder(mid, a.device)
                results += run_model(name, lambda t, m=m: encode(m, t, a.batch), None, pool_texts, queries, gold_idx, hc_mask, rel, a.batch, nov_mask)
        except Exception as e:
            print(f"  {name}: SKIPPED ({type(e).__name__}: {str(e)[:150]})")

    rows = [["model", "task", "subset", "hit@1", "hit@5", "hit@10", "mrr", "ap", "n"]]
    for name, task, sub, m in results:
        rows.append([name, task, sub] + [round(m[k], 4) if k in m else "" for k in ("hit@1", "hit@5", "hit@10", "mrr", "ap")] + [m.get("n", "")])
    fn = out / f"baselines_{a.split}{a.tag}.csv"
    with open(fn, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    print("\n" + "\n".join(" | ".join(str(x) for x in r) for r in rows))
    print("Written:", fn)


if __name__ == "__main__":
    main()