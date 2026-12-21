#!/usr/bin/env python3
# ESCOBio -- the agent on synthetic postings and timing.
# Paper section: Fig. 5.  Part of step 6 of the pipeline (see README.md).
"""Figure for the real-time agent.

(a) Synthetic postings: number of mentions in the window of 500 postings for the skill that was increased and for the
    new skill, with the alert threshold of each (dashed), the first alert (marker) and the onsets (dotted lines).
(b) Time per posting on the real advertisements: ESCOX and the agent, median with 95th percentile, log scale.

Inputs
  --trace-dir  folder with trace_*.csv written by  agent_live.py --trace "<label 1>,<label 2>"  (synthetic run, --limit 0)
  --truth      ground_truth.json from make_synthetic_postings.py  (onsets; optional)
  --timing     agent_live_summary.csv of the run on the real advertisements
Usage (from the repository root):
  python scripts/6_figures/plot_agent.py --trace-dir data/work/graph_results_occ/synthetic/live5
      --truth data/work/graph_results_occ/synthetic/ground_truth.json
      --timing data/work/graph_results_occ/agent_live/agent_live_summary.csv --out data/work/figures/fig_agent
"""
import argparse
import glob
import json
import os

import matplotlib
from escobio.paths import ESCO
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

COLS = ["#e8505b", "#6f8fe8", "#7fb069", "#8a63d2"]
ESCOX_C, AGENT_C = "#6f8fe8", "#e8505b"
SHORT = {"SE jobbland": "SE\nJobbland", "FR eures-escox": "FR EURES\n+ ESCOX", "DE eures": "DE\nEURES",
         "DE eures-escox": "DE EURES\n+ ESCOX"}
TITLE = dict(fontsize=11, loc="center", pad=8)        # same titles as the drift figure

ap = argparse.ArgumentParser()
ap.add_argument("--trace-dir", required=True)
ap.add_argument("--truth", default=None)
ap.add_argument("--timing", default=None)
ap.add_argument("--out", required=True)
ap.add_argument("--stream", default=None, help="stream of the trace (default: the first one)")
a = ap.parse_args()

plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.4, "grid.linewidth": 0.6})
fig, axs = plt.subplots(1, 2, figsize=(12, 4.3), gridspec_kw={"width_ratios": [1.45, 1]})

# ---------------------------------------------------------------- (a) timeline
files = sorted(glob.glob(os.path.join(a.trace_dir, "trace_*.csv")))
if not files:
    raise SystemExit(f"No trace_*.csv in {a.trace_dir}. Run agent_live.py with --trace first.")
tr = pd.concat([pd.read_csv(f) for f in files]).drop_duplicates(["stream", "posting", "skill_id"])
stream = a.stream or tr["stream"].iloc[0]
tr = tr[tr["stream"] == stream].sort_values("posting")
ax = axs[0]
onsets, inj = {}, None
if a.truth and os.path.exists(a.truth):
    t = json.load(open(a.truth, encoding="utf-8"))
    inj = t["injected_skill"].strip().lower()
    names_all = tr.drop_duplicates("skill_id")["skill"].tolist()
    # the injected skill keeps its label; every other traced skill is the new one (ESCOX may give it another label)
    onsets = {n: (t["onset_posting_in_test"] if n.strip().lower() == inj else t.get("new_skill_onset_in_test"))
              for n in names_all}
names = tr.drop_duplicates("skill_id")[["skill_id", "skill"]].values.tolist()
if inj is not None:
    names.sort(key=lambda x: x[1].strip().lower() != inj)  # injected skill first


def legend_name(name):
    """say what each line is, not only the ESCO label"""
    if inj is None:
        return name
    return f"Increased skill: {name}" if name.strip().lower() == inj else f"New skill: {name}"


ymax = 0
for (sid_, name), c in zip(names, COLS):
    d = tr[tr.skill_id == sid_]
    ax.plot(d.posting, d["count"], color=c, lw=1.6, label=legend_name(name))
    ax.plot(d.posting, d.threshold, color=c, lw=1.0, ls="--", alpha=0.9)
    al = d[d.alert == 1]
    if len(al):
        ax.scatter(al.posting.iloc[:1], al["count"].iloc[:1], marker="v", s=70, color=c, edgecolor="white",
                   linewidth=0.8, zorder=5)
        if len(al) > 1:
            ax.scatter(al.posting.iloc[1:], al["count"].iloc[1:], marker="v", s=28, color=c, alpha=0.5, zorder=4)
    ymax = max(ymax, d["count"].max(), d.threshold.max())
    on = onsets.get(name)
    if on is not None:
        ax.axvline(on, color=c, ls=":", lw=1.2, alpha=0.9)
ax.set_ylim(0, ymax * 1.5)                     # headroom so the legend sits above the lines
ax.set_xlabel("Postings in the test period")
ax.set_ylabel("Mentions in the window of 500")
ax.set_title("(a) Synthetic postings", **TITLE)
h, l = ax.get_legend_handles_labels()
h += [Line2D([], [], color="#555555", ls="--", lw=1.0), Line2D([], [], color="#555555", marker="v", ls="", ms=7),
      Line2D([], [], color="#555555", ls=":", lw=1.2)]
l += ["Alert threshold", "First alert", "Start of the change"]
ax.legend(h, l, loc="upper left", ncol=2, frameon=True, fontsize=8.5, columnspacing=1.2)

# ---------------------------------------------------------------- (b) timing
ax = axs[1]
if a.timing:
    s = pd.read_csv(a.timing)
    x = np.arange(len(s))
    w = 0.36
    for k, (col, p95, c, lab) in enumerate((("extraction_ms_median", "extraction_ms_p95", ESCOX_C, "ESCOX extraction"),
                                              ("agent_ms_median", "agent_ms_p95", AGENT_C, "Agent (window and rule)"))):
        med, hi = s[col].to_numpy(), s[p95].to_numpy()
        pos = x + (k - 0.5) * w
        ax.bar(pos, med, w, color=c, label=lab, zorder=3)
        ax.errorbar(pos, med, yerr=[np.zeros(len(med)), hi - med], fmt="none", ecolor="#333333", elinewidth=0.9,
                    capsize=2.5, zorder=4)
        for xp, m, t in zip(pos, med, hi):
            ax.text(xp, t * 1.15, f"{m:.0f} ms" if m >= 10 else f"{m:.2f} ms", ha="center", va="bottom", fontsize=7.8)
    ax.set_yscale("log")
    lo = min(s["agent_ms_median"].min() / 3, 0.01)
    ax.set_ylim(lo, s["extraction_ms_p95"].max() * 60)
    ax.set_xticks(x)
    ax.set_xticklabels([SHORT.get(v, v) for v in s["stream"]], fontsize=8.5)
    ax.set_ylabel("Time per advertisement (ms, log scale)")
    ax.legend(loc="upper right", frameon=True, fontsize=8.5, title="Bar: median, whisker: 95th percentile",
              title_fontsize=7.8)
    ax.set_title("(b) Time per advertisement", **TITLE)
    ax.grid(False, axis="x")
else:
    ax.axis("off")

fig.tight_layout(w_pad=2.5)
for ext in ("png", "pdf"):
    path = f"{a.out}.{ext}"
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fig.savefig(path, dpi=300, bbox_inches="tight")
print(f"Wrote {a.out}.png and {a.out}.pdf")