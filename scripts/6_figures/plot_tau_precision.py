#!/usr/bin/env python3
# ESCOBio -- precision of the graph against tau.
# Paper section: 3.4.  Part of step 6 of the pipeline (see README.md).
r"""
Precision of the skill graph against the cosine threshold tau.

  top panel    : covered precision and gap precision for the judged sample (one line each); dotted line = gap precision
                 if every skill without an identical label were called a gap; vertical line = chosen tau
  bottom panel : number of judged skills called covered at each tau (the sample size behind the covered line)

Reads  graph_results_occ/gap_precision_<name>.csv  written by tau_for_model.py.
Run (from the repository root):
    python scripts/6_figures/plot_tau_precision.py --name syn
Options: --dir data/work/graph_results_occ   --tau 0.75   --out-dir data/work/figures   --min-tau 0.5
Needs: pandas, matplotlib.
"""
import argparse
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from escobio.paths import WORK

REV = WORK
ap = argparse.ArgumentParser()
ap.add_argument("--dir", default=str(REV / "graph_results_occ"))
ap.add_argument("--name", default="syn")
ap.add_argument("--tau", type=float, default=0.75)
ap.add_argument("--min-tau", type=float, default=0.5)
ap.add_argument("--out-dir", default=str(REV / "figures"))
a = ap.parse_args()
out = Path(a.out_dir)
out.mkdir(parents=True, exist_ok=True)

C_COV, C_GAP, INK, INK2, GRID = "#0072B2", "#D55E00", "#0b0b0b", "#52514e", "#d4d3cd"
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "text.color": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": INK2, "axes.linewidth": 0.8,
                     "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white"})

df = pd.read_csv(Path(a.dir) / f"gap_precision_{a.name}.csv")
df = df[df.tau >= a.min_tau - 1e-9].reset_index(drop=True)
n = int(df.covered.iloc[0] + df.gaps.iloc[0])
base = 1 - float(df.false_gaps.iloc[-1]) / n if df.covered.iloc[-1] == 0 else None   # all skills called gaps

fig, (ax, bx) = plt.subplots(2, 1, figsize=(6.4, 5.2), sharex=True, gridspec_kw=dict(height_ratios=[3, 1.1], hspace=0.12))
for a_ in (ax, bx):
    a_.grid(True, axis="y", color=GRID, lw=0.6, ls=(0, (4, 3)), zorder=0)
    a_.set_axisbelow(True)
    a_.tick_params(length=3)
ax.plot(df.tau, df.gap_precision, color=C_GAP, marker="o", ms=6, lw=2, markeredgecolor="white", zorder=3)
ok = df.covered_precision.notna() & (df.covered > 0)
ax.plot(df.tau[ok], df.covered_precision[ok], color=C_COV, marker="s", ms=6, lw=2, markeredgecolor="white", zorder=3)
if base is not None:
    ax.axhline(base, color=C_GAP, lw=1.2, ls=(0, (2, 2)), zorder=2)
    ax.text(a.min_tau + 0.005, base - 0.03, f"if all skills were called gaps: {base:.2f}", color=INK2, fontsize=8.5, va="top")
ax.axvline(a.tau, color=INK2, lw=1.1, zorder=1)
ax.text(a.tau + 0.004, 0.04, f"chosen τ = {a.tau:.2f}", color=INK2, fontsize=8.5, va="bottom")
r = df.iloc[(df.tau - 0.60).abs().argmin()]
ax.text(a.min_tau, 1.0, "Gaps: share without a counterpart", color=C_GAP, fontsize=9, fontweight="bold", ha="left", va="bottom")
j = df.tau.sub(0.55).abs().idxmin()
ax.text(a.min_tau, 0.10, "Covered: share with a correct counterpart", color=C_COV, fontsize=9, fontweight="bold", ha="left", va="bottom")
ax.set_ylim(0, 1.05)
ax.set_ylabel("Precision")
ax.set_title("Precision of the graph against the cosine threshold", fontweight="bold", loc="left")

bx.bar(df.tau, df.covered, width=0.035, color=C_COV, alpha=0.85, zorder=3)
for t, v in zip(df.tau, df.covered):
    bx.text(t, v + 1.5, str(int(v)), ha="center", va="bottom", fontsize=8, color=INK2)
bx.set_ylabel("Covered\n(of %d)" % n)
bx.set_ylim(0, max(df.covered.max() * 1.35, 5))
bx.set_xlabel("Cosine threshold τ")
bx.set_xticks(df.tau)
bx.set_xticklabels([f"{t:.2f}" for t in df.tau])
for ext in ("png", "pdf"):
    fig.savefig(out / f"fig_tau_precision.{ext}", dpi=300, bbox_inches="tight")
print("written to", out)