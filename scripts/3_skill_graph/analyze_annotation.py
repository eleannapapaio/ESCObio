#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- precision of each method on the judged pairs.
# Paper section: 3.4, Table 3.  Part of step 3 of the pipeline (see README.md).
r"""
analyze_annotation.py -- results of the annotated comparison and the threshold tau.

Input: graph_results_occ/annotation_sheet.csv (with the `judgement` column filled: 1 = same skill or closely related, 0 = not)
       graph_results_occ/annotation_key.csv   (which method proposed each pair)
Output (graph_results_occ): annotation_methods.csv, annotation_tau.csv, and a printed summary.

  * per method: pairs proposed, precision (share judged 1) and the share of demand skills with at least one correct pair (coverage)
  * tau: for the full model, precision of the judged pairs with cosine >= tau, for a grid of tau, and the lowest tau whose precision
    is at least --target (default 0.85)
Run:  python scripts/3_skill_graph/analyze_annotation.py
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from escobio.paths import WORK

REV = WORK
ap = argparse.ArgumentParser()
ap.add_argument("--dir", default=str(REV / "graph_results_occ"))
ap.add_argument("--target", type=float, default=0.85)
a = ap.parse_args()
d = Path(a.dir)
sh = pd.read_csv(d / "annotation_sheet.csv")
key = pd.read_csv(d / "annotation_key.csv")
df = key.merge(sh[["id", "judgement"]], on="id")
df["judgement"] = pd.to_numeric(df["judgement"], errors="coerce")
if df.judgement.isna().any():
    raise SystemExit(f"{int(df.judgement.isna().sum())} pairs have no judgement yet (use 1 or 0)")
n_skills = df.demand_skill.nunique()

rows = []
for m in ["exact", "bm25", "raw", "syn", "full"]:
    x = df[df.methods.str.split("+").apply(lambda L: m in L)]
    if x.empty:
        continue
    rows.append(dict(method=m, pairs=len(x), precision=round(x.judgement.mean(), 3),
                     skills_with_correct_pair=int(x[x.judgement == 1].demand_skill.nunique()),
                     coverage=round(x[x.judgement == 1].demand_skill.nunique() / n_skills, 3)))
mt = pd.DataFrame(rows)
mt.to_csv(d / "annotation_methods.csv", index=False)
print(f"{n_skills} demand skills, {len(df)} judged pairs")
any_hit = df[df.judgement == 1].demand_skill.nunique()
print(f"{any_hit} of {n_skills} demand skills have a correct counterpart among the proposals of any method; {n_skills - any_hit} have none\n")
print(mt.to_string(index=False))

f = df[df.methods.str.split("+").apply(lambda L: "full" in L)].copy()
grid = np.round(np.arange(0.50, 0.951, 0.01), 2)
tr = []
for t in grid:
    x = f[f.cosine_full >= t]
    tr.append(dict(tau=t, pairs=len(x), precision=round(x.judgement.mean(), 3) if len(x) else np.nan,
                   correct_pairs=int(x.judgement.sum())))
tt = pd.DataFrame(tr)
tt.to_csv(d / "annotation_tau.csv", index=False)
ok = tt[(tt.precision >= a.target) & (tt.pairs >= 5)]
print()
if len(ok):
    t0 = ok.tau.min()
    print(f"lowest tau with annotated precision >= {a.target} (and at least 5 judged pairs): {t0:.2f}")
else:
    print(f"no tau reaches precision {a.target} with at least 5 judged pairs: see annotation_tau.csv")
print("\nprecision of the full model's judged pairs by cosine band:")
band = pd.cut(f.cosine_full, [0, 0.5, 0.6, 0.7, 0.8, 0.9, 1.01])
print(f.groupby(band, observed=True).judgement.agg(["count", "mean"]).round(3).to_string())