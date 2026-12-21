#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- apply a threshold (0.6) to the stored scores.
# Paper section: 3.2.  Part of step 2 of the pipeline (see README.md).
r"""
apply_threshold.py -- build analysis files at ANY threshold >= the floor of script 09, without running the model.

Takes the original analysis files (profiles_analysis.jsonl; for ads demand_analysis_t0.50.jsonl, which has the same line order as the score files and no text) and replaces `skills`
by the skills whose stored score is > threshold.

  python scripts/2_skill_extraction/apply_threshold.py --threshold 0.6
  -> demand_sample_t0.60.jsonl (the sampled ads) and profiles_analysis_t0.60.jsonl in the same folder

Then the quality check for that threshold:
  python scripts/2_skill_extraction/escox_quality.py --demand .../demand_sample_t0.60.jsonl --profiles .../profiles_analysis_t0.60.jsonl --out-dir .../escox_quality_t060
"""
import argparse, json
from pathlib import Path
from escobio.paths import WORK

DEF_DIR = WORK / "analysis_set"


def apply(base_file, score_file, out_file, thr):
    """Score lines carry the line number `i` of the base file; only records that have a score line are written
    (so a sample of ads gives a sample file, profiles give the full file)."""
    if Path(base_file).resolve() == Path(out_file).resolve():
        raise SystemExit(f"refusing to overwrite the input file {base_file}")
    sc = {}
    with open(score_file, encoding="utf-8") as fs:
        for ls in fs:
            if ls.strip():
                s = json.loads(ls)
                sc[s["i"]] = s["s"]
    n = kept = 0
    with open(base_file, encoding="utf-8") as fb, open(out_file, "w", encoding="utf-8") as fo:
        for i, lb in enumerate(fb):
            if i not in sc or not lb.strip():
                continue
            r = json.loads(lb)
            if "skills_tracker" not in r:
                r["skills_tracker"] = list(r.get("skills") or [])      # keep the original (tracker) skills
            sk = [u for u, v in sc[i] if v > thr]
            r["skills"] = sk
            r["n_skills"] = len(sk)
            if "has_esco_skill" in r:
                r["has_esco_skill"] = bool(sk)
            fo.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1; kept += bool(sk)
    print(f"{out_file.name}: {n:,} records, {kept:,} with >= 1 skill")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--threshold", type=float, required=True)
    ap.add_argument("--dir", default=str(DEF_DIR))
    ap.add_argument("--ads-scores", default="ads_scores_sample.jsonl", help="score file of the ads (sample by default)")
    ap.add_argument("--only", choices=["ads", "profiles", "both"], default="both")
    a = ap.parse_args()
    d, t = Path(a.dir), a.threshold
    if a.only in ("ads", "both"):
        apply(d / "demand_analysis_t0.50.jsonl", d / a.ads_scores, d / f"demand_sample_t{t:.2f}.jsonl", t)
    if a.only in ("profiles", "both"):
        apply(d / "profiles_analysis.jsonl", d / "profiles_scores.jsonl", d / f"profiles_analysis_t{t:.2f}.jsonl", t)


if __name__ == "__main__":
    main()