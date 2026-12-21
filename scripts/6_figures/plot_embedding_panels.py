#!/usr/bin/env python3
# ESCOBio -- encoder benchmark figure.
# Paper section: Fig. 2.  Part of step 6 of the pipeline (see README.md).
"""
Two-panel comparison figures for the skill-embedding evaluation (test split).

  fig_panels_bars.(png|pdf)   (a) synonym retrieval, (b) relatedness ranking: grouped bars, one colour per model
  fig_panels_lines.(png|pdf)  (a) hit@k on all queries, (b) hit@k on hard queries: lines with markers

Reads the baselines_test*.csv files written by evaluate_baselines.py.
Run from the repository root:   python scripts/6_figures/plot_embedding_panels.py
Choose other models:           python scripts/6_figures/plot_embedding_panels.py --models minilm jobbert_v2 minilm_ft minilm_ft_syn
Needs: pandas, matplotlib.
"""
import argparse
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from escobio.paths import WORK

REV = WORK
ap = argparse.ArgumentParser()
ap.add_argument("--results-dir", default=str(REV / "esco_results"))
ap.add_argument("--out-dir", default=str(REV / "figures"))
ap.add_argument("--models", nargs="+",
                default=["minilm", "jobbert_v2", "sapbert", "biobert", "pubmedbert", "escoxlmr", "bm25", "minilm_ft_syn", "minilm_ft"],
                help="keys to plot, in plotting order")
a = ap.parse_args()
res, out = Path(a.results_dir), Path(a.out_dir)
out.mkdir(parents=True, exist_ok=True)

# key -> (label, colour, marker, hatch). Colour follows the model, never its rank.
STYLE = {
    "minilm":              ("MiniLM",                  "#5b9bd5", "s", ""),
    "jobbert_v2":          ("JobBERT-v2",              "#4fbfa8", "D", ""),
    "sapbert":             ("SapBERT",                 "#e377c2", "^", ""),
    "biobert":             ("BioBERT",                 "#e8c04a", "v", ""),
    "pubmedbert":          ("PubMedBERT",              "#9c5b3c", "<", ""),
    "escoxlmr":            ("ESCOXLM-R",               "#ef8a3c", ">", ""),
    "multilingual_minilm": ("Multilingual MiniLM",     "#7fb069", "P", ""),
    "bm25":                ("BM25",                    "#9a9a9a", "x", ""),
    "minilm_ft_syn":       ("MiniLM-FT (synonyms)",    "#d9534f", "o", ""),
    "minilm_ft":           ("MiniLM-FT (syn. + rel.)", "#8c6bc8", "o", ""),
}
LINE_GREY = {}      # not used any more, kept so older lines of code still work
EDGE = "white"
FT = {"minilm_ft_syn", "minilm_ft"}
INK, INK2, GRID = "#0b0b0b", "#52514e", "#bdbcb6"
LEG_FS = 12   # legend font size, increase for a larger legend


def muted(hexcol, mix=0.15):
    """blend a colour with white so the off-the-shelf models recede behind the fine-tuned ones"""
    r, g, b = mpl.colors.to_rgb(hexcol)
    return (r + (1 - r) * mix, g + (1 - g) * mix, b + (1 - b) * mix)

mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.edgecolor": INK2, "axes.linewidth": 0.8,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
})

# ---------------------------------------------------------------- load
files = sorted(res.glob("baselines_test*.csv"))
if not files:
    raise SystemExit(f"no baselines_test*.csv found in {res}")
df = pd.concat([pd.read_csv(p) for p in files], ignore_index=True)
df = df.drop_duplicates(["model", "task", "subset"], keep="last")
df["group"] = df["model"].str.replace(r"_s\d+$", "", regex=True)   # minilm_ft_s13 -> minilm_ft
models = [m for m in a.models if m in set(df.group)]
missing = [m for m in a.models if m not in models]
if missing:
    print("not found in the csv files, skipped:", missing)


def val(group, task, subset, col):
    s = df[(df.group == group) & (df.task == task) & (df.subset == subset)][col].dropna()
    if s.empty:
        return np.nan, 0.0
    return s.mean(), (s.std(ddof=1) if len(s) > 1 else 0.0)


def panel_label(ax, text):
    ax.text(0.02, 0.96, text, transform=ax.transAxes, fontsize=11, fontweight="bold",
            va="top", ha="left", bbox=dict(facecolor="white", edgecolor="none", pad=1.5))


def style_axes(ax):
    ax.grid(True, axis="y", color=GRID, lw=0.6, ls=(0, (4, 3)), zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(length=3)


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(out / f"{name}.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)


def two_row_legend(fig, handles, anchor_y=0.045):
    """legend in two rows that read left to right (matplotlib fills columns first, so reorder the handles)"""
    ncol = int(np.ceil(len(handles) / 2))
    pad = Patch(facecolor="none", edgecolor="none", label=" ")
    hs = list(handles) + [pad] * (2 * ncol - len(handles))
    order = [hs[c + r * ncol] for c in range(ncol) for r in range(2)]
    return fig.legend(handles=order, loc="upper center", ncol=ncol, frameon=False, bbox_to_anchor=(0.5, anchor_y),
                      fontsize=LEG_FS, handlelength=2.2, handleheight=1.3, columnspacing=2.0, labelspacing=0.7)


def handles_bars():
    h = [Patch(facecolor=(STYLE[m][1] if m in FT else muted(STYLE[m][1])), edgecolor=(INK if m in FT else EDGE),
               linewidth=(0.9 if m in FT else 0.5), hatch=STYLE[m][3], label=STYLE[m][0]) for m in models]
    return h


# ---------------------------------------------------------------- figure 1: grouped bars
PANELS = [
    ("(a)", "Synonym retrieval", "Score",
     [("hit@1", "synonym_retrieval", "all", "hit@1"), ("hit@5", "synonym_retrieval", "all", "hit@5"),
      ("hit@10", "synonym_retrieval", "all", "hit@10"), ("MRR", "synonym_retrieval", "all", "mrr"),
      ("hit@1\nhealthcare", "synonym_retrieval", "healthcare", "hit@1"),
      ("hit@1\nno shared word", "synonym_retrieval", "no shared word with gold", "hit@1")]),
    ("(b)", "Relatedness ranking", "Average precision (AP)",
     [("All\nnegatives", "related_AP", "all negatives", "ap"), ("Hard\nnegatives", "related_AP", "hard negatives", "ap"),
      ("Easy\nnegatives", "related_AP", "easy negatives", "ap")]),
]
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw={"width_ratios": [6, 3.2]})
n = len(models)
bw = 0.84 / n
for ax, (letter, title, ylabel, cats) in zip(axes, PANELS):
    x = np.arange(len(cats))
    for i, m in enumerate(models):
        _, colour, _, hatch = STYLE[m]
        is_ft = m in FT
        for j, (_, task, subset, col) in enumerate(cats):
            v, sd = val(m, task, subset, col)
            if np.isnan(v):
                continue
            xpos = x[j] - 0.42 + bw * (i + 0.5)
            ax.bar(xpos, v, width=bw * 0.94, color=(colour if is_ft else muted(colour)), hatch=hatch,
                   edgecolor=(INK if is_ft else EDGE), linewidth=(0.9 if is_ft else 0.5), zorder=(4 if is_ft else 3))
            top = v + (sd if sd >= 0.003 else 0)
            if sd >= 0.003:
                ax.errorbar(xpos, v, yerr=sd, color=INK, capsize=1.8, lw=0.7, zorder=5)
            if is_ft:                          # value on top of the fine-tuned bars
                ax.text(xpos, top + 0.012, f"{v:.2f}", rotation=90, ha="center", va="bottom",
                        fontsize=7, fontweight="bold", color=INK, zorder=6)
    ax.set_xticks(x)
    ax.set_xticklabels([c[0] for c in cats], fontsize=8.5)
    ax.set_ylim(0, 1.2)
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    ax.set_ylabel(ylabel, fontweight="bold")
    style_axes(ax)
    ax.set_title(f"{letter} {title}", fontsize=11, color=INK, loc="center", pad=8)
two_row_legend(fig, handles_bars())
fig.tight_layout(w_pad=2.0)
save(fig, "fig_panels_bars")

# ---------------------------------------------------------------- figure 2: hit@k lines
KS = [("1", "hit@1"), ("5", "hit@5"), ("10", "hit@10")]
LINES = [("(a)", "All queries", "all"), ("(b)", "Hard queries (no shared word)", "no shared word with gold")]
fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.0))
for ax, (letter, title, subset) in zip(axes, LINES):
    for m in models:
        _, colour, marker, _ = STYLE[m]
        ys = [val(m, "synonym_retrieval", subset, c)[0] for _, c in KS]
        is_ft = m in FT
        ax.plot(range(len(KS)), ys, color=(colour if is_ft else muted(colour, 0.35)), marker=marker,
                markersize=(8 if is_ft else 5.5), lw=(2.6 if is_ft else 1.2), markeredgecolor="white",
                markeredgewidth=0.6, zorder=(5 if is_ft else 3))
    ax.set_xticks(range(len(KS)))
    ax.set_xticklabels([k for k, _ in KS])
    ax.set_xlim(-0.2, len(KS) - 0.8)
    ax.set_xlabel("k", fontweight="bold")
    ax.set_ylabel("Hit rate at k", fontweight="bold")
    style_axes(ax)
    ax.grid(True, axis="x", color=GRID, lw=0.6, ls=(0, (4, 3)), zorder=0)
    ax.set_title(f"{letter} {title}", fontsize=11, color=INK, loc="center", pad=8)
hl = [Line2D([0], [0], color=(STYLE[m][1] if m in FT else muted(STYLE[m][1], 0.35)), marker=STYLE[m][2],
             markersize=(8 if m in FT else 5.5), lw=(2.6 if m in FT else 1.2),
             markeredgecolor="white", label=STYLE[m][0]) for m in models]
two_row_legend(fig, hl, anchor_y=0.0)
fig.tight_layout(w_pad=2.0)
save(fig, "fig_panels_lines")

print("models plotted:", [STYLE[m][0] for m in models])
print("written to", out)