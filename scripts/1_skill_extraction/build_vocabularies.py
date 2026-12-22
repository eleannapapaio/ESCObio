#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- demand and supply skill vocabularies (501 / 401 skills).
# Paper section: 3.2, 3.4.  Part of step 1 of the pipeline (see README.md).
r"""
build_vocabularies.py -- the numbers for Step 2 of the paper, from the FINAL extraction (ads and profiles at the same threshold):
  * X: advertisements / profiles with at least one skill (also per country)
  * the demand and the supply vocabulary: (a) all skills found, (b) after the 90 % frequency-coverage criterion,
    (c) after the healthcare cleaning  ->  N_d and N_s
  * the top ten healthcare skills on each side (Figure 2)

Definitions (all reproducible, no manual step):
  frequency = number of records (ads, or profiles) that contain the skill; each record counts a skill once.
  90 % coverage = skills are ranked by frequency; the most frequent ones are kept until they account for 90 % of all
                  skill mentions of that side (--coverage).
  healthcare cleaning = a skill is kept if it is healthcare-relevant. Two reproducible definitions, both taken from
                  collect_profiles.py (the lists used earlier in the project to define healthcare):
                    list        = SKILL_URIS, the medical ESCO skill list
                    occupations = skills in the ESCO skill list (essential or optional) of the MEDICAL_OCCUPATION_IDS
                  --rule picks the headline definition (default occupations: the skills ESCO links to the 106 healthcare
                  occupations, as in the paper; 'list' gives the smaller 868-skill list); the summary reports the vocabulary size under EVERY
                  definition, plus the union ("either") and no cleaning ("none").
                  NOTE: the `occupations` field of an ad holds the occupations the tracker extracted from the TEXT (noisy),
                  it is NOT used here.
  Default order = coverage first, then cleaning (as in the text). --clean-first reverses it.

Run (from the repository root; no arguments needed, the default paths are set):
  python scripts/1_skill_extraction/build_vocabularies.py
"""
import argparse, csv, importlib.util, json
from collections import Counter, defaultdict
from pathlib import Path
from escobio.paths import WORK, ESCO
from escobio import healthcare_vocabulary

REVISED = WORK
DEF = REVISED                                  # outputs go directly into data/work (no subfolder)
DEMAND = REVISED / "analysis_set" / "demand_analysis.jsonl"
PROFILES = REVISED / "analysis_set" / "profiles_analysis.jsonl"
REL = ESCO / "occupationSkillRelations_en.csv"
SKL = ESCO / "skills_en.csv"
EXTRACT = Path(healthcare_vocabulary.__file__)


def uid(x):
    if isinstance(x, dict):
        x = x.get("conceptUri") or x.get("uri") or x.get("id") or ""
    return str(x).rstrip("/").rsplit("/", 1)[-1]


def read_jsonl(p):
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def side_counts(path):
    df, per_c, n, n_sk = Counter(), defaultdict(lambda: [0, 0]), 0, 0
    for r in read_jsonl(path):
        sk = {uid(x) for x in (r.get("skills") or [])}
        n += 1
        n_sk += bool(sk)
        c = per_c[r.get("country")]
        c[0] += 1
        c[1] += bool(sk)
        df.update(sk)
    return df, n, n_sk, per_c


def coverage_keep(df, share):
    tot = sum(df.values())
    keep, cum = set(), 0
    for s, c in df.most_common():
        if cum >= share * tot:
            break
        keep.add(s); cum += c
    return keep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(DEF), help="output folder (default: data/work)")
    ap.add_argument("--demand", default=str(DEMAND))
    ap.add_argument("--profiles", default=str(PROFILES))
    ap.add_argument("--relations", default=str(REL))
    ap.add_argument("--skills", default=str(SKL))
    ap.add_argument("--extract-script", default=str(EXTRACT))
    ap.add_argument("--coverage", type=float, default=0.90)
    ap.add_argument("--rule", choices=["list", "occupations", "either", "none"], default="occupations")
    ap.add_argument("--clean-first", action="store_true")
    a = ap.parse_args()
    d = Path(a.dir)
    dem, pro = Path(a.demand), Path(a.profiles)
    d.mkdir(parents=True, exist_ok=True)

    # healthcare skill sets -------------------------------------------------------------------------------
    spec = importlib.util.spec_from_file_location("ex07", a.extract_script)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    lst = {uid(x) for x in getattr(m, "SKILL_URIS", [])}
    occ_ids = {uid(x) for x in getattr(m, "MEDICAL_OCCUPATION_IDS", [])}
    allsk = defaultdict(set)
    with open(a.relations, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            allsk[uid(r["occupationUri"])].add(uid(r["skillUri"]))
    matched = occ_ids & set(allsk)
    occ_sk = set()
    for o in matched:
        occ_sk |= allsk[o]
    sets = {"list": lst, "occupations": occ_sk, "either": lst | occ_sk, "none": None}
    info = [f"medical skill list (SKILL_URIS): {len(lst):,} skills",
            f"medical occupations (MEDICAL_OCCUPATION_IDS): {len(occ_ids)} given, {len(matched)} found in the ESCO relations; "
            f"their skills: {len(occ_sk):,}"]
    if len(matched) == 0:
        info.append("WARNING: no MEDICAL_OCCUPATION_IDS matched the ESCO relations, rule `occupations` is empty")
    hc = sets[a.rule]
    labels = {}
    try:
        with open(a.skills, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                labels[uid(r["conceptUri"])] = r.get("preferredLabel", "")
    except Exception as e:
        print("WARNING: no skill labels:", e)

    rows, md = [], [f"# Step 2 numbers (files: {dem.name}, {pro.name})", ""]
    md += [f"- coverage criterion: {a.coverage:.0%} of skill mentions; healthcare rule: {a.rule}; "
           f"order: {'cleaning first' if a.clean_first else 'coverage first'}"] + [f"- {x}" for x in info] + [""]
    for side, path in (("demand (ads)", dem), ("supply (profiles)", pro)):
        df, n, n_sk, per_c = side_counts(path)
        raw = set(df)
        clean = (lambda s: s & hc) if hc is not None else (lambda s: s)
        if a.clean_first:
            step_a = clean(raw)
            sub = Counter({s: df[s] for s in step_a})
            final = coverage_keep(sub, a.coverage)
            after_cov, after_clean = final, final
            first_n, second_n = len(step_a), len(final)
        else:
            after_cov = coverage_keep(df, a.coverage)
            final = clean(after_cov)
            first_n, second_n = len(after_cov), len(final)
        md += [f"## {side}", f"- records: {n:,}; with at least one skill: {n_sk:,} ({n_sk / n:.1%})",
               f"- unique skills found: {len(raw):,}",
               f"- after {'cleaning' if a.clean_first else 'coverage'}: {first_n:,}",
               f"- **final vocabulary: {second_n:,}**", "", "per country (records / with skill):"]
        md += [f"  - {c}: {v[0]:,} / {v[1]:,} ({v[1] / v[0]:.1%})" for c, v in sorted(per_c.items(), key=lambda t: str(t[0]))]
        md += ["", "final vocabulary under each healthcare definition (same coverage rule and order):"]
        for rn, hs in sets.items():
            if a.clean_first:
                fin = coverage_keep(Counter({x: df[x] for x in (raw & hs if hs is not None else raw)}), a.coverage)
            else:
                fin = (after_cov & hs) if hs is not None else after_cov
            md.append(f"  - {rn}: {len(fin):,}" + ("   <- headline" if rn == a.rule else ""))
        md += [""]
        top = sorted(((s, df[s]) for s in final), key=lambda t: -t[1])[:10]
        with open(d / f"skills_top10_{'demand' if side.startswith('d') else 'supply'}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["rank", "skill_id", "label", "records_with_skill", "share_of_all_records"])
            for i, (s, c) in enumerate(top, 1):
                w.writerow([i, s, labels.get(s, s), c, round(c / n, 4)])
        with open(d / f"skills_vocabulary_{'demand' if side.startswith('d') else 'supply'}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["skill_id", "label", "records_with_skill"])
            for s in sorted(final, key=lambda s: -df[s]):
                w.writerow([s, labels.get(s, s), df[s]])
        rows.append((side, n, n_sk, len(raw), first_n, second_n))
    (d / "skills_vocabulary_summary.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print("Written: skills_vocabulary_summary.md, skills_top10_demand.csv, skills_top10_supply.csv, skills_vocabulary_demand.csv, skills_vocabulary_supply.csv in", d)


if __name__ == "__main__":
    main()