#!/usr/bin/env python3
# ESCOBio -- descriptive statistics per country.
# Paper section: 3.1, Table 2.  Part of step 1 of the pipeline (see README.md).
"""
Descriptive statistics per country for the data table (Table tab:data).

For each country and in total: number of records, share (%), distinct occupations,
distinct skills, mean and median number of skills per record. Prints LaTeX rows.

Run from the repository root, e.g.
  python scripts/1_data/data_stats.py --demand data/work/analysis_set/demand_analysis.jsonl --supply data/work/analysis_set/supply_analysis.jsonl
If your field names differ, set them:  --country-field country --skills-field skills --occ-field occupation
Check field names first with:          python scripts/1_data/data_stats.py --demand ... --show-fields
"""
import argparse
import json
from collections import defaultdict

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--demand", required=True)
ap.add_argument("--supply", required=True)
ap.add_argument("--country-field", default="country")
ap.add_argument("--skills-field", default="skills")
ap.add_argument("--occ-field", default="occupation")
ap.add_argument("--show-fields", action="store_true")
a = ap.parse_args()

ORDER = ["DE", "FR", "SE", "NL", "ES", "GR"]
NAMES = {"DE": "Germany", "FR": "France", "SE": "Sweden", "NL": "Netherlands", "ES": "Spain", "GR": "Greece"}
ALIASES = {"germany": "DE", "france": "FR", "sweden": "SE", "netherlands": "NL", "the netherlands": "NL",
           "spain": "ES", "greece": "GR", "el": "GR"}


def norm_country(c):
    c = str(c).strip()
    return ALIASES.get(c.lower(), c.upper())


def load(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def stats(path):
    per = defaultdict(lambda: {"n": 0, "occ": set(), "skills": set(), "k": []})
    for i, r in enumerate(load(path)):
        if a.show_fields and i == 0:
            print(path, "fields:", list(r.keys()))
        sk = r.get(a.skills_field) or []
        if isinstance(sk, str):
            sk = [s for s in sk.split(";") if s]
        sk = set(sk)
        occ = r.get(a.occ_field)
        occs = occ if isinstance(occ, list) else ([occ] if occ else [])
        for key in (norm_country(r.get(a.country_field)), "ALL"):
            d = per[key]
            d["n"] += 1
            d["skills"] |= sk
            d["occ"] |= set(map(str, occs))
            d["k"].append(len(sk))
    return per


dem, sup = stats(a.demand), stats(a.supply)
if a.show_fields:
    raise SystemExit
other = sorted((set(dem) | set(sup)) - set(ORDER) - {"ALL"})
if other:
    print("% other country codes found (not in the table):", other)


def row(name, key):
    d, s = dem[key], sup[key]
    nd, ns = dem["ALL"]["n"], sup["ALL"]["n"]
    md = np.mean(d["k"]) if d["k"] else float("nan")
    ms = np.mean(s["k"]) if s["k"] else float("nan")
    return (f"{name} & {d['n']:,} & {100*d['n']/nd:.1f} & {len(d['occ'])} & {len(d['skills']):,} & {md:.1f} "
            f"& {s['n']:,} & {100*s['n']/ns:.1f} & {len(s['skills']):,} & {ms:.1f} \\\\").replace(",", "{,}")


for c in ORDER:
    print(row(NAMES[c], c))
print("\\midrule")
print(row("Total", "ALL"))
for lab, d in (("demand", dem["ALL"]), ("supply", sup["ALL"])):
    print(f"% {lab}: median skills per record = {np.median(d['k']):.0f}, records with no skill = {sum(k == 0 for k in d['k']):,}")