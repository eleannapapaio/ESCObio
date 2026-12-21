#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- contrastive fine-tuning of MiniLM on ESCO.
# Paper section: 3.3, 4.1.  Part of step 3 of the pipeline (see README.md).
r"""
finetune_encoder.py -- contrastive fine-tuning of an encoder on the ESCO training pairs (Step 3).

Training data (train split of build_esco_pairs.py only; dev/test skills are never seen):
  * synonym triplets : (alternative label, preferred label, hard negative)
  * with --with-related (default): related triplets (skill, related skill of the same group, hard negative of the same broad group)
Loss: MultipleNegativesRankingLoss (contrastive; the other examples of the batch are extra negatives). Batches never contain the
same text twice (NO_DUPLICATES), so a true match is not used as a negative.

The saved model can be tested with the SAME evaluation as the baselines:
  python scripts/3_encoders/evaluate_baselines.py --split dev  --models mine=data/work/models/<saved model> --tag _mine_dev
  python scripts/3_encoders/evaluate_baselines.py --split test --models mine=data/work/models/<saved model> --tag _mine_test

Examples
  python scripts/3_encoders/finetune_encoder.py --max-triplets 2000 --epochs 1                      # quick test (minutes)
  python scripts/3_encoders/finetune_encoder.py --name biobert_ft --epochs 3                         # BioBERT, as in the paper
  python scripts/3_encoders/finetune_encoder.py --base sentence-transformers/all-MiniLM-L6-v2 --name minilm_ft --epochs 3
  python scripts/3_encoders/finetune_encoder.py --name biobert_ft_s2 --seed 2                        # repeat with other seeds (mean +- sd)
"""
import argparse, os, random, time
from pathlib import Path

import pandas as pd
from escobio.paths import WORK, ESCO

REV = WORK


def local_copy_with_model_type(path, model_type="bert"):
    import json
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
        print(f"(added model_type={model_type!r} to the local copy of {path})")
    return folder


def build_model(base, pooling, max_len, device):
    from sentence_transformers import SentenceTransformer, models

    def make(p):
        if pooling == "cls":
            tr = models.Transformer(p, max_seq_length=max_len)
            dim = tr.get_embedding_dimension() if hasattr(tr, "get_embedding_dimension") else tr.get_word_embedding_dimension()
            return SentenceTransformer(modules=[tr, models.Pooling(dim, pooling_mode="cls")], device=device)
        m = SentenceTransformer(p, device=device)      # sentence-transformers repos keep their own pooling; plain BERT gets mean pooling
        m.max_seq_length = max_len
        return m

    try:
        return make(base)
    except ValueError as e:
        if "model_type" not in str(e):
            raise
        return make(local_copy_with_model_type(base))


def related_triplets(df, rnd):
    out, by = [], {}
    for r in df.itertuples():
        by.setdefault(r.text_a, {"pos": [], "hard": [], "easy": []})[
            {"same_group": "pos", "hard_neg": "hard", "easy_neg": "easy"}[r.kind]].append(r.text_b)
    for a_, d in by.items():
        neg = d["hard"] or d["easy"]
        for i, p in enumerate(d["pos"]):
            if neg:
                out.append((a_, p, neg[i % len(neg)]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="dmis-lab/biobert-base-cased-v1.1")
    ap.add_argument("--name", default="biobert_ft")
    ap.add_argument("--pairs-dir", default=str(REV / "esco_pairs"))
    ap.add_argument("--out-dir", default=str(REV / "models"))
    ap.add_argument("--epochs", type=float, default=1)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--pooling", choices=["mean", "cls"], default="mean")
    ap.add_argument("--max-seq-length", type=int, default=48)
    ap.add_argument("--max-triplets", type=int, default=0, help="random subset of the training triplets (0 = all)")
    ap.add_argument("--no-related", dest="with_related", action="store_false")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--save-steps", type=int, default=300, help="save a checkpoint every N steps (resume by rerunning the same command)")
    ap.add_argument("--device", default=None)
    a = ap.parse_args()

    import torch
    from datasets import Dataset
    from sentence_transformers import SentenceTransformerTrainer, SentenceTransformerTrainingArguments, losses
    from sentence_transformers.training_args import BatchSamplers

    rnd = random.Random(a.seed)
    d = Path(a.pairs_dir)
    syn = pd.read_csv(d / "synonym_triplets_train.csv", dtype=str).fillna("")
    trip = list(zip(syn["anchor"], syn["positive"], syn["hard_negative"]))
    n_syn = len(trip)
    if a.with_related:
        trip += related_triplets(pd.read_csv(d / "related_pairs_train.csv", dtype={"label": int}).fillna(""), rnd)
    print(f"training triplets: {n_syn:,} synonym" + (f" + {len(trip) - n_syn:,} related" if a.with_related else ""))
    rnd.shuffle(trip)
    if a.max_triplets:
        trip = trip[:a.max_triplets]
    ds = Dataset.from_dict({"anchor": [t[0] for t in trip], "positive": [t[1] for t in trip], "negative": [t[2] for t in trip]})

    device = a.device or ("cuda" if torch.cuda.is_available() else "cpu")
    print(f"device: {device}; base model: {a.base}; pooling: {a.pooling}")
    model = build_model(a.base, a.pooling, a.max_seq_length, device)
    loss = losses.MultipleNegativesRankingLoss(model)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    args = SentenceTransformerTrainingArguments(
        output_dir=str(out / (a.name + "_trainer")), num_train_epochs=a.epochs, per_device_train_batch_size=a.batch,
        learning_rate=a.lr, warmup_ratio=0.1, fp16=(device == "cuda"), batch_sampler=BatchSamplers.NO_DUPLICATES,
        seed=a.seed, save_strategy="steps", save_steps=a.save_steps, save_total_limit=2, logging_steps=50,
        report_to="none", disable_tqdm=False)
    t0 = time.time()
    ckpts = sorted(Path(args.output_dir).glob("checkpoint-*"), key=lambda q: int(q.name.split("-")[1]))
    if ckpts:
        print(f"resuming from {ckpts[-1]} (use the same --seed/--epochs/--batch/--max-triplets as the first run)")
    SentenceTransformerTrainer(model=model, args=args, train_dataset=ds, loss=loss).train(
        resume_from_checkpoint=str(ckpts[-1]) if ckpts else None)
    dest = out / a.name
    model.save(str(dest))
    print(f"\ntraining took {(time.time() - t0) / 60:.1f} min; model saved to {dest}")
    print(f"Now test it:  python evaluate_baselines.py --split dev --models {a.name}={dest} --tag _{a.name}_dev")


if __name__ == "__main__":
    main()