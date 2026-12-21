#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- rerun ESCOX at thresholds 0.4-0.7 on a sample.
# Paper section: 3.2.  Part of step 2 of the pipeline (see README.md).
"""
escox_threshold_sweep.py -- rerun the open-source ESCO skill extractor locally at several similarity
thresholds on a random sample, so the threshold is chosen with evidence.

Tool: https:/github.com/KonstantinosPetrakis/esco-skill-extractor   (pip install esco-skill-extractor)
      SkillExtractor(skill_threshold=...)  -> get_skills(list_of_texts) -> list of lists of ESCO URIs

What it does
  1. Draws a country-stratified random sample of ads and profiles that have text (fixed seed).
  2. For each threshold in --thresholds (default 0.3 0.4 0.5 0.6) runs the extractor on the SAME texts.
  3. Writes one pair of files per threshold, with the SAME schema as the analysis files but with the
     newly extracted `skills`, so escox_quality.py can score them directly:
        sweep/demand_t0.40.jsonl, sweep/profiles_t0.40.jsonl, ...
  4. FIDELITY CHECK: compares the stored tracker skills with the local run at each threshold
     (mean Jaccard + share of records with identical sets). The threshold with the highest agreement is
     the one the tracker most probably used. If no threshold agrees well, the tracker used another
     model or version: say so in the paper.
  5. Writes sweep_summary.csv (skills per record, coverage, fidelity per threshold).

Needs the texts. demand_analysis.jsonl keeps `description` unless it was built with --no-text. For profiles
the script looks for the first non-empty of: content, description, bio, text.

Run:
  pip install esco-skill-extractor
  python scripts/2_skill_extraction/escox_threshold_sweep.py --n-ads 5000 --n-profiles 2000
Then, for each threshold:
  python scripts/2_skill_extraction/escox_quality.py --demand sweep/demand_t0.40.jsonl --profiles sweep/profiles_t0.40.jsonl --out-dir sweep/quality_t0.40
"""
import argparse, csv, json, random, sys
from collections import defaultdict
from pathlib import Path
from escobio.paths import WORK, ESCO

DEF_DIR = WORK / "analysis_set"
TEXT_FIELDS = ("description", "content", "bio", "text")
SEED = 42
MIN_CHARS = 100


def read_jsonl(p):
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def text_of(r):
    parts = [str(r.get(k) or "") for k in TEXT_FIELDS]
    t = max(parts, key=len)
    return t.strip()


def uid(x):
    if isinstance(x, dict):
        x = x.get("conceptUri") or x.get("uri") or x.get("id") or ""
    return str(x).rstrip("/").rsplit("/", 1)[-1]


def stratified(recs, n, rng):
    by = defaultdict(list)
    for r in recs:
        by[(r.get("country"), bool(r.get("skills")))].append(r)   # country x already-has-skills
    per = max(1, n // max(1, len(by)))
    out = []
    for c, lst in sorted(by.items(), key=lambda t: str(t[0])):
        rng.shuffle(lst)
        out.extend(lst[:per])
    return out


def make_extractor(SkillExtractor):
    """Build the extractor ONCE (model + ESCO embeddings are cached on disk); the threshold is then a plain
    attribute. Parameter name differs between versions (README: skill_threshold, v0.1.18: skills_threshold),
    so we set whichever exists instead of passing it to the constructor."""
    return SkillExtractor()


def set_threshold(ex, thr):
    hit = False
    for name in ("skills_threshold", "skill_threshold"):
        if hasattr(ex, name):
            setattr(ex, name, thr)
            hit = True
    if not hit:
        sys.exit("This version of esco_skill_extractor has no skills_threshold attribute. "
                 "Run: python -c \"import esco_skill_extractor as e; print(vars(e.SkillExtractor()))\" and send me the output.")


def run_threshold(ex, thr, texts, batch=256):
    set_threshold(ex, thr)
    res = []
    for i in range(0, len(texts), batch):
        res.extend(ex.get_skills(texts[i:i + batch]))
        print(f"   thr {thr}: {min(i + batch, len(texts))}/{len(texts)}", end="\r")
    print()
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demand", default=str(DEF_DIR / "demand_analysis.jsonl"))
    ap.add_argument("--profiles", default=str(DEF_DIR / "profiles_analysis.jsonl"))
    ap.add_argument("--out-dir", default=str(DEF_DIR / "sweep"))
    ap.add_argument("--thresholds", type=float, nargs="+", default=[0.3, 0.4, 0.5, 0.6])
    ap.add_argument("--n-ads", type=int, default=5000)
    ap.add_argument("--n-profiles", type=int, default=2000,
                    help="sample size; use a very large number (e.g. 100000) to run ALL profiles with text")
    ap.add_argument("--profiles-only", action="store_true", help="skip job ads entirely")
    a = ap.parse_args()

    try:
        from esco_skill_extractor import SkillExtractor
    except ImportError:
        sys.exit("pip install esco-skill-extractor")

    rng = random.Random(SEED)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    ads = [] if a.profiles_only else [r for r in read_jsonl(a.demand) if len(text_of(r)) >= MIN_CHARS]
    prof = [r for r in read_jsonl(a.profiles) if len(text_of(r)) >= MIN_CHARS]
    print(f"{len(ads)} ads and {len(prof)} profiles have text of >= {MIN_CHARS} characters")
    if not ads and not a.profiles_only:
        sys.exit("No ad text found. Rebuild the analysis set without --no-text, or point --demand to a file with `description`.")
    ads = stratified(ads, a.n_ads, rng) if ads else []
    prof = stratified(prof, a.n_profiles, rng) if prof else []
    print(f"sample: {len(ads)} ads, {len(prof)} profiles")

    ex = make_extractor(SkillExtractor)
    print(f"extractor model: {getattr(ex, 'model_name', '?')}")
    summary = []
    for thr in a.thresholds:
        row = {"threshold": thr}
        for kind, recs in (("ads", ads), ("profiles", prof)):
            if not recs:
                continue
            new = run_threshold(ex, thr, [text_of(r) for r in recs])
            jac, same, withsk, tot = [], 0, 0, 0
            fn = out / f"{'demand' if kind == 'ads' else 'profiles'}_t{thr:.2f}.jsonl"
            with open(fn, "w", encoding="utf-8") as f:
                for r, sk in zip(recs, new):
                    old = {uid(s) for s in r.get("skills") or []}
                    nw = {uid(s) for s in sk}
                    if old:                      # fidelity only where the tracker stored skills
                        jac.append(len(old & nw) / len(old | nw))
                        same += old == nw
                    withsk += len(nw) > 0
                    tot += len(nw)
                    rr = {k: v for k, v in r.items() if k not in TEXT_FIELDS}
                    rr["skills"] = list(sk)
                    rr["n_skills"] = len(sk)
                    rr["skills_stored_by_tracker"] = r.get("skills") or []
                    f.write(json.dumps(rr, ensure_ascii=False) + "\n")
            n = len(recs)
            row.update({f"{kind}_records": n, f"{kind}_share_with_skill": round(withsk / n, 3),
                        f"{kind}_mean_skills": round(tot / n, 2),
                        f"{kind}_jaccard_vs_tracker": round(sum(jac) / len(jac), 3) if jac else None,
                        f"{kind}_identical_sets": round(same / len(jac), 3) if jac else None})
        summary.append(row)
        print(row)

    cols = sorted({k for r in summary for k in r}, key=lambda k: (k != "threshold", k))
    with open(out / "sweep_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(summary)
    print(f"\nWritten to {out}. Now run escox_quality.py on each threshold's pair of files.")


if __name__ == "__main__":
    main()