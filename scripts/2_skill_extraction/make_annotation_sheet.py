#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- blind sheet to judge the precision of ESCOX.
# Paper section: 5.5.  Part of step 2 of the pipeline (see README.md).
r"""
make_annotation_sheet.py -- build a BLIND annotation sheet to measure the real precision of the skill extraction.

Unit of annotation = one (text passage, extracted ESCO skill) pair. The annotator answers: "Does this passage state,
require or clearly imply this skill?"  1 = yes, 0 = no, ? = cannot decide.

Sampling: for every (country, kind) cell [kind = ads or profiles] and three SCORE BANDS (0.50-0.60, 0.60-0.70, >=0.70)
we draw --per-cell pairs (default 10 -> 6 countries x 2 kinds x 3 bands x 10 = 360 pairs, ~1.5-2 h of work).
Because the bands are sampled separately, precision can be computed for the thresholds 0.5 / 0.6 / 0.7 afterwards (script 12).
The annotator does NOT see the score, country, source or kind (they are in the separate key file).

Outputs (in --out-dir):
  annotation_sheet.csv   id, context, passage, skill, skill_description, correct, note     <- fill in `correct`
  annotation_key.csv     id, kind, country, source, record, score, band                    <- do not open while annotating
  annotation_band_counts.csv   number of candidate pairs per kind and band (weights for script 12)

Run:   python scripts/2_skill_extraction/make_annotation_sheet.py
Open annotation_sheet.csv in Excel (UTF-8). For a second annotator use --seed with the same value (same sheet) and give
them a copy; Cohen's kappa on the overlap is computed by script 12.
"""
import argparse, csv, json, random, re, sys
from collections import defaultdict
from pathlib import Path
from escobio.paths import WORK, ESCO

DEF_DIR = WORK / "analysis_set"
SKILLS_EN = ESCO / "skills_en.csv"
SPLIT = re.compile(r"\r|\n|\t|\.|\,|\;|and|or")      # identical to the package
BANDS = [("0.50-0.60", 0.50, 0.60), ("0.60-0.70", 0.60, 0.70), ("0.70+", 0.70, 9.0)]


def band_of(x):
    for n, lo, hi in BANDS:
        if lo < x <= hi:
            return n
    return None


def scored_pieces(ex, texts, floor):
    """per text: list of (piece, uuid, score) for every text piece whose best skill scores > floor"""
    import torch
    from itertools import chain
    from sentence_transformers import util
    pieces = [[s for s in SPLIT.split(t.strip()) if s.strip()] for t in texts]
    flat = list(chain.from_iterable(pieces))
    if not flat:
        return [[] for _ in texts]
    emb = ex._model.encode(flat, device=ex.device, normalize_embeddings=True, convert_to_tensor=True)
    sc, ix = torch.max(util.dot_score(emb, ex._skill_embeddings), dim=-1)
    sc, ix = sc.tolist(), ix.tolist()
    out, p = [], 0
    for pc in pieces:
        out.append([(pc[k - p], str(ex._skill_ids[ix[k]]), sc[k]) for k in range(p, p + len(pc)) if sc[k] > floor])
        p += len(pc)
    return out


def load_labels(path):
    lab = {}
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                u = str(r.get("conceptUri", "")).rstrip("/").rsplit("/", 1)[-1]
                lab[u] = (r.get("preferredLabel", ""), (r.get("description", "") or "")[:200].replace("\n", " "))
    except Exception as e:
        print("WARNING: could not read skills_en.csv:", e)
    return lab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demand", default=str(DEF_DIR / "demand_analysis.jsonl"))
    ap.add_argument("--profiles", default=str(DEF_DIR / "profiles_analysis.jsonl"))
    ap.add_argument("--skills", default=str(SKILLS_EN))
    ap.add_argument("--out-dir", default=str(DEF_DIR / "annotation"))
    ap.add_argument("--per-cell", type=int, default=10, help="pairs per country x kind x band")
    ap.add_argument("--records-per-cell", type=int, default=250, help="records drawn per country x kind before sampling pairs")
    ap.add_argument("--exclude-sources", default="lesjeudis,jobbguru")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    try:
        from esco_skill_extractor import SkillExtractor
    except ImportError:
        sys.exit("pip install esco-skill-extractor")
    rnd = random.Random(a.seed)
    excl = {x.strip() for x in a.exclude_sources.split(",") if x.strip()}
    labels = load_labels(a.skills)

    # 1. draw records per (kind, country)
    pool = defaultdict(list)
    for kind, fn, field in (("ads", a.demand, "description"), ("profiles", a.profiles, "content")):
        with open(fn, encoding="utf-8") as f:
            for i, line in enumerate(f):
                if not line.strip():
                    continue
                r = json.loads(line)
                t = str(r.get(field) or "").strip()
                if t and r.get("source") not in excl:
                    pool[(kind, r.get("country"))].append((i, r.get("source") or "profiles", t))
    ex = SkillExtractor()
    cand = defaultdict(list)           # (kind, country, band) -> list of pairs
    counts = defaultdict(int)          # (kind, band) -> number of candidate pairs
    for (kind, country), recs in sorted(pool.items(), key=lambda t: str(t[0])):
        take = rnd.sample(recs, min(a.records_per_cell, len(recs)))
        print(f"{kind} {country}: {len(recs):,} records with text -> {len(take)} drawn")
        for b in range(0, len(take), 32):
            chunk = take[b:b + 32]
            res = scored_pieces(ex, [t for _, _, t in chunk], 0.50)
            for (i, src, text), prs in zip(chunk, res):
                seen = set()
                for piece, u, s in prs:
                    bd = band_of(s)
                    if bd is None or (piece, u) in seen:
                        continue
                    seen.add((piece, u))
                    pos = text.find(piece)
                    ctx = text[max(0, pos - 120): pos + len(piece) + 120] if pos >= 0 else piece
                    cand[(kind, country, bd)].append((i, src, ctx.replace("\n", " "), piece.strip(), u, s))
                    counts[(kind, bd)] += 1

    # 2. sample pairs per cell (at most 2 per record)
    sheet, key = [], []
    for (kind, country, bd), pairs in sorted(cand.items(), key=lambda t: str(t[0])):
        rnd.shuffle(pairs)
        per_rec, chosen = defaultdict(int), []
        for p in pairs:
            if per_rec[p[0]] < 2:
                chosen.append(p); per_rec[p[0]] += 1
            if len(chosen) >= a.per_cell:
                break
        if len(chosen) < a.per_cell:
            print(f"  note: {kind} {country} {bd}: only {len(chosen)} pairs available")
        for p in chosen:
            key.append((kind, country, bd, p))
    rnd.shuffle(key)
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    with open(out / "annotation_sheet.csv", "w", encoding="utf-8-sig", newline="") as fs, \
            open(out / "annotation_key.csv", "w", encoding="utf-8-sig", newline="") as fk:
        ws, wk = csv.writer(fs), csv.writer(fk)
        ws.writerow(["id", "context", "passage", "skill", "skill_description", "correct (1/0/?)", "note"])
        wk.writerow(["id", "kind", "country", "source", "record", "skill_id", "score", "band"])
        for n, (kind, country, bd, (i, src, ctx, piece, u, s)) in enumerate(key, 1):
            lab, desc = labels.get(u, (u, ""))
            ws.writerow([n, ctx, piece, lab, desc, "", ""])
            wk.writerow([n, kind, country, src, i, u, round(s, 4), bd])
    with open(out / "annotation_band_counts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["kind", "band", "candidate_pairs"])
        for (kind, bd), c in sorted(counts.items()):
            w.writerow([kind, bd, c])
    print(f"\n{len(key)} pairs written to {out}")


if __name__ == "__main__":
    main()