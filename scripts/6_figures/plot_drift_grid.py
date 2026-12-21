#!/usr/bin/env python3
# ESCOBio -- detection of injected increases.
# Paper section: Fig. 4.  Part of step 6 of the pipeline (see README.md).
"""Drift figure in the style of the warm-start figure: one row of three panels, boxed legend on top.

Usage (from the repository root):
    python scripts/6_figures/plot_drift_grid.py --all-dir data/work/graph_results_occ/drift_v3 --gaps-dir data/work/graph_results_occ/drift_gaps_v3
        --out data/work/graph_results_occ/fig_drift_grid

Reads drift_trials.csv from both runs (written by drift_eval.py).
 (a) all skills and (b) confirmed gaps: share of injected increases that were detected within 2,000 ads, against the
     size of the increase; bands are +-1 standard error over the trials.
 (c) detection of an increase by a factor of 3 by baseline frequency of the skill (all skills).
The alert rates on the unmodified streams are in the table, not in the figure.
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

METHODS = ["Fixed rule", "CUSUM", "Kleinberg bursts", "Count test", "ADWIN"]
RANK, RANK_LABEL = "Ratio (top-10)", "Fixed rule, ranked in top 10"
COL = {"Fixed rule": "#e8505b", "CUSUM": "#6f8fe8", "Kleinberg bursts": "#7fb069", "Count test": "#8a63d2",
       "ADWIN": "#8c8c8c", RANK_LABEL: "#222222"}
MK = {"Fixed rule": "o", "CUSUM": "s", "Kleinberg bursts": "^", "Count test": "D", "ADWIN": "v", RANK_LABEL: "x"}
LINE_METHODS = METHODS + [RANK_LABEL]
GROUPS = [("low", "Rare"), ("medium", "Medium"), ("high", "Frequent")]

ap = argparse.ArgumentParser()
ap.add_argument("--all-dir", required=True)
ap.add_argument("--gaps-dir", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()


def read(d):
    tr = pd.read_csv(os.path.join(d, "drift_trials.csv"))
    tr["method"] = tr["method"].replace({RANK: RANK_LABEL})
    return tr


tr_all, tr_gap = read(a.all_dir), read(a.gaps_dir)
KS = sorted(set(tr_all.k) | set(tr_gap.k))


def rate(tr, m, k=None, group=None):
    d = tr[tr.method == m]
    if k is not None:
        d = d[np.isclose(d.k, k)]
    if group is not None:
        d = d[d.group == group]
    n = len(d)
    if n == 0:
        return np.nan, np.nan
    p = d.detected.mean()
    return 100 * p, 100 * np.sqrt(p * (1 - p) / n)


def draw(ax, x, series):
    for m in LINE_METHODS:
        mu, se = (np.array(v) for v in zip(*series(m)))
        if np.all(np.isnan(mu)):
            continue
        dashed = m == RANK_LABEL
        ax.plot(x, mu, color=COL[m], lw=2.2 if m == "Fixed rule" else 1.5, ls="--" if dashed else "-",
                marker=MK[m], ms=5, mec=COL[m] if dashed else "white", mew=0.6, zorder=4 if m == "Fixed rule" else 3)
        if not dashed:
            ax.fill_between(x, np.clip(mu - se, 0, 100), np.clip(mu + se, 0, 100), color=COL[m], alpha=.2, lw=0)
    ax.set_ylim(0, 100)
    ax.grid(alpha=.4)


TITLE = dict(fontsize=11, loc="center", pad=8)
fig = plt.figure(figsize=(12, 4.4))
# columns: (a) | (b) | spacer | (c); the spacer leaves room for the y-axis numbers of (c)
gs = fig.add_gridspec(1, 4, width_ratios=[1, 1, 0.1, 1], wspace=0.12, top=0.80, bottom=0.17, left=0.065, right=0.99)
axs = [fig.add_subplot(gs[0, i]) for i in (0, 1, 3)]

for ax, tr, title in ((axs[0], tr_all, "(a) All 501 skills"), (axs[1], tr_gap, "(b) 165 confirmed gaps")):
    draw(ax, KS, lambda m, tr=tr: [rate(tr, m, k) for k in KS])
    ax.set_xscale("log")
    ax.set_xticks(KS)
    ax.set_xticklabels([f"{k:g}" for k in KS])
    ax.minorticks_off()
    ax.set_title(title, **TITLE)
axs[0].set_ylabel("Injected increases detected (%)")
axs[1].set_yticklabels([])
# one x-axis label shared by (a) and (b), centred under both panels
p0, p1 = axs[0].get_position(), axs[1].get_position()
fig.text((p0.x0 + p1.x1) / 2, 0.04, "Size of the increase (times the baseline rate, log scale)",
         ha="center", va="bottom")

draw(axs[2], range(3), lambda m: [rate(tr_all, m, 3, g) for g, _ in GROUPS])
axs[2].set_xticks(range(3))
axs[2].set_xticklabels([t for _, t in GROUPS])
p2 = axs[2].get_position()   # same height as the shared label of (a) and (b)
fig.text((p2.x0 + p2.x1) / 2, 0.04, "Baseline frequency of the skill", ha="center", va="bottom")
axs[2].set_xlim(-0.3, 2.3)
axs[2].set_title("(c) Threefold increases, all skills", **TITLE)

handles = [plt.Line2D([], [], color=COL[m], lw=2, ls="--" if m == RANK_LABEL else "-", marker=MK[m], ms=5)
           for m in LINE_METHODS]
fig.legend(handles, LINE_METHODS, loc="upper center", ncol=6, frameon=True, bbox_to_anchor=(0.5, 0.995), fontsize=10)

fig.savefig(a.out + ".png", dpi=200)
fig.savefig(a.out + ".pdf")
print("wrote", a.out + ".png", "and .pdf")