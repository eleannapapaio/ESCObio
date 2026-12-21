#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- sample of 600 ads to check the most demanded gap skills.
# Paper section: 5.5.  Part of step 2 of the pipeline (see README.md).
r"""
ppi_sample.py -- draw the random sample of advertisements that you annotate for the rectified (PPI) estimates.

Quantity:  an advertisement "has a gap" if it requires at least one of the K most demanded confirmed gap skills (reference list).
Automatic prediction: ESCOX assigned at least one of the reference skills.   Human label (you): the advertisement truly requires one.

Writes into --out-dir (default graph_results_occ/ppi):
  ppi_reference_skills.csv   the K reference skills (keep it next to you while you annotate)
  ppi_sheet.csv              advertisements to annotate: id, country, source, title, text; fill the column  requires_gap  (1 / 0)
  ppi_key.csv                hidden key: id, line number, country, source, ESCOX prediction, predicted reference skills
The sheet does NOT show the ESCOX prediction, so your judgement does not depend on it.

Run (from the repository root):
    python scripts/2_skill_extraction/ppi_sample.py --k 20 --n-per-country 100
"""
import argparse, json, ast, random
from collections import defaultdict
from pathlib import Path
import pandas as pd
from escobio.paths import WORK

REV = WORK
ap = argparse.ArgumentParser()
ap.add_argument("--ads", default=str(REV / "analysis_set" / "demand_analysis.jsonl"))
ap.add_argument("--vocab", default=str(REV / "skills_vocabulary_demand.csv"))
ap.add_argument("--dir", default=str(REV / "graph_results_occ"))
ap.add_argument("--reviewed", default=None)
ap.add_argument("--out-dir", default=None)
ap.add_argument("--k", type=int, default=20)
ap.add_argument("--n-per-country", type=int, default=100)
ap.add_argument("--chars", type=int, default=2000, help="characters of the advertisement text shown")
ap.add_argument("--seed", type=int, default=13)
a = ap.parse_args()
d = Path(a.dir)
out = Path(a.out_dir) if a.out_dir else d / "ppi"
out.mkdir(parents=True, exist_ok=True)
rnd = random.Random(a.seed)

voc = pd.read_csv(a.vocab, dtype=str)
lab2id = dict(zip(voc.label, voc.skill_id))
rv = pd.read_csv(Path(a.reviewed) if a.reviewed else d / "gap_ranking_reviewed.csv")
rv = rv[rv.covered == 0].head(a.k)                       # ranking is by demand, so these are the K most demanded confirmed gaps
ref = {lab2id[l]: l for l in rv.gap_skill if l in lab2id}
pd.DataFrame(dict(rank=range(1, len(ref) + 1), gap_skill=list(ref.values()), advertisements=rv.advertisements.values[:len(ref)])).to_csv(
    out / "ppi_reference_skills.csv", index=False)
print(f"{len(ref)} reference skills")

sid = lambda u: u.rsplit("/", 1)[-1]
def skills_of(r):
    sk = r.get("skills") or []
    if isinstance(sk, str):
        try: sk = ast.literal_eval(sk)
        except Exception: sk = []
    return {sid(u) for u in sk}

# pass 1: country and prediction of every advertisement
lines = defaultdict(list)
with open(a.ads, encoding="utf-8") as f:
    for i, line in enumerate(f):
        r = json.loads(line)
        lines[r.get("country") or "NA"].append(i)
print({c: len(v) for c, v in lines.items()})
pick = {}
for c, v in lines.items():
    for i in rnd.sample(v, min(a.n_per_country, len(v))):
        pick[i] = c

# pass 2: fetch the sampled records
rows = []
with open(a.ads, encoding="utf-8") as f:
    for i, line in enumerate(f):
        if i in pick:
            r = json.loads(line)
            hit = [ref[s] for s in skills_of(r) if s in ref]
            txt = " ".join(str(r.get("description") or "").split())[:a.chars]
            rows.append(dict(line=i, country=pick[i], source=r.get("source"), title=r.get("title"), text=txt, predicted=int(bool(hit)), predicted_skills="; ".join(hit)))
rnd.shuffle(rows)
sheet = pd.DataFrame([dict(id=n, country=r["country"], source=r["source"], title=r["title"], text=r["text"], requires_gap="", notes="") for n, r in enumerate(rows, 1)])
key = pd.DataFrame([dict(id=n, line=r["line"], country=r["country"], source=r["source"], predicted=r["predicted"], predicted_skills=r["predicted_skills"]) for n, r in enumerate(rows, 1)])
sheet.to_csv(out / "ppi_sheet.csv", index=False, encoding="utf-8-sig")
key.to_csv(out / "ppi_key.csv", index=False, encoding="utf-8-sig")
print(f"sheet with {len(sheet)} advertisements written to {out}")
print(key.groupby("country").predicted.agg(["size", "mean"]).round(2).to_string())