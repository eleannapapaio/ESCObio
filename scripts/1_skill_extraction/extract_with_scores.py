#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- run ESCOX once and keep the score of every skill.
# Paper section: 3.2.  Part of step 2 of the pipeline (see README.md).
"""
extract_with_scores.py -- run the ESCO skill extractor ONCE and keep the similarity SCORE of every skill it finds
(down to --floor, default 0.40). Any threshold >= floor (0.5, 0.6, 0.7 ...) can then be applied later WITHOUT
re-running the model (script 10). This is the basis of the robustness check.

Same extractor and same text splitting as esco-skill-extractor (each text piece keeps its single most similar skill;
a skill is kept if score > threshold). For a skill found in several pieces of one text, the highest score is kept.

* Output: one line per input record, SAME ORDER as the input, so it can be joined by line number:
      {"i": 17, "s": [["<skill uri id>", 0.612], ...]}
* RESUMABLE (same logic as 07): run the same command again after a stop.
* Speed is the same as 07 (about 7 ads/s on your CPU, so ~7 h for all ads; profiles ~10 min).

Run (profiles first, then ads):
  python scripts/2_skill_extraction/extract_with_scores.py --kind profiles
  python scripts/2_skill_extraction/extract_with_scores.py --kind ads
Sample (recommended, ~19,000 ads, ~45 min):
  python scripts/2_skill_extraction/extract_with_scores.py --kind ads --sample-cap 1500
Speed test:  python scripts/2_skill_extraction/extract_with_scores.py --kind ads --limit 300
"""
import argparse, json, re, sys, time
from pathlib import Path
from escobio.paths import WORK, ESCO

DEF_DIR = WORK / "analysis_set"
SPLIT = re.compile(r"\r|\n|\t|\.|\,|\;|and|or")      # identical to the package


def scored_skills(ex, texts, floor):
    import torch
    from itertools import chain
    from sentence_transformers import util
    pieces = [[s for s in SPLIT.split(t.strip()) if s] for t in texts]
    flat = list(chain.from_iterable(pieces))
    if not flat:
        return [[] for _ in texts]
    emb = ex._model.encode(flat, device=ex.device, normalize_embeddings=True, convert_to_tensor=True)
    sc, ix = torch.max(util.dot_score(emb, ex._skill_embeddings), dim=-1)
    sc, ix = sc.tolist(), ix.tolist()
    out, p = [], 0
    for pc in pieces:
        best = {}
        for k in range(p, p + len(pc)):
            if sc[k] > floor:
                u = str(ex._skill_ids[ix[k]])
                if sc[k] > best.get(u, 0.0):
                    best[u] = sc[k]
        out.append([[u, round(v, 3)] for u, v in best.items()])
        p += len(pc)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["profiles", "ads"], required=True)
    ap.add_argument("--input", default="")
    ap.add_argument("--out-dir", default=str(DEF_DIR))
    ap.add_argument("--floor", type=float, default=0.40)
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sample-cap", type=int, default=0,
                    help="ads only: take at most N ads per (country, source) group, chosen at random with a fixed seed "
                         "(small groups are taken whole). 0 = all ads")
    ap.add_argument("--exclude-sources", default="", help="ads only, comma separated, e.g. lesjeudis,jobbguru")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    try:
        from esco_skill_extractor import SkillExtractor
    except ImportError:
        sys.exit("pip install esco-skill-extractor")

    field = "content" if a.kind == "profiles" else "description"
    src = a.input or str(DEF_DIR / ("profiles_analysis.jsonl" if a.kind == "profiles" else "demand_analysis.jsonl"))
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    tag = ("_sample" if a.sample_cap else "") + ("_test" if a.limit else "")
    fn = out / (f"{a.kind}_scores" + tag + ".jsonl")

    chosen = None                       # line numbers to process (sample), sorted
    if a.kind == "ads" and (a.sample_cap or a.exclude_sources):
        import random
        excl = {x.strip() for x in a.exclude_sources.split(",") if x.strip()}
        groups = {}
        with open(src, encoding="utf-8") as fi:
            for i, line in enumerate(fi):
                if not line.strip():
                    continue
                r = json.loads(line)
                if r.get("source") in excl:
                    continue
                groups.setdefault((r.get("country"), r.get("source")), []).append(i)
        rnd = random.Random(a.seed)
        chosen = []
        for g, ids in sorted(groups.items(), key=lambda t: str(t[0])):
            take = ids if (not a.sample_cap or len(ids) <= a.sample_cap) else rnd.sample(ids, a.sample_cap)
            chosen += take
            print(f"  {g[0]} / {g[1]}: {len(ids):,} ads -> {len(take):,}")
        chosen = sorted(chosen)
        print(f"sample: {len(chosen):,} ads")

    done = 0
    if fn.exists():
        good = []
        for ln in open(fn, "rb").read().split(b"\n"):
            if not ln.strip():
                continue
            try:
                json.loads(ln); good.append(ln)
            except Exception:
                break
        with open(fn, "wb") as f:
            f.write(b"\n".join(good) + (b"\n" if good else b""))
        done = len(good)
        print(f"resuming: {done} records already in {fn.name}")

    ex = SkillExtractor()
    t0, n, buf = time.time(), 0, []

    def flush(buf, fo):
        res = scored_skills(ex, [t for _, t in buf], a.floor)
        for (i, _), s in zip(buf, res):
            fo.write(json.dumps({"i": i, "s": s}, ensure_ascii=False) + "\n")
        fo.flush()

    with open(src, encoding="utf-8") as fi, open(fn, "a", encoding="utf-8") as fo:
        order = {i: k for k, i in enumerate(chosen)} if chosen is not None else None
        for i, line in enumerate(fi):
            k = order.get(i, -1) if order is not None else i       # position among the records to process
            if order is not None and k < 0:
                continue
            if a.limit and k >= a.limit:
                break
            if k < done:
                continue
            r = json.loads(line) if line.strip() else {}
            buf.append((i, str(r.get(field) or "").strip()))
            if len(buf) >= a.batch:
                flush(buf, fo); n += len(buf); buf = []
                print(f"  {i + 1} records | {n / max(time.time() - t0, 1e-9):.1f}/s", end="\r")
        if buf:
            flush(buf, fo); n += len(buf)
    print(f"\nWritten: {fn}  ({n} new records this session)")
    if a.limit:
        print(f"Speed test: {n / max(time.time() - t0, 1e-9):.1f}/s")


if __name__ == "__main__":
    main()