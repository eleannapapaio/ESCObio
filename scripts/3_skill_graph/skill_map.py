#!/usr/bin/env python3
# ESCOBio -- themes (k-means) and the skill map.
# Paper section: 3.5, 4.2, Fig. 3, Table 4.  Part of step 3 of the pipeline (see README.md).
r"""
skill_map.py -- a semantic map of all demand skills of the graph, grouped into themes.

  * position : the skill labels are encoded with --cluster-encoder (default: MiniLM fine-tuned on synonyms + relatedness,
               which places skills of the same area close together) and projected to 2-D with t-SNE (cosine)
  * colour   : theme = k-means cluster of the same embeddings (silhouette printed for each k in --k-range)
  * size     : number of advertisements that mention the skill
  * style    : status from the skill graph (mismatch_scores.csv, built with the synonym model):
               covered = faded, possibly covered = half-faded, gap = full colour with a dark outline
               (with --gap-review, confirmed gaps get the dark outline and rejected gaps are drawn as covered)
  * names    : the most requested gaps of each theme

Outputs (in --out-dir): fig_skill_map.(png|pdf), theme_table.csv / theme_table.tex, skill_map_points.csv

Run from the repository root:
  python scripts/3_skill_graph/skill_map.py --dir data/work/graph_results_occ --cluster-encoder data/work/models/minilm_ft_s13 --gap-review data/work/graph_results_occ/gap_ranking_reviewed.csv
Look at the printed themes, choose k and name them:
  python scripts/3_skill_graph/skill_map.py ... --k 3 --names "clinical knowledge;patient care tasks;organisational and transversal skills"   (the paper)
"""
import argparse
import textwrap
from pathlib import Path

import matplotlib as mpl
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from sklearn.cluster import KMeans
from sklearn.manifold import TSNE
from sklearn.metrics import silhouette_score
from escobio.paths import WORK

REV = WORK
ap = argparse.ArgumentParser()
ap.add_argument("--dir", default=str(REV / "graph_results_occ"))
ap.add_argument("--cluster-encoder", default=str(REV / "models" / "minilm_ft_s13"),
                help="sentence-transformers model for positions and themes ('tfidf' only for a quick test)")
ap.add_argument("--gap-review", default=None, help="csv with columns gap_skill and covered (1 = a counterpart was found)")
ap.add_argument("--out-dir", default=str(REV / "figures"))
ap.add_argument("--tau", type=float, default=0.75)
ap.add_argument("--k", type=int, default=4)
ap.add_argument("--k-range", default="3,4,5,6")
ap.add_argument("--names", default=None, help="theme names separated by ';', in the printed order")
ap.add_argument("--n-labels", type=int, default=3, help="named gaps per theme")
ap.add_argument("--n-ads", type=float, default=188427)
ap.add_argument("--perplexity", type=float, default=30)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--node-style", default="shaded", help="shaded (highlight on gaps, hatched possibly covered), shadow or flat")
ap.add_argument("--width", type=float, default=6.7, help="width in inches; use the text width of the journal page")
ap.add_argument("--palette", default="nature", help="bright, sunny, nature, jewel or warm")
ap.add_argument("--legend-loc", default="lower right", help="corner of the map for the legend, e.g. 'lower right' or 'upper left'")
ap.add_argument("--from-points", default=None, help="redraw the map from a saved skill_map_points.csv (no encoder)")
a = ap.parse_args()
d, out = Path(a.dir), Path(a.out_dir)
out.mkdir(parents=True, exist_ok=True)

PALETTES = {
    "jewel":  ["#d1495b", "#5e60ce", "#2a9d8f", "#edae49", "#00798c", "#8d6a9f"],   # raspberry, indigo, teal
    "warm":   ["#e76f51", "#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#8ab17d"],   # terracotta, deep blue, teal
    "nature": ["#c8553d", "#3a6ea5", "#588b56", "#f0a202", "#7b506f", "#2d7d7a"],   # brick, steel blue, sage
    "bright": ["#ef6f55", "#4a90d9", "#5cb85c", "#f5b041", "#a569bd", "#45b39d"],   # coral, sky blue, leaf green
    "sunny":  ["#f47c62", "#5aa9e6", "#7bc96f", "#ffc857", "#b388eb", "#4ecdc4"],   # lighter and warmer
}
PAL = PALETTES.get(a.palette, PALETTES["jewel"])
INK = "#1a1a1a"
mpl.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"], "font.size": 9, "figure.facecolor": "white",
                     "savefig.facecolor": "white"})


def draw_map(ms, theme_order, col, a):
    """filled dots = confirmed gaps, open rings = covered, light dots = possibly covered (edges in the theme colour);
    names next to the dots; one compact legend in the emptiest corner of the map"""
    rgba = mpl.colors.to_rgba
    dark = {t: tuple(0.8 * v for v in mpl.colors.to_rgb(c)) for t, c in col.items()}
    cmax = max(ms["count"].max(), 1)
    size = lambda c: 8 + 230 * np.sqrt(np.asarray(c, float) / cmax)
    ms = ms.copy()
    ms["draw"] = np.where(ms.confirmed, "gap", np.where(ms.status == "possibly covered", "possibly", "covered"))
    x0, x1, y0, y1 = ms.x.min(), ms.x.max(), ms.y.min(), ms.y.max()
    w, hgt = x1 - x0, y1 - y0
    W_ = a.width
    fig, ax = plt.subplots(figsize=(W_, max(0.55 * W_, min(0.85 * W_, W_ * hgt / w))))
    from matplotlib.transforms import ScaledTranslation
    style_ = getattr(a, "node_style", "shaded")
    for st, z in (("covered", 2), ("possibly", 3), ("gap", 4)):
        sub = ms[ms.draw == st]
        if sub.empty:
            continue
        cs = [col[t] for t in sub.theme]
        kw = {}
        if st == "covered":
            fc, ec, lw = "none", [rgba(c, 0.5) for c in cs], 1.0
        elif st == "possibly":
            fc, ec, lw = [rgba(c, 0.18) for c in cs], [rgba(c, 0.85) for c in cs], 1.0
            if style_ in ("hatched", "shaded"):
                kw["hatch"] = "//////"           # diagonal hatching in the colour of the edge
        else:
            fc, ec, lw = [rgba(c, 0.88) for c in cs], [dark[t] for t in sub.theme], 0.9
            if style_ == "shadow":
                kw["path_effects"] = [pe.SimplePatchShadow(offset=(1.2, -1.2), shadow_rgbFace="#000000", alpha=0.25),
                                      pe.Normal()]
        sc = ax.scatter(sub.x, sub.y, s=size(sub["count"]), facecolors=fc, edgecolors=ec, linewidths=lw, zorder=z, **kw)
        if st == "gap" and style_ in ("shaded", "hatched"):
            # a soft highlight in the upper left of every gap dot, as on a lit sphere
            for r in sub.itertuples():
                rad = np.sqrt(size(r.count)) / 2          # radius in points
                tr = ax.transData + ScaledTranslation(-0.32 * rad / 72, 0.32 * rad / 72, fig.dpi_scale_trans)
                for k, al in ((0.55, 0.22), (0.32, 0.35)):
                    ax.scatter([r.x], [r.y], s=(2 * rad * k) ** 2, color="white", alpha=al, linewidths=0,
                               transform=tr, zorder=z + 0.1)
    px, py = 0.035 * w, 0.045 * hgt
    ax.set_xlim(x0 - px, x1 + px)
    ax.set_ylim(y0 - py, y1 + py)

    # compact legend in three short columns (themes | status | advertisements), in the emptiest corner
    mk = lambda **k: Line2D([0], [0], marker="o", ls="", **k)
    grey = "#6b6b6b"
    from matplotlib.legend_handler import HandlerPatch
    from matplotlib.patches import Circle, Patch

    class HandlerCircle(HandlerPatch):   # a round, hatched legend key
        def create_artists(self, legend, orig, xd, yd, width, height, fontsize, trans):
            r = 4.0
            c = Circle((width / 2 - xd, height / 2 - yd), r, facecolor=orig.get_facecolor(),
                       edgecolor=orig.get_edgecolor(), hatch=orig.get_hatch(), lw=1.0, transform=trans)
            return [c]
    themes = [mk(markersize=7.5, markerfacecolor=rgba(col[t], 0.85), markeredgecolor=dark[t],
                 label="\n".join(textwrap.wrap(f"{t[:1].upper() + t[1:]} ({int((ms.theme == t).sum())})", 24))) for t in theme_order]
    status = [mk(markersize=7.5, markerfacecolor=rgba(grey, 0.85), markeredgecolor="#4a4a4a", label="Confirmed gap"),
              Patch(facecolor=rgba(grey, 0.18), edgecolor=rgba(grey, 0.85), hatch="//////" if style_ != "flat" else None, label="Possibly covered"),
              mk(markersize=7.5, markerfacecolor="none", markeredgecolor=rgba(grey, 0.6), markeredgewidth=1.0, label="Covered")]
    sizes = [mk(markersize=float(np.sqrt(size(c))), markerfacecolor="none", markeredgecolor="#8a8a8a",
                markeredgewidth=0.9, label=f"{c:,} ads") for c in (100, 1000, 10000) if c <= cmax]
    n = max(len(themes), len(status), len(sizes))
    fill = lambda l: l + [Line2D([0], [0], ls="", label="")] * (n - len(l))
    loc = a.legend_loc
    if loc == "auto":
        cx, cy = 0.45 * w, 0.24 * hgt
        corners = {"lower right": (ms.x > x1 - cx) & (ms.y < y0 + cy), "lower left": (ms.x < x0 + cx) & (ms.y < y0 + cy),
                   "upper right": (ms.x > x1 - cx) & (ms.y > y1 - cy), "upper left": (ms.x < x0 + cx) & (ms.y > y1 - cy)}
        loc = min(corners, key=lambda k: corners[k].sum())
    lg = ax.legend(handles=fill(themes) + fill(status) + fill(sizes), ncol=3,
                   loc=a.legend_loc, frameon=True, fancybox=True,
                   framealpha=0.95, edgecolor="#d5d5d5", fontsize=7.8, labelspacing=0.95, handleheight=1.6,
                   handletextpad=0.5, borderpad=0.7, columnspacing=1.3, handlelength=1.8,
                   handler_map={Patch: HandlerCircle()})
    lg.set_zorder(10)
    # the map fills the whole figure; fix the layout before the names are placed
    fig.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.005)
    # if dots fall under the legend, extend the map downwards just enough to free its corner
    for _ in range(6):
        fig.canvas.draw()
        lb = lg.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transData.inverted())
        inside = ms[(ms.x >= lb.x0) & (ms.x <= lb.x1) & (ms.y >= lb.y0 - 0.02 * hgt) & (ms.y <= lb.y1)]
        if inside.empty:
            break
        lo, hi = ax.get_ylim()
        if "lower" in a.legend_loc:
            ax.set_ylim(lo - (lb.y1 - inside.y.min() + 0.03 * hgt) * 0.6, hi)
        else:
            ax.set_ylim(lo, hi + (inside.y.max() - lb.y0 + 0.03 * hgt) * 0.6)
    # names of the most requested confirmed gaps, next to their dot, with a white halo for readability
    lab = pd.concat([ms[(ms.theme == t) & ms.confirmed].nlargest(a.n_labels, "count") for t in theme_order])
    ink = {t: tuple(0.62 * v for v in mpl.colors.to_rgb(c)) for t, c in col.items()}
    cap = lambda t: t[:1].upper() + t[1:]
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    toD = ax.transData
    ppt = fig.dpi / 72.0                                     # pixels per point
    pts = toD.transform(ms[["x", "y"]].to_numpy())
    rads = np.sqrt(size(ms["count"])) / 2 * ppt              # dot radius in pixels
    axb = ax.get_window_extent(rend)
    lgb = lg.get_window_extent(rend) if lg is not None and lg.axes is ax else None
    placed = []                                               # boxes of the names already placed

    def overlap(b1, b2):
        w_ = min(b1[2], b2[2]) - max(b1[0], b2[0]); h_ = min(b1[3], b2[3]) - max(b1[1], b2[1])
        return max(w_, 0) * max(h_, 0)

    order_lab = lab.sort_values("count", ascending=False)
    for r in order_lab.itertuples():
        txt = "\n".join(textwrap.wrap(cap(r.demand), 22))
        t = ax.text(0, 0, txt, fontsize=8.2, color=ink[r.theme], fontweight="bold", linespacing=1.0, zorder=8,
                    path_effects=[pe.withStroke(linewidth=3.2, foreground="white")])
        bb = t.get_window_extent(rend); tw, th = bb.width, bb.height
        cx, cy = toD.transform((r.x, r.y))
        rd = np.sqrt(size(r.count)) / 2 * ppt
        own = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy) < 1e-6
        best = None
        for ring in (0, 1, 2, 3):
            d = rd + (3 + 9 * ring) * ppt
            for ang in (90, 45, 0, -45, -90, -135, 180, 135):
                ux, uy = np.cos(np.radians(ang)), np.sin(np.radians(ang))
                # anchor the box on the side of the dot it is placed
                x0_ = cx + ux * d - (tw / 2) * (1 - ux) if abs(ux) > 0.3 else cx - tw / 2
                y0_ = cy + uy * d - (th / 2) * (1 - uy) if abs(uy) > 0.3 else cy - th / 2
                if abs(ux) <= 0.3:
                    x0_ = cx - tw / 2
                if abs(uy) <= 0.3:
                    y0_ = cy - th / 2
                box = (x0_, y0_, x0_ + tw, y0_ + th)
                cost = 0.0
                if box[0] < axb.x0 or box[2] > axb.x1 or box[1] < axb.y0 or box[3] > axb.y1:
                    cost += 1e9
                if lgb is not None:
                    cost += 50 * overlap(box, (lgb.x0, lgb.y0, lgb.x1, lgb.y1))
                for pb in placed:
                    cost += 50 * overlap(box, pb)
                m = ~own
                dots = np.c_[pts[m, 0] - rads[m], pts[m, 1] - rads[m], pts[m, 0] + rads[m], pts[m, 1] + rads[m]]
                ox = np.clip(np.minimum(dots[:, 2], box[2]) - np.maximum(dots[:, 0], box[0]), 0, None)
                oy = np.clip(np.minimum(dots[:, 3], box[3]) - np.maximum(dots[:, 1], box[1]), 0, None)
                cost += (ox * oy).sum() * 0.6
                cost += ring * 400 * ppt ** 2                 # prefer the names close to their dot
                if best is None or cost < best[0]:
                    best = (cost, box, ring, ux, uy)
        _, box, ring, ux, uy = best
        placed.append(box)
        xd, yd = toD.inverted().transform((box[0], box[1]))
        t.set_position((xd, yd)); t.set_ha("left"); t.set_va("bottom")
        if ring > 0:                                          # a short line only when the name had to move away
            ex = min(max(cx, box[0]), box[2]); ey = min(max(cy, box[1]), box[3])
            sx, sy = cx + (ex - cx) * rd / max(np.hypot(ex - cx, ey - cy), 1), cy + (ey - cy) * rd / max(np.hypot(ex - cx, ey - cy), 1)
            (a1, b1), (a2, b2) = toD.inverted().transform([(sx, sy), (ex, ey)])
            ax.plot([a1, a2], [b1, b2], color="#8c8c8c", lw=0.6, zorder=7)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    return fig


if a.from_points:
    ms = pd.read_csv(a.from_points)
    ms["confirmed"] = ms["confirmed"].astype(str).str.lower().isin(["true", "1"])
    theme_order = list(dict.fromkeys(ms.sort_values("theme_rank").theme)) if "theme_rank" in ms else list(dict.fromkeys(ms.theme))
    if a.names:
        new = [x.strip() for x in a.names.split(";")]
        ren = dict(zip(theme_order, new))
        ms["theme"] = ms.theme.map(lambda t: ren.get(t, t))
        theme_order = [ren.get(t, t) for t in theme_order]
    col = {t: PAL[i % len(PAL)] for i, t in enumerate(theme_order)}
    fig = draw_map(ms, theme_order, col, a)
    for ext in ("png", "pdf"):
        fig.savefig(out / f"fig_skill_map.{ext}", dpi=300, bbox_inches="tight")
    print("redrawn from", a.from_points, "->", out / "fig_skill_map.png")
    raise SystemExit

# ---------------------------------------------------------------- data
ms = pd.read_csv(d / "mismatch_scores.csv")
ms["count"] = pd.to_numeric(ms["count"], errors="coerce").fillna(0)
ms["status"] = np.where(ms.best_cosine >= 0.9999, "covered", np.where(ms.best_cosine >= a.tau, "possibly covered", "gap"))
ms["confirmed"] = ms.status == "gap"
if a.gap_review:
    gr = pd.read_csv(a.gap_review)
    if "covered" in gr.columns:
        rejected = set(gr.loc[gr["covered"].astype(int) == 1, "gap_skill"])
        ms["confirmed"] = (ms.status == "gap") & ~ms.demand.isin(rejected)
        print(f"gap review: {int(ms.confirmed.sum())} confirmed of {int((ms.status == 'gap').sum())} gaps")
labels = ms.demand.astype(str).tolist()

if a.cluster_encoder == "tfidf":
    from sklearn.feature_extraction.text import TfidfVectorizer
    X = TfidfVectorizer(ngram_range=(1, 2)).fit_transform(labels).toarray()
else:
    from sentence_transformers import SentenceTransformer
    X = SentenceTransformer(a.cluster_encoder).encode(labels, batch_size=64, show_progress_bar=False)
X = X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9)

# ---------------------------------------------------------------- themes
print(f"{len(ms)} demand skills: " + ", ".join(f"{n} {s}" for s, n in ms.status.value_counts().items()))
print("silhouette (cosine) by number of themes:")
for k in [int(x) for x in a.k_range.split(",")]:
    lab = KMeans(k, n_init=20, random_state=a.seed).fit_predict(X)
    print(f"  k = {k}: {silhouette_score(X, lab, metric='cosine'):.3f}")
km = KMeans(a.k, n_init=20, random_state=a.seed).fit(X)
tot = ms["count"].sum()
order = pd.Series(km.labels_).groupby(km.labels_).size().sort_values(ascending=False).index.tolist()
names = [x.strip() for x in a.names.split(";")] if a.names else []
name_of = {t: (names[i] if i < len(names) else f"theme {i + 1}") for i, t in enumerate(order)}
ms["theme"] = [name_of[t] for t in km.labels_]
ms["theme_rank"] = [order.index(t) for t in km.labels_]
col = {name_of[t]: PAL[i % len(PAL)] for i, t in enumerate(order)}

rows = []
for t in order:
    m = km.labels_ == t
    sub = ms[m]
    idx = np.where(m)[0]
    c = km.cluster_centers_[t] / np.linalg.norm(km.cluster_centers_[t])
    typical = [labels[j] for j in idx[np.argsort(-(X[idx] @ c))[:6]]]
    rows.append(dict(
        theme=name_of[t], skills=len(sub),
        covered=int((sub.status == "covered").sum()), possibly=int((sub.status == "possibly covered").sum()),
        gaps=int((sub.status == "gap").sum()), confirmed_gaps=int(sub.confirmed.sum()),
        confirmed_gap_pct=round(100 * sub.confirmed.mean(), 1),
        mention_share_pct=round(100 * sub["count"].sum() / max(tot, 1), 1),
        mentions_on_confirmed_gaps_pct=round(100 * sub.loc[sub.confirmed, "count"].sum() / max(sub["count"].sum(), 1), 1),
        top_gaps="; ".join(sub[sub.confirmed].nlargest(3, "count").demand), typical="; ".join(typical)))
tab = pd.DataFrame(rows)
tab.to_csv(out / "theme_table.csv", index=False)
pd.set_option("display.width", 220)
print()
print(tab.drop(columns=["top_gaps", "typical"]).to_string(index=False))
for r in tab.itertuples():
    print(f"\n{r.theme}\n  typical:  {r.typical}\n  top gaps: {r.top_gaps}")

tex = ["\\begin{tabular}{l rrrrrr}", "\\toprule",
       "Theme & Skills & Covered & Possibly & Confirmed & Share of & Mentions on \\\\",
       " & & & covered & gaps (\\%) & mentions (\\%) & conf.\\ gaps (\\%) \\\\", "\\midrule"]
for r in tab.itertuples():
    tex.append(f"{r.theme} & {r.skills} & {r.covered} & {r.possibly} & {r.confirmed_gaps} ({r.confirmed_gap_pct:.0f}) & "
               f"{r.mention_share_pct:.1f} & {r.mentions_on_confirmed_gaps_pct:.1f} \\\\")
tex += ["\\bottomrule", "\\end{tabular}"]
(out / "theme_table.tex").write_text("\n".join(tex), encoding="utf-8")

# ---------------------------------------------------------------- 2-D map
P = TSNE(2, metric="cosine", perplexity=min(a.perplexity, (len(X) - 1) / 3), init="pca",
         random_state=a.seed).fit_transform(X)
ms["x"], ms["y"] = P[:, 0], P[:, 1]
ms.to_csv(out / "skill_map_points.csv", index=False)
fig = draw_map(ms, [name_of[t] for t in order], col, a)
for ext in ("png", "pdf"):
    fig.savefig(out / f"fig_skill_map.{ext}", dpi=300, bbox_inches="tight")
print("\nwritten to", out, "(fig_skill_map.png/.pdf, theme_table.csv/.tex, skill_map_points.csv)")