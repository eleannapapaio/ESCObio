#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- precision of ESCOX from the judged sheet.
# Paper section: 5.5.  Part of step 2 of the pipeline (see README.md).
r"""
annotation_results.py -- precision of the skill extraction from the manual annotation.

Reads annotation_sheet.csv (filled in: column `correct (1/0/?)`) and annotation_key.csv.
Prints and writes annotation_results.csv:
  * precision per kind (ads / profiles) and score band, with a 95 % Wilson interval
  * precision at thresholds >= 0.5, >= 0.6, >= 0.7, weighting the bands by the number of candidate pairs
    (annotation_band_counts.csv), per kind
  * precision per country
  * with --second FILE (a second annotator's copy): Cohen's kappa on the pairs both annotated

Run:  python scripts/2_skill_extraction/annotation_results.py
      python scripts/2_skill_extraction/annotation_results.py --second annotation_sheet_annotator2.csv
"""
import argparse, csv, math
from collections import defaultdict
from pathlib import Path
from escobio.paths import WORK

DEF_DIR = WORK / "analysis_set" / "annotation"
ORDER = ["0.50-0.60", "0.60-0.70", "0.70+"]


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0, c - h), min(1, c + h)


def read_labels(fn):
    out = {}
    with open(fn, encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        header = next(r)
        ci = [i for i, h in enumerate(header) if h.startswith("correct")][0]
        for row in r:
            if len(row) > ci:
                v = row[ci].strip().lower()
                out[int(row[0])] = 1 if v in ("1", "y", "yes") else 0 if v in ("0", "n", "no") else None
    return out


def kappa(a, b):
    ids = [i for i in a if i in b and a[i] is not None and b[i] is not None]
    if not ids:
        return None, 0
    n = len(ids)
    po = sum(a[i] == b[i] for i in ids) / n
    pa, pb = sum(a[i] for i in ids) / n, sum(b[i] for i in ids) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(DEF_DIR))
    ap.add_argument("--sheet", default="annotation_sheet.csv")
    ap.add_argument("--second", default="")
    a = ap.parse_args()
    d = Path(a.dir)
    lab = read_labels(d / a.sheet)
    key = {}
    with open(d / "annotation_key.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            key[int(r["id"])] = r
    w = {}
    with open(d / "annotation_band_counts.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            w[(r["kind"], r["band"])] = int(r["candidate_pairs"])

    rows = [["group", "n_annotated", "n_correct", "precision", "ci_low", "ci_high"]]
    cell = defaultdict(lambda: [0, 0])
    ctry = defaultdict(lambda: [0, 0])
    for i, v in lab.items():
        if v is None or i not in key:
            continue
        k = key[i]
        cell[(k["kind"], k["band"])][0] += v
        cell[(k["kind"], k["band"])][1] += 1
        ctry[(k["kind"], k["country"])][0] += v
        ctry[(k["kind"], k["country"])][1] += 1
    unsure = sum(v is None for v in lab.values())
    print(f"annotated: {sum(n for _, n in cell.values())}; unsure/blank (excluded): {unsure}\n")
    print("Precision by kind and score band")
    for kind in ("ads", "profiles"):
        for b in ORDER:
            k, n = cell[(kind, b)]
            p, lo, hi = wilson(k, n)
            print(f"  {kind:9s} {b:10s} n={n:3d}  precision {p:.2f}  [{lo:.2f}, {hi:.2f}]")
            rows.append([f"{kind} band {b}", n, k, round(p, 3), round(lo, 3), round(hi, 3)])
    print("\nPrecision at threshold (bands weighted by candidate pairs)")
    for kind in ("ads", "profiles"):
        for thr, bands in ((">=0.5", ORDER), (">=0.6", ORDER[1:]), (">=0.7", ORDER[2:])):
            tot = sum(w.get((kind, b), 0) for b in bands)
            est = 0.0
            for b in bands:
                k, n = cell[(kind, b)]
                if n:
                    est += w.get((kind, b), 0) / tot * (k / n)
            print(f"  {kind:9s} {thr}  precision ~ {est:.2f}")
            rows.append([f"{kind} threshold {thr} (weighted)", "", "", round(est, 3), "", ""])
    print("\nPrecision by country")
    for (kind, c), (k, n) in sorted(ctry.items()):
        p, lo, hi = wilson(k, n)
        print(f"  {kind:9s} {c}  n={n:3d}  precision {p:.2f}  [{lo:.2f}, {hi:.2f}]")
        rows.append([f"{kind} {c}", n, k, round(p, 3), round(lo, 3), round(hi, 3)])
    if a.second:
        kp, n = kappa(lab, read_labels(d / a.second))
        print(f"\nCohen's kappa between the two annotators: {kp:.2f} on {n} pairs" if kp is not None else "\nno overlap")
        rows.append(["kappa", n, "", round(kp, 3) if kp is not None else "", "", ""])
    with open(d / "annotation_results.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


if __name__ == "__main__":
    main()