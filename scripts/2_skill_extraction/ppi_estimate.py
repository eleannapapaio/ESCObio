#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- rectified (PPI) estimate from the judged sample.
# Paper section: 5.5.  Part of step 2 of the pipeline (see README.md).
r"""
ppi_estimate.py -- rectified estimate of the share of advertisements that require a reference gap skill, per country.

Estimator (Krsteski et al. 2026; PPI++, Angelopoulos et al. 2023):
    theta = lambda * mean(Yhat on the unlabelled advertisements) + mean(Y - lambda * Yhat on the labelled ones)
    lambda = Cov(Y, Yhat) / ((1 + n/N) Var(Yhat))        (variance-optimal)
Y = your judgement, Yhat = ESCOX assigned a reference skill. The labelled advertisements are left out of the unlabelled average.
Reports for each country: naive share (Yhat only), human-only share, rectified share with 95 % bootstrap interval,
precision and recall of Yhat on the labelled advertisements, and the effective sample size gain.

Reads ppi/ppi_sheet.csv (filled), ppi/ppi_key.csv, the advertisements and the reference skills.
Run:  python scripts/2_skill_extraction/ppi_estimate.py
"""
import argparse, json, ast
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from escobio.paths import WORK

REV = WORK
ap = argparse.ArgumentParser()
ap.add_argument("--ads", default=str(REV / "analysis_set" / "demand_analysis.jsonl"))
ap.add_argument("--vocab", default=str(REV / "skills_vocabulary_demand.csv"))
ap.add_argument("--dir", default=str(REV / "graph_results_occ" / "ppi"))
ap.add_argument("--boot", type=int, default=2000)
ap.add_argument("--seed", type=int, default=13)
a = ap.parse_args()
d = Path(a.dir)
rng = np.random.RandomState(a.seed)

sheet = pd.read_csv(d / "ppi_sheet.csv", encoding="utf-8-sig")
key = pd.read_csv(d / "ppi_key.csv", encoding="utf-8-sig")
lab = sheet.merge(key[["id", "line", "predicted"]], on="id")
lab["requires_gap"] = pd.to_numeric(lab.requires_gap, errors="coerce")
print(f"{lab.requires_gap.notna().sum()} of {len(lab)} advertisements judged")
lab = lab[lab.requires_gap.notna()]
voc = pd.read_csv(a.vocab, dtype=str)
l2i = dict(zip(voc.label, voc.skill_id))
ref = {l2i[l] for l in pd.read_csv(d / "ppi_reference_skills.csv").gap_skill if l in l2i}
sid = lambda u: u.rsplit("/", 1)[-1]
yhat_all = defaultdict(list)                     # country -> list of (line, yhat)
voc_ids = set(voc.skill_id)
hc_any = {}                                      # line -> ESCOX found any healthcare-vocabulary skill
with open(a.ads, encoding="utf-8") as f:
    for i, line in enumerate(f):
        r = json.loads(line)
        sk = r.get("skills") or []
        if isinstance(sk, str):
            try: sk = ast.literal_eval(sk)
            except Exception: sk = []
        yhat_all[r.get("country") or "NA"].append((i, int(any(sid(u) in ref for u in sk))))
        hc_any[i] = int(any(sid(u) in voc_ids for u in sk))


def ppi(y, yh_l, yh_u):
    n, N = len(y), len(yh_u)
    allyh = np.concatenate([yh_l, yh_u])
    v = allyh.var(ddof=1)
    lam = 0.0 if v == 0 else np.cov(y, yh_l)[0, 1] / ((1 + n / N) * v)
    lam = float(np.clip(lam, 0, 1.5))
    est = lam * yh_u.mean() + (y - lam * yh_l).mean()
    var = lam ** 2 * yh_u.var(ddof=1) / N + (y - lam * yh_l).var(ddof=1) / n
    return est, var, lam


rows = []
for c in sorted(yhat_all, key=lambda k: -len(yhat_all[k])):
    L = lab[lab.country == c]
    if len(L) < 10:
        continue
    lines_l = set(L.line)
    unl = np.array([yh for i, yh in yhat_all[c] if i not in lines_l], dtype=float)
    y, yh = L.requires_gap.to_numpy(float), L.predicted.to_numpy(float)
    est, var, lam = ppi(y, yh, unl)
    b = []
    for _ in range(a.boot):
        ix = rng.randint(0, len(y), len(y))
        b.append(ppi(y[ix], yh[ix], unl)[0])
    lo, hi = np.percentile(b, [2.5, 97.5])
    p_h = y.mean(); var_h = p_h * (1 - p_h) / len(y)
    se_h = 1.96 * np.sqrt(var_h)
    tp = ((y == 1) & (yh == 1)).sum()
    rows.append(dict(country=c, ads=len(yhat_all[c]), labelled=len(y),
                     naive=round(np.mean([v for _, v in yhat_all[c]]), 3),
                     human_only=round(p_h, 3), human_lo=round(max(0, p_h - se_h), 3), human_hi=round(min(1, p_h + se_h), 3),
                     rectified=round(float(np.clip(est, 0, 1)), 3), rect_lo=round(float(max(0, lo)), 3), rect_hi=round(float(min(1, hi)), 3),
                     lambda_opt=round(lam, 2), precision=round(tp / max(yh.sum(), 1), 2), recall=round(tp / max(y.sum(), 1), 2),
                     ess_gain_pct=round((var_h / var - 1) * 100) if var > 0 else np.nan))
res = pd.DataFrame(rows)
res.to_csv(d / "ppi_results.csv", index=False)
print(res.to_string(index=False))
# where do the misses come from? by source and by whether ESCOX found any healthcare skill at all
lab["has_hc_skill"] = lab.line.map(hc_any)
def block(g):
    y, p = g.requires_gap, g.predicted
    tp = ((y == 1) & (p == 1)).sum()
    return pd.Series(dict(n=len(g), human_share=round(y.mean(), 2), escox_share=round(p.mean(), 2),
                          precision=round(tp / p.sum(), 2) if p.sum() else np.nan, recall=round(tp / y.sum(), 2) if y.sum() else np.nan))
bs = lab.groupby(["country", "source"]).apply(block, include_groups=False).reset_index()
bs.to_csv(d / "ppi_by_source.csv", index=False)
print("\nby country and source:\n", bs.to_string(index=False))
bh = lab.groupby(["country", "has_hc_skill"]).apply(block, include_groups=False).reset_index()
bh.to_csv(d / "ppi_by_any_skill.csv", index=False)
print("\nby whether ESCOX found any healthcare skill (0 = none):\n", bh.to_string(index=False))
print("\nnaive = share of advertisements where ESCOX found a reference skill; rectified = corrected with your labels (95 % bootstrap interval)")