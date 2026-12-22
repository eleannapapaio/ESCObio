#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- precision against tau for one encoder.
# Paper section: 3.4, 4.2.  Part of step 3 of the pipeline (see README.md).
r"""
tau_for_model.py -- threshold tau for ONE encoder, from the judged pairs (equivalence target).

Recomputes the cosine of every judged pair with the chosen model (the key file only holds the full model's cosines), then reports
for a grid of tau the precision of "cosine >= tau" among the judged pairs, and the lowest tau reaching --target.
Also prints, for the whole annotation: how many of the demand skills have NO correct counterpart among the proposals of any method
(this is the estimate of how many unmatched demand skills are real gaps).

Run:  python scripts/3_skill_graph/tau_for_model.py --model data/work/models/minilm_ft_syn_s13
Reads graph_results_occ/annotation_sheet.csv (judgement filled) and annotation_key.csv; writes graph_results_occ/tau_<name>.csv
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from escobio.paths import WORK

REV = WORK
ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--name", default=None, help="label for the output file (default: folder name of the model)")
ap.add_argument("--dir", default=str(REV / "graph_results_occ"))
ap.add_argument("--target", type=float, default=0.85)
ap.add_argument("--device", default=None)
a = ap.parse_args()
d = Path(a.dir)
name = a.name or Path(a.model).name

from sentence_transformers import SentenceTransformer
sh = pd.read_csv(d / "annotation_sheet.csv")
key = pd.read_csv(d / "annotation_key.csv")
df = key.merge(sh[["id", "judgement"]], on="id")
df["judgement"] = pd.to_numeric(df["judgement"], errors="coerce")
if df.judgement.isna().any():
    raise SystemExit(f"{int(df.judgement.isna().sum())} pairs have no judgement yet")

m = SentenceTransformer(a.model, device=a.device)
enc = lambda t: np.asarray(m.encode(list(t), normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False, batch_size=64))
A, B = enc(df.demand_skill), enc(df.supply_skill)
df["cos"] = (A * B).sum(1)

rows = []
for t in np.round(np.arange(0.50, 0.981, 0.01), 2):
    x = df[df.cos >= t]
    rows.append(dict(tau=t, pairs=len(x), correct=int(x.judgement.sum()),
                     precision=round(x.judgement.mean(), 3) if len(x) else np.nan))
out = pd.DataFrame(rows)
out.to_csv(d / f"tau_{name}.csv", index=False)

# the graph's statements per demand skill: "covered" (some judged pair >= tau) or "gap" (none).
# A covered skill is RIGHT if it has a correct pair >= tau; a gap skill is RIGHT if it has no correct pair at all.
skills = df.demand_skill.unique()
g = []
for t in np.round(np.arange(0.50, 0.951, 0.05), 2):
    lk = df[df.cos >= t]
    linked = set(lk.demand_skill)
    right_cov = set(lk[lk.judgement == 1].demand_skill)
    has_correct = set(df[df.judgement == 1].demand_skill)
    gaps = [s_ for s_ in skills if s_ not in linked]
    false_gaps = [s_ for s_ in gaps if s_ in has_correct]
    g.append(dict(tau=t, covered=len(linked), covered_correct=len(right_cov),
                  covered_precision=round(len(right_cov) / len(linked), 3) if linked else np.nan,
                  gaps=len(gaps), false_gaps=len(false_gaps),
                  gap_precision=round(1 - len(false_gaps) / len(gaps), 3) if gaps else np.nan))
gp = pd.DataFrame(g)
gp.to_csv(d / f"gap_precision_{name}.csv", index=False)
print("\nStatements of the graph per demand skill (judged sample):")
print("  covered = a pair with cosine >= tau exists; covered_correct = that skill has a correct pair >= tau")
print("  gaps = no pair >= tau; false_gaps = gap skills that DO have a correct counterpart below tau\n")
print(gp.to_string(index=False))

print(f"model: {name}; {len(df)} judged pairs, {int(df.judgement.sum())} judged correct\n")
print(out[out.tau.isin([0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95])].to_string(index=False))
ok = out[(out.precision >= a.target) & (out.pairs >= 3)]
print()
print(f"lowest tau with precision >= {a.target} (at least 3 judged pairs): " + (f"{ok.tau.min():.2f}" if len(ok) else "none"))
print("\ncorrect pairs by cosine band:")
band = pd.cut(df.cos, [0, 0.5, 0.6, 0.7, 0.8, 0.9, 1.01])
print(df.groupby(band, observed=True).judgement.agg(["count", "sum", "mean"]).round(3).to_string())

n = df.demand_skill.nunique()
hit = df[df.judgement == 1].demand_skill.nunique()
print(f"\n{hit} of {n} demand skills have a correct counterpart among the proposals of any method; "
      f"{n - hit} ({(n - hit) / n:.0%}) have none")