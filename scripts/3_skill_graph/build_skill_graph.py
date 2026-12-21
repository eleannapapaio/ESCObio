#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- demand-supply skill graph and the annotation sheet for tau.
# Paper section: 3.4.  Part of step 4 of the pipeline (see README.md).
r"""
build_skill_graph.py -- bipartite demand-supply skill graph (Step 4) and the material to validate it.

Design:
  * nodes      : demand skills D and supply skills S (the healthcare vocabularies), labels = ESCO preferred labels
  * edge       : identical label, or cosine(e_d, e_s) >= tau with the encoder chosen by --graph-model
                 (the paper uses --graph-model syn: MiniLM fine-tuned on ESCO synonyms, and tau = 0.75)
  * tau        : the graph files use --tau. An F1 search on the ESCO development pairs is written to tau_selection.csv for
                 reference only; the paper's tau comes from the annotated pairs (analyze_annotation.py, tau_for_model.py)
  * mismatch   : m_d = min(1, (1 - max_s cos(e_d, e_s)) / (1 - tau)); 0 = identical supply skill, 1 = isolated (pure gap)
  * validation : an annotation sheet. Demand skills without an identical supply label; for each, the top-1 supply
                 neighbour proposed by BM25, raw MiniLM, MiniLM fine-tuned on synonyms and MiniLM fine-tuned on
                 synonyms + relatedness, pooled, de-duplicated and shuffled so the annotator does not know which method
                 gave which pair.

Inputs (CSV with a column holding the skill label; optional frequency column):
  --demand  demand_skills.csv      --supply  supply_skills.csv      (--label-col / --count-col to name the columns)
Models:
  --model-full  path of the model fine-tuned on synonyms + relatedness
  --model-syn   path of the model fine-tuned on synonyms only   (builds the graph with --graph-model syn)
  --model-raw   default sentence-transformers/all-MiniLM-L6-v2

Run (from the repository root):
  python scripts/4_skill_graph/build_skill_graph.py --demand data/work/skills_vocabulary_demand.csv
         --supply data/work/skills_vocabulary_supply.csv --model-full data/work/models/minilm_ft_s13
         --model-syn data/work/models/minilm_ft_syn_s13 --graph-model syn --out-dir data/work/graph_results_occ
Writes into data/work/graph_results_occ: tau_selection.csv, graph_grid.csv, graph_edges.csv, mismatch_scores.csv,
annotation_sheet.csv (give this to the annotator), annotation_key.csv (keep it hidden until the judgements are done).
"""
import argparse, math, re, random
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from escobio.paths import WORK, ESCO

REV = WORK


# ---------------------------------------------------------------- helpers
def read_vocab(path, label_col, count_col):
    df = pd.read_csv(path, dtype=str).fillna("")
    if label_col is None:
        for c in ("label", "preferred_label", "preferredLabel", "skill", "name", "skill_label"):
            if c in df.columns:
                label_col = c
                break
        else:
            label_col = df.columns[0]
    out = pd.DataFrame({"label": df[label_col].str.strip()})
    out["count"] = pd.to_numeric(df[count_col], errors="coerce").fillna(0) if count_col and count_col in df.columns else 0
    out = out[out.label != ""].drop_duplicates("label").reset_index(drop=True)
    return out


def encode(model, texts, batch=64):
    return np.asarray(model.encode(list(texts), batch_size=batch, normalize_embeddings=True,
                                   convert_to_numpy=True, show_progress_bar=False))


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.tok = lambda s: re.findall(r"\w+", s.lower())
        self.docs = [self.tok(d) for d in docs]
        self.N, self.k1, self.b = len(docs), k1, b
        self.avg = sum(len(d) for d in self.docs) / max(self.N, 1)
        df = Counter(t for d in self.docs for t in set(d))
        self.idf = {t: math.log(1 + (self.N - n + 0.5) / (n + 0.5)) for t, n in df.items()}
        self.tf = [Counter(d) for d in self.docs]

    def top1(self, q):
        s = np.zeros(self.N, dtype=np.float32)
        for t in set(self.tok(q)):
            if t not in self.idf:
                continue
            for i, c in enumerate(self.tf):
                f = c.get(t, 0)
                if f:
                    s[i] += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(self.docs[i]) / self.avg))
        return (int(s.argmax()), float(s.max())) if s.max() > 0 else (None, 0.0)


def choose_tau(model, pairs_dir, grid):
    """F1 of 'cosine >= tau' for related (label 1) vs unrelated (label 0) ESCO pairs of the dev split"""
    rel = pd.read_csv(Path(pairs_dir) / "related_pairs_dev.csv", dtype={"label": int}).fillna("")
    texts = sorted(set(rel.text_a) | set(rel.text_b))
    E = dict(zip(texts, encode(model, texts)))
    cos = np.array([float(E[a] @ E[b]) for a, b in zip(rel.text_a, rel.text_b)])
    y = rel.label.to_numpy()
    kind = rel.kind.to_numpy()
    rows = []
    for tau in grid:
        for name, keep in (("all negatives", np.ones(len(y), bool)), ("hard negatives", kind != "easy_neg")):
            pred = cos[keep] >= tau
            tp = int((pred & (y[keep] == 1)).sum())
            fp = int((pred & (y[keep] == 0)).sum())
            fn = int((~pred & (y[keep] == 1)).sum())
            p = tp / (tp + fp) if tp + fp else 0.0
            r = tp / (tp + fn) if tp + fn else 0.0
            rows.append(dict(tau=round(float(tau), 3), negatives=name, precision=round(p, 4), recall=round(r, 4),
                             f1=round(2 * p * r / (p + r), 4) if p + r else 0.0))
    return pd.DataFrame(rows)


def graph_stats(sim, tau):
    adj = sim >= tau
    return dict(tau=round(float(tau), 3), edges=int(adj.sum()), isolated_demand=int((~adj.any(1)).sum()),
                isolated_supply=int((~adj.any(0)).sum()), demand=sim.shape[0], supply=sim.shape[1],
                covered_demand_share=round(float(adj.any(1).mean()), 4))


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demand", required=True)
    ap.add_argument("--supply", required=True)
    ap.add_argument("--label-col", default=None)
    ap.add_argument("--count-col", default=None)
    ap.add_argument("--model-full", required=True)
    ap.add_argument("--model-syn", default=None)
    ap.add_argument("--model-raw", default="sentence-transformers/all-MiniLM-L6-v2")
    ap.add_argument("--pairs-dir", default=str(REV / "esco_pairs"))
    ap.add_argument("--out-dir", default=str(REV / "graph_results_occ"))
    ap.add_argument("--tau", type=float, default=0.75, help="threshold used for the graph files. The F1 search on ESCO pairs is only written to tau_selection.csv; "
                    "the final value is chosen from the annotated pairs with analyze_annotation.py")
    ap.add_argument("--graph-model", choices=["full", "syn"], default="syn",
                    help="which fine-tuned model builds the graph files: full = --model-full, syn = --model-syn (the annotation sheet "
                         "always compares full, syn, raw, BM25 and exact matching)")
    ap.add_argument("--n-annotate", type=int, default=100)
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--device", default=None)
    a = ap.parse_args()
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(a.seed)

    from sentence_transformers import SentenceTransformer
    D = read_vocab(a.demand, a.label_col, a.count_col)
    S = read_vocab(a.supply, a.label_col, a.count_col)
    print(f"demand skills: {len(D)}, supply skills: {len(S)}")

    full = SentenceTransformer(a.model_full, device=a.device)
    if a.graph_model == "syn":
        if not a.model_syn:
            raise SystemExit("--graph-model syn needs --model-syn")
        gmodel = SentenceTransformer(a.model_syn, device=a.device)
    else:
        gmodel = full
    print(f"graph built with the {a.graph_model} model")

    # 1. tau on the ESCO development pairs
    grid = np.round(np.arange(0.30, 0.951, 0.01), 3)
    ts = choose_tau(gmodel, a.pairs_dir, grid)
    ts.to_csv(out / "tau_selection.csv", index=False)
    best = ts[ts.negatives == "all negatives"].sort_values("f1", ascending=False).iloc[0]
    tau = a.tau
    print(f"best F1 on ESCO dev pairs: tau {best.tau:.2f} (F1 {best.f1:.3f}); using tau = {tau:.2f} for the graph files")

    # 2. graph, grid of thresholds, mismatch scores
    ED, ES = encode(gmodel, D.label), encode(gmodel, S.label)
    sim = ED @ ES.T                                    # similarity of the graph model
    sim_full = sim if gmodel is full else encode(full, D.label) @ encode(full, S.label).T
    pd.DataFrame([graph_stats(sim, t) for t in sorted(set(list(np.round(np.arange(0.5, 0.951, 0.05), 2)) + [tau]))]).to_csv(
        out / "graph_grid.csv", index=False)
    di, si = np.where(sim >= tau)
    pd.DataFrame(dict(demand=D.label[di].values, supply=S.label[si].values, cosine=sim[di, si].round(4))).sort_values(
        "cosine", ascending=False).to_csv(out / "graph_edges.csv", index=False)
    best_cos = sim.max(1)
    m = np.minimum(1.0, (1 - best_cos) / (1 - tau))
    pd.DataFrame(dict(demand=D.label, count=D["count"], best_supply=S.label[sim.argmax(1)].values,
                      best_cosine=best_cos.round(4), mismatch=m.round(4), isolated=(best_cos < tau))).sort_values(
        "mismatch", ascending=False).to_csv(out / "mismatch_scores.csv", index=False)
    print("graph:", graph_stats(sim, tau))

    # 3. annotation sheet: top-1 neighbour per method, pooled and shuffled
    norm = lambda s: re.sub(r"\s+", " ", s.lower().strip())
    supply_by_norm = {norm(l): i for i, l in enumerate(S.label)}
    # demand skills that have an identical supply label are trivially matched; annotate the others only
    todo = [i for i in range(len(D)) if norm(D.label[i]) not in supply_by_norm]
    print(f"{len(D) - len(todo)} demand skills have an identical supply label; {len(todo)} remain for annotation")
    sample = rnd.sample(todo, min(a.n_annotate, len(todo)))
    bm = BM25(S.label.tolist())
    methods = {"full": sim_full.argmax(1)}
    for name, path in (("raw", a.model_raw), ("syn", a.model_syn)):
        if path:
            mod = SentenceTransformer(path, device=a.device)
            methods[name] = (encode(mod, D.label) @ encode(mod, S.label).T).argmax(1)
    cand = defaultdict(dict)                     # (demand index, supply index) -> {method: score}
    for d in sample:
        e = supply_by_norm.get(norm(D.label[d]))
        if e is not None:
            cand[(d, e)]["exact"] = 1.0
        j, sc = bm.top1(D.label[d])
        if j is not None:
            cand[(d, j)]["bm25"] = round(sc, 3)
        for name, arg in methods.items():
            cand[(d, int(arg[d]))][name] = 1.0
    keys = list(cand)
    rnd.shuffle(keys)
    sheet, key = [], []
    for n, (d, s) in enumerate(keys, 1):
        sheet.append(dict(id=n, demand_skill=D.label[d], supply_skill=S.label[s], judgement=""))
        key.append(dict(id=n, demand_skill=D.label[d], supply_skill=S.label[s], methods="+".join(sorted(cand[(d, s)])),
                        cosine_full=round(float(sim_full[d, s]), 4), cosine_graph=round(float(sim[d, s]), 4)))
    pd.DataFrame(sheet).to_csv(out / "annotation_sheet.csv", index=False)
    pd.DataFrame(key).to_csv(out / "annotation_key.csv", index=False)
    print(f"annotation sheet: {len(sheet)} pairs for {len(sample)} demand skills (judgement: 1 = same skill or closely related, 0 = not)")
    print("written to", out)


if __name__ == "__main__":
    main()