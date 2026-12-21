#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- rank the gaps, apply the manual review.
# Paper section: 3.5, 4.2, Table 5.  Part of step 4 of the pipeline (see README.md).
r"""
gap_analysis.py -- which demanded skills have no counterpart on the supply side, and how large is the demand behind them.

Reads graph_results_occ/mismatch_scores.csv (demand skill, number of advertisements that mention it, best supply skill, cosine).
Status of each demand skill:  covered  (identical label, cosine = 1)
                              similar  (cosine >= tau, not identical)
                              gap      (cosine < tau)
Writes into --out-dir:
  gap_ranking.csv          all gap skills ranked by the number of advertisements, with share, nearest supply skill and its cosine
  gap_summary.csv          number of skills and advertisement mentions by status
  gap_top_table.tex        LaTeX table of the --top most demanded gaps
Prints the summary and the top list.

Run (from the repository root):
    python scripts/4_skill_graph/gap_analysis.py --dir data/work/graph_results_occ --n-ads 188427 --tau 0.75
--n-ads is the number of job advertisements (denominator of the shares).
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from escobio.paths import WORK

REV = WORK
ap = argparse.ArgumentParser()
ap.add_argument("--dir", default=str(REV / "graph_results_occ"))
ap.add_argument("--out-dir", default=None, help="default: same as --dir")
ap.add_argument("--n-ads", type=int, default=188427, help="number of job advertisements (denominator of the shares)")
ap.add_argument("--tau", type=float, default=0.75)
ap.add_argument("--top", type=int, default=15)
ap.add_argument("--reviewed", default=None, help="gap_ranking.csv with an added column 'covered' (1 = a supply skill covers it, 0 = real gap); "
                "adds the review statistics and the table of confirmed gaps")
a = ap.parse_args()
d = Path(a.dir)
out = Path(a.out_dir) if a.out_dir else d
out.mkdir(parents=True, exist_ok=True)

ms = pd.read_csv(d / "mismatch_scores.csv")
ms["status"] = np.where(ms.best_cosine >= 0.9999, "covered", np.where(ms.best_cosine >= a.tau, "similar", "gap"))
ms["share_of_ads"] = ms["count"] / a.n_ads

# summary by status
tot_m = ms["count"].sum()
summ = ms.groupby("status").agg(skills=("demand", "size"), mentions=("count", "sum")).reindex(["covered", "similar", "gap"])
summ["share_of_skills"] = (summ.skills / len(ms)).round(3)
summ["share_of_mentions"] = (summ.mentions / tot_m).round(3)
summ.to_csv(out / "gap_summary.csv")
print(f"{len(ms)} demand skills, {int(tot_m):,} skill mentions in {a.n_ads:,} advertisements\n")
print(summ.to_string(), "\n")

# ranking of the gaps
gap = ms[ms.status == "gap"].sort_values("count", ascending=False).reset_index(drop=True)
gap.insert(0, "rank", gap.index + 1)
gap = gap.rename(columns={"demand": "gap_skill", "count": "advertisements", "best_supply": "nearest_supply_skill", "best_cosine": "cosine"})
gap[["rank", "gap_skill", "advertisements", "share_of_ads", "nearest_supply_skill", "cosine"]].round(4).to_csv(out / "gap_ranking.csv", index=False)

# concentration: how much of the gap demand sits in the top skills
cum = gap.advertisements.cumsum() / gap.advertisements.sum()
for k in (5, 10, 20, 50):
    if len(gap) >= k:
        print(f"top {k:>2} gaps hold {cum.iloc[k - 1]:.0%} of all gap mentions")
print("\nmost demanded gaps:")
print(gap[["rank", "gap_skill", "advertisements", "share_of_ads", "nearest_supply_skill", "cosine"]].head(a.top).round(3).to_string(index=False))

# LaTeX table
esc = lambda s: str(s).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")
rows = "\n".join(f"{r.rank} & {esc(r.gap_skill)} & {r.advertisements:,} & {100 * r.share_of_ads:.1f} & {esc(r.nearest_supply_skill)} ({r.cosine:.2f}) \\\\"
                 for r in gap.head(a.top).itertuples())
tex = (r"\begin{table}[t]" "\n" r"\centering" "\n"
       rf"\caption{{The {a.top} most demanded skills without a supply counterpart.}}" "\n" r"\label{tab:gaps}" "\n"
       r"\begin{tabular}{rlrrl}" "\n" r"\toprule" "\n"
       r"Rank & Skill & Ads & \% of ads & Nearest supply skill (cosine) \\" "\n" r"\midrule" "\n" + rows + "\n" r"\bottomrule" "\n" r"\end{tabular}" "\n" r"\end{table}" "\n")
(out / "gap_top_table.tex").write_text(tex, encoding="utf-8")

if a.reviewed:
    rv = pd.read_csv(a.reviewed)
    rv["real_gap"] = 1 - rv.covered
    n, g = len(rv), int(rv.real_gap.sum())
    print(f"\nreview: {n} gaps judged, {g} real gaps ({g / n:.0%}), {n - g} have a counterpart")
    m = rv.loc[rv.real_gap == 1, "advertisements"].sum() / rv.advertisements.sum()
    print(f"advertisement mentions: {int(rv.loc[rv.real_gap == 1, 'advertisements'].sum()):,} of {int(rv.advertisements.sum()):,} ({m:.0%}) belong to real gaps")
    rows_ = []
    for k in (10, 20, 30, 50, 100, n):
        t = rv.head(k)
        rows_.append(dict(top=k, real_gaps=int(t.real_gap.sum()), share=round(t.real_gap.mean(), 3),
                          mention_share=round(t.loc[t.real_gap == 1, "advertisements"].sum() / t.advertisements.sum(), 3)))
    print(pd.DataFrame(rows_).to_string(index=False))
    rv["band"] = pd.cut(rv.cosine, [0, 0.5, 0.6, 0.7, a.tau + 1e-9], labels=["<0.50", "0.50-0.60", "0.60-0.70", f"0.70-{a.tau:.2f}"])
    bands = rv.groupby("band", observed=True).real_gap.agg(skills="size", real_gaps="sum", share="mean").round(3)
    print("\nreal gaps by cosine of the nearest supply skill:\n", bands.to_string())
    pd.DataFrame(rows_).to_csv(out / "gap_review_by_rank.csv", index=False)
    bands.to_csv(out / "gap_review_by_cosine.csv")
    conf = rv[rv.real_gap == 1].head(a.top)
    rows = "\n".join(f"{i + 1} & {esc(r.gap_skill)} & {r.advertisements:,} & {100 * r.share_of_ads:.1f} \\\\" for i, r in enumerate(conf.itertuples()))
    tex = (r"\begin{table}[t]" "\n" r"\centering" "\n"
           rf"\caption{{The {a.top} most demanded confirmed skill gaps.}}" "\n" r"\label{tab:gaps}" "\n"
           r"\begin{tabular}{rlrr}" "\n" r"\toprule" "\n" r"Rank & Skill & Ads & \% of ads \\" "\n" r"\midrule" "\n" + rows + "\n"
           r"\bottomrule" "\n" r"\end{tabular}" "\n" r"\end{table}" "\n")
    (out / "gap_confirmed_table.tex").write_text(tex, encoding="utf-8")
print("\nwritten to", out)