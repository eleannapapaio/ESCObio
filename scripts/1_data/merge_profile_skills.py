#!/usr/bin/env python3
# ESCOBio -- add ESCOX skills from profile text to the listed skills.
# Paper section: 3.1.  Part of step 1 of the pipeline (see README.md).
"""
Add the ESCOX skills extracted from profile text (profiles_scores.jsonl, score >= threshold)
to the provider skills of each profile, and write a new jsonl for data_stats.py.

  python scripts/1_data/merge_profile_skills.py
  python scripts/1_data/data_stats.py --demand data/work/analysis_set/demand_analysis.jsonl --supply data/work/analysis_set/profiles_merged_t0.60.jsonl --occ-field occupation_blocks
"""
import argparse
import json
from escobio.paths import WORK

ap = argparse.ArgumentParser()
ap.add_argument("--profiles", default=str(WORK / "analysis_set" / "profiles_analysis.jsonl"))
ap.add_argument("--scores", default=str(WORK / "analysis_set" / "profiles_scores.jsonl"))
ap.add_argument("--threshold", type=float, default=0.6)
ap.add_argument("--out", default=None)
a = ap.parse_args()
out = a.out or rf"data/work/analysis_set\profiles_merged_t{a.threshold:.2f}.jsonl"

text_skills = {}
with open(a.scores, encoding="utf-8") as f:
    for line in f:
        r = json.loads(line)
        pairs = r["s"] if isinstance(r["s"], list) else json.loads(r["s"])
        text_skills[int(r["i"])] = {u for u, sc in pairs if float(sc) >= a.threshold}

n = n_prov = n_text = n_any = n_text_only = 0
with open(a.profiles, encoding="utf-8") as f, open(out, "w", encoding="utf-8") as g:
    for i, line in enumerate(f):
        r = json.loads(line)
        prov = set(r.get("skills") or [])
        txt = text_skills.get(i, set())
        merged = prov | txt
        n += 1
        n_prov += bool(prov)
        n_text += bool(txt)
        n_any += bool(merged)
        n_text_only += bool(txt) and not prov
        r["skills_provider"] = sorted(prov)
        r["skills"] = sorted(merged)
        r["n_skills"] = len(merged)
        g.write(json.dumps(r, ensure_ascii=False) + "\n")

if n != len(text_skills):
    print(f"WARNING: {n} profiles but {len(text_skills)} score rows; check that 'i' is the line number")
print(f"profiles: {n:,}")
print(f"  with provider skills:        {n_prov:,}")
print(f"  with text skills (>= {a.threshold}): {n_text:,}")
print(f"  with text skills only:       {n_text_only:,}")
print(f"  with at least one skill:     {n_any:,} ({100*n_any/n:.1f}%)")
print("written to", out)