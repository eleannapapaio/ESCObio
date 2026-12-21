#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- compare extracted skills with the skills ESCO lists for the occupation.
# Paper section: 3.2.  Part of step 2 of the pipeline (see README.md).
"""
escox_quality.py -- computational quality check of the ESCOX skill extraction (no annotators needed).

Reads the frozen analysis files from build_analysis_set.py and answers the question
"how do we know the extracted skills are right?" with four checks:

  1. COVERAGE       share of ads / profiles with >=1 skill, skills per record, by country and source.
  2. OCCUPATION-CONDITIONED AGREEMENT (proxy for ground truth)
        Every record carries ESCO occupation URIs and ESCO lists the skills of each occupation
        (occupationSkillRelations). For each record with a known occupation we compute
          - consistency : share of extracted skills that belong to the occupation's ESCO skill set
          - ess_recall  : share of the occupation's ESSENTIAL skills that were extracted
        and the same numbers for a SHUFFLED control (the occupation set of a random other record of the
        same country). Real >> shuffled means the extraction carries occupation information.
  3. CONCENTRATION  how much of all skill mentions the top-20 skills take, and the top skills per source
        (generic skills such as "work in teams" show up here).
  4. SKILL SPARSITY of the supply side (profiles with and without skills, by country).

It is a PROXY: ESCO occupation profiles are an imperfect reference (an ad may legitimately ask for skills
outside its occupation's list). Say so in the paper.

Inputs
  --demand  demand_analysis.jsonl      --profiles profiles_analysis.jsonl
  --relations occupationSkillRelations_en.csv   (ESCO download; columns occupationUri, relationType, skillUri)
  --skills  skills_en.csv (optional, for readable labels)
Outputs (aggregates only) in --out-dir:
  coverage.csv, agreement_by_source.csv, agreement_by_country.csv, top_skills_by_source.csv,
  concentration.csv, escox_quality_report.md

Run:
  python scripts/2_skill_extraction/escox_quality.py --inspect          # print the structure of the first records and stop
  python scripts/2_skill_extraction/escox_quality.py
"""
import argparse, csv, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path
from escobio.paths import WORK, ESCO

DEF_DIR = WORK / "analysis_set"
ESCO_DIR = ESCO
DEF_REL = ESCO_DIR / "occupationSkillRelations_en.csv"
DEF_SKILLS = ESCO_DIR / "skills_en.csv"
SEED = 42
MIN_CELL = 50            # do not report agreement for cells smaller than this


def uid(x):
    """Last path component of an ESCO URI (so URI formats with/without prefix still match)."""
    if isinstance(x, dict):
        x = x.get("conceptUri") or x.get("uri") or x.get("id") or ""
    return str(x).rstrip("/").rsplit("/", 1)[-1]


def read_jsonl(p):
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def load_relations(p):
    ess, allsk = defaultdict(set), defaultdict(set)
    with open(p, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            o, s = uid(r["occupationUri"]), uid(r["skillUri"])
            allsk[o].add(s)
            if (r.get("relationType") or "").lower() == "essential":
                ess[o].add(s)
    return ess, allsk


def load_labels(p):
    out = {}
    if p and Path(p).exists():
        with open(p, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                out[uid(r["conceptUri"])] = r.get("preferredLabel", "")
    return out


def rec_sets(rec, occ_key, ess, allsk):
    """Union of ESCO skill sets over the record's occupations (ESCO occupations only)."""
    e, a = set(), set()
    for o in rec.get(occ_key) or []:
        o = uid(o)
        if o in allsk:
            a |= allsk[o]
            e |= ess.get(o, set())
    return e, a


def agreement(rec_list, ess, allsk, occ_key, rng):
    """Per-record consistency and essential recall, real vs shuffled occupation sets."""
    sets = [rec_sets(r, occ_key, ess, allsk) for r in rec_list]
    idx = [i for i, (e, a) in enumerate(sets) if a]
    res = {"n_known_occ": len(idx), "cons": [], "rec": [], "cons_sh": [], "rec_sh": []}
    by_country = defaultdict(list)
    for i in idx:
        by_country[rec_list[i].get("country")].append(i)
    for i in idx:
        sk = {uid(s) for s in rec_list[i].get("skills") or []}
        if not sk:
            continue
        e, a = sets[i]
        res["cons"].append(len(sk & a) / len(sk))
        if e:
            res["rec"].append(len(sk & e) / len(e))
        j = rng.choice(by_country[rec_list[i].get("country")])
        e2, a2 = sets[j]
        res["cons_sh"].append(len(sk & a2) / len(sk))
        if e2:
            res["rec_sh"].append(len(sk & e2) / len(e2))
    return res


def mean(x):
    return sum(x) / len(x) if x else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demand", default=str(DEF_DIR / "demand_analysis.jsonl"))
    ap.add_argument("--profiles", default=str(DEF_DIR / "profiles_analysis.jsonl"))
    ap.add_argument("--relations", default=str(DEF_REL))
    ap.add_argument("--skills", default=str(DEF_SKILLS))
    ap.add_argument("--out-dir", default=str(DEF_DIR / "escox_quality"))
    ap.add_argument("--inspect", action="store_true")
    ap.add_argument("--profiles-only", action="store_true", help="skip job ads")
    a = ap.parse_args()

    if a.inspect:
        for name, p in (("demand", a.demand), ("profiles", a.profiles)):
            print(f"--- {name}")
            for i, r in enumerate(read_jsonl(p)):
                r = {k: (v[:3] if isinstance(v, list) else (str(v)[:80] if isinstance(v, str) else v)) for k, v in r.items()}
                print(json.dumps(r, ensure_ascii=False)[:900])
                if i >= 1:
                    break
        return

    rng = random.Random(SEED)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ess, allsk = load_relations(a.relations)
    labels = load_labels(a.skills)
    print(f"{len(allsk)} ESCO occupations with skill relations loaded")

    demand = [] if a.profiles_only else list(read_jsonl(a.demand))
    profiles = list(read_jsonl(a.profiles))
    print(f"{len(demand)} ads, {len(profiles)} profiles")

    # 1 coverage ---------------------------------------------------------------
    cov = defaultdict(lambda: Counter())
    for kind, recs, grp in (("ads", demand, "source"), ("profiles", profiles, None)):
        for r in recs:
            for g in {("ALL", "ALL"), (r.get("country"), r.get(grp) if grp else "ALL")}:
                c = cov[(kind, g[0], g[1])]
                n = len(r.get("skills") or [])
                c["records"] += 1
                c["with_skill"] += n > 0
                c["skills"] += n
    with open(out / "coverage.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kind", "country", "source", "records", "with_skill", "share_with_skill", "mean_skills_per_record"])
        for (k, c_, s), c in sorted(cov.items(), key=lambda t: (t[0][0], str(t[0][1]), str(t[0][2]))):
            w.writerow([k, c_, s, c["records"], c["with_skill"], round(c["with_skill"] / c["records"], 3),
                        round(c["skills"] / c["records"], 2)])

    # 2 agreement with ESCO occupation skill sets ------------------------------
    rows_src, rows_cty, rows_org = [], [], []
    # profiles re-extracted by the earlier re-extraction carry `skills_tracker`: split them by where the skills come from
    for r in profiles:
        if "skills_tracker" in r:
            r["origin"] = "tracker_0.6" if r.get("skills_tracker") else "new_only_0.5"
            r["country_origin"] = f"{r.get('country')}|{r['origin']}"
    for kind, recs, occ_key in (("ads", demand, "occupations"), ("profiles", profiles, "occupation_uris")):
        for dim, rows in (("source", rows_src), ("country", rows_cty), ("origin", rows_org), ("country_origin", rows_org)):
            if dim in ("origin", "country_origin") and not any(dim in r for r in recs):
                continue
            groups = defaultdict(list)
            groups[("ALL", kind)] = recs
            for r in recs:
                v = r.get(dim) if dim in r else "profile"
                groups[(v, kind)].append(r)
            for (v, k), rl in sorted(groups.items(), key=lambda t: str(t[0])):
                res = agreement(rl, ess, allsk, occ_key, rng)
                if len(res["cons"]) < MIN_CELL:
                    continue
                rows.append([k, v, len(rl), res["n_known_occ"], len(res["cons"]),
                             round(mean(res["cons"]), 3), round(mean(res["cons_sh"]), 3),
                             round(mean(res["rec"]), 3), round(mean(res["rec_sh"]), 3)])
    hdr = ["kind", "group", "records", "with_known_occupation", "scored_records",
           "consistency", "consistency_shuffled", "essential_recall", "essential_recall_shuffled"]
    for fn, rows in (("agreement_by_source.csv", rows_src), ("agreement_by_country.csv", rows_cty),
                     ("agreement_by_origin.csv", rows_org)):
        with open(out / fn, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(hdr)
            w.writerows(rows)

    # 3 concentration and top skills -------------------------------------------
    top_rows, conc_rows = [], []
    for kind, recs, grp in (("ads", demand, "source"), ("profiles", profiles, None)):
        by = defaultdict(Counter)
        for r in recs:
            g = r.get(grp) if grp else "profiles"
            for s in {uid(s) for s in r.get("skills") or []}:
                by[g][s] += 1
                by["ALL"][s] += 1
        nrec = Counter(r.get(grp) if grp else "profiles" for r in recs)
        nrec["ALL"] = len(recs)
        for g, cnt in by.items():
            tot = sum(cnt.values())
            top = cnt.most_common(20)
            conc_rows.append([kind, g, nrec[g], len(cnt), round(sum(c for _, c in top) / tot, 3) if tot else 0])
            for rank, (s, c) in enumerate(top[:20], 1):
                top_rows.append([kind, g, rank, s, labels.get(s, ""), c, round(c / nrec[g], 3)])
    with open(out / "concentration.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kind", "group", "records", "distinct_skills", "share_of_mentions_in_top20"])
        w.writerows(sorted(conc_rows, key=str))
    with open(out / "top_skills_by_source.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kind", "group", "rank", "skill_id", "label", "records_with_skill", "share_of_records"])
        w.writerows(sorted(top_rows, key=lambda t: (t[0], str(t[1]), t[2])))

    # report -------------------------------------------------------------------
    allrow = [r for r in rows_src if r[1] == "ALL"]
    lines = ["# ESCOX quality check", "",
             f"Ads: {len(demand):,}; profiles: {len(profiles):,}. ESCO occupations with skill relations: {len(allsk):,}.", ""]
    for r in allrow:
        lines.append(f"- **{r[0]}**: {r[4]:,} records scored; consistency {r[5]} (shuffled {r[6]}); "
                     f"essential recall {r[7]} (shuffled {r[8]}).")
    lines += ["", "Consistency = share of a record's extracted skills that belong to its occupation's ESCO skill set. "
              "Essential recall = share of the occupation's essential skills that were extracted. "
              "Shuffled = same measure against another record's occupation in the same country (control). "
              "This is a proxy for ground truth, not a substitute for human annotation.", "",
              "See coverage.csv, agreement_by_source.csv, agreement_by_country.csv, concentration.csv, top_skills_by_source.csv."]
    (out / "escox_quality_report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nFiles written to {out}")


if __name__ == "__main__":
    sys.exit(main())