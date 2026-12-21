#!/usr/bin/env python3
# ESCOBio -- share of healthcare-related skills per record.
# Paper section: 3.1, Table 2.  Part of step 1 of the pipeline (see README.md).
"""
Share of healthcare-related skills per record, by country.

A skill counts as healthcare-related if ESCO links it (essential or optional) to at least one
healthcare occupation. The healthcare occupations are taken from --occupations-file (one URI per line)
or, if not given, from the occupation_blocks of the demand and supply files.

For each record with at least one skill: share = healthcare skills / all skills.
Prints, per country: mean share per ad and per profile (%), as LaTeX cells.

  python scripts/1_data/health_share.py --esco-relations data/esco/occupationSkillRelations_en.csv
"""
import argparse
import csv
import json
from collections import defaultdict
from escobio.paths import WORK, ESCO

ap = argparse.ArgumentParser()
ap.add_argument("--demand", default=str(WORK / "analysis_set" / "demand_analysis.jsonl"))
ap.add_argument("--supply", default=str(WORK / "analysis_set" / "profiles_merged_t0.60.jsonl"))
ap.add_argument("--esco-relations", required=True)
ap.add_argument("--occupations-file", default=None)
a = ap.parse_args()

ORDER = ["DE", "FR", "SE", "NL", "ES", "GR"]
NAMES = {"DE": "Germany", "FR": "France", "SE": "Sweden", "NL": "Netherlands", "ES": "Spain", "GR": "Greece"}


def load(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


# 1. healthcare occupations
if a.occupations_file:
    occ = {l.strip() for l in open(a.occupations_file, encoding="utf-8") if l.strip()}
else:
    occ = set()
    for path in (a.demand, a.supply):
        for r in load(path):
            occ |= set(r.get("occupation_blocks") or [])
print(f"% healthcare occupations used: {len(occ)}")

# 2. healthcare skills = skills ESCO links to those occupations
hs = set()
with open(a.esco_relations, encoding="utf-8-sig") as f:
    rd = csv.DictReader(f)
    oc = next(c for c in rd.fieldnames if c.lower().startswith("occupationuri"))
    sc = next(c for c in rd.fieldnames if c.lower().startswith("skilluri"))
    for row in rd:
        if row[oc] in occ:
            hs.add(row[sc])
print(f"% healthcare-related ESCO skills: {len(hs):,}")


# 3. share per record
def shares(path):
    per = defaultdict(list)
    for r in load(path):
        sk = set(r.get("skills") or [])
        if not sk:
            continue
        s = len(sk & hs) / len(sk)
        per[str(r.get("country", "")).upper()].append(s)
        per["ALL"].append(s)
    return per


d, s = shares(a.demand), shares(a.supply)
m = lambda xs: 100 * sum(xs) / len(xs) if xs else float("nan")
print("% Country & healthcare share per ad (%) & healthcare share per profile (%)")
for c in ORDER + ["ALL"]:
    print(f"{NAMES.get(c, 'Total')} & {m(d[c]):.1f} & {m(s[c]):.1f}")