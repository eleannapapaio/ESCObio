#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- synonym and relatedness pairs from ESCO, split by skill.
# Paper section: 3.3.  Part of step 2 of the pipeline (see README.md).
r"""
build_esco_pairs.py -- ground truth for the embedding experiments (Step 3), built from ESCO itself, NOT from ESCOX.

ESCO is an expert-made taxonomy, so it contains the answers:
  * synonym pairs : an alternative label of a skill  <->  its preferred label
  * related pairs : two different skills in the same ESCO skill group (positive) / in different groups (negative)

Skills (not pairs) are split into train / dev / test (default 70/15/15, fixed seed). Every pair uses skills of ONE split only,
so test skills are never seen in training, not even as the partner of a training pair.
Optional --healthcare-file (skills_vocabulary_demand.csv / supply, column skill_id): marks the healthcare vocabulary skills
(column `healthcare` in the split file), so results can also be reported for healthcare skills only.

Writes into --out-dir (default: data/work/esco_pairs):
  esco_skills_split.csv          uri, id, label, split, group1, group2, healthcare
  synonym_triplets_{split}.csv   anchor (alt label), positive (preferred label), hard_negative (label of a skill in the same
                                 broad group but a different group), skill_id  -> training / dev loss
  related_pairs_{split}.csv      text_a, text_b, label (1 related, 0 not), kind (same_group / hard_neg / easy_neg)
  retrieval_{split}.csv          query (alt label), gold_id, gold_label ; candidate pool = esco_skills_split.csv rows of that split
  esco_pairs_report.md           sizes

Run:  python scripts/2_encoders/build_esco_pairs.py
"""
import argparse, csv, random
from collections import defaultdict
from pathlib import Path

import pandas as pd
from escobio.paths import WORK, ESCO

ESCO = ESCO
OUT = WORK / "esco_pairs"
HC = [WORK / "skills_vocabulary_demand.csv",
      WORK / "skills_vocabulary_supply.csv"]


def uid(x):
    return str(x).rstrip("/").rsplit("/", 1)[-1]


def col(df, *names):
    low = {c.lower(): c for c in df.columns}
    for n in names:
        if n.lower() in low:
            return low[n.lower()]
    raise SystemExit(f"column {names} not found in {list(df.columns)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--esco", default=str(ESCO))
    ap.add_argument("--out-dir", default=str(OUT))
    ap.add_argument("--healthcare-file", nargs="*", default=[str(p) for p in HC])
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--frac", nargs=3, type=float, default=[0.70, 0.15, 0.15])
    ap.add_argument("--max-pairs-per-skill", type=int, default=5, help="related pairs drawn per skill")
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    esco, out = Path(a.esco), Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    sk = pd.read_csv(esco / "skills_en.csv", dtype=str).fillna("")
    sk["id"] = sk["conceptUri"].map(uid)
    n0 = len(sk)
    sk = sk.drop_duplicates("id", keep="first").reset_index(drop=True)      # skills_en.csv lists a few URIs twice
    if len(sk) < n0:
        print(f"dropped {n0 - len(sk)} duplicate skill rows (same URI)")
    ids = set(sk["id"])

    # hierarchy: parent of every concept (skills and skill groups) --------------------------------------
    br = pd.read_csv(esco / "broaderRelationsSkillPillar_en.csv", dtype=str).fillna("")
    cu, bu = col(br, "conceptUri"), col(br, "broaderUri")
    parent = {}
    for c, b in zip(br[cu], br[bu]):
        parent.setdefault(uid(c), uid(b))

    def up(x):
        """first ancestor that is a skill GROUP (not a skill)"""
        seen = 0
        p = parent.get(x)
        while p is not None and p in ids and seen < 10:
            p, seen = parent.get(p), seen + 1
        return p

    sk["group1"] = sk["id"].map(lambda x: up(x) or "")
    sk["group2"] = sk["group1"].map(lambda g: parent.get(g, g) if g else "")
    print(f"{len(sk):,} skills; with a skill group: {(sk.group1 != '').sum():,}; distinct group1: {sk.group1.nunique():,}; group2: {sk.group2.nunique():,}")

    hc = set()
    for f in a.healthcare_file:
        if Path(f).exists():
            hc |= set(pd.read_csv(f, dtype=str)["skill_id"].map(uid))
    sk["healthcare"] = sk["id"].isin(hc).astype(int)
    print(f"healthcare vocabulary skills marked: {int(sk.healthcare.sum()):,}")

    # split SKILLS (healthcare skills are spread over the splits in the same proportions) ----------------
    split = {}
    for flag in (1, 0):
        sub = sk[sk.healthcare == flag]["id"].tolist()
        rnd.shuffle(sub)
        n = len(sub)
        c1, c2 = int(a.frac[0] * n), int((a.frac[0] + a.frac[1]) * n)
        for i, s in enumerate(sub):
            split[s] = "train" if i < c1 else "dev" if i < c2 else "test"
    sk["split"] = sk["id"].map(split)
    sk["label"] = sk["preferredLabel"]
    sk[["conceptUri", "id", "label", "split", "group1", "group2", "healthcare"]].rename(columns={"conceptUri": "uri"}).to_csv(
        out / "esco_skills_split.csv", index=False, encoding="utf-8")

    lab = dict(zip(sk["id"], sk["label"]))
    by_split = {s: sk[sk.split == s] for s in ("train", "dev", "test")}
    rep = ["# ESCO ground-truth pairs", "", f"seed {a.seed}; split of skills {a.frac}", ""]

    for s, df in by_split.items():
        pool = df["id"].tolist()
        g1 = defaultdict(list); g2 = defaultdict(list)
        for i, r in zip(df["id"], df.itertuples()):
            if r.group1: g1[r.group1].append(i)
            if r.group2: g2[r.group2].append(i)
        own_g1 = dict(zip(df["id"], df["group1"])); own_g2 = dict(zip(df["id"], df["group2"]))

        # synonym triplets + retrieval queries
        trip, retr = [], []
        for r in df.itertuples():
            alts = [x.strip() for x in r.altLabels.split("\n") if x.strip() and x.strip().lower() != r.label.lower()]
            cand = [x for x in g2.get(r.group2, []) if own_g1.get(x) != r.group1] if r.group2 else []
            for al in alts:
                hn = lab[rnd.choice(cand)] if cand else lab[rnd.choice(pool)]
                trip.append((al, r.label, hn, r.id))
                retr.append((al, r.id, r.label))
        with open(out / f"synonym_triplets_{s}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["anchor", "positive", "hard_negative", "skill_id"]); w.writerows(trip)
        with open(out / f"retrieval_{s}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["query", "gold_id", "gold_label"]); w.writerows(retr)

        # related pairs: same group1 (1) / same group2 other group1 (0, hard) / other group2 (0, easy)
        rel = []
        for r in df.itertuples():
            same = [x for x in g1.get(r.group1, []) if x != r.id] if r.group1 else []
            hard = [x for x in g2.get(r.group2, []) if own_g1.get(x) != r.group1] if r.group2 else []
            for _ in range(min(a.max_pairs_per_skill, len(same))):
                rel.append((r.label, lab[rnd.choice(same)], 1, "same_group"))
                if hard:
                    rel.append((r.label, lab[rnd.choice(hard)], 0, "hard_neg"))
                rel.append((r.label, lab[rnd.choice(pool)], 0, "easy_neg"))
        with open(out / f"related_pairs_{s}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["text_a", "text_b", "label", "kind"]); w.writerows(rel)
        rep.append(f"- {s}: {len(df):,} skills ({int(df.healthcare.sum())} healthcare); {len(trip):,} synonym triplets/queries; {len(rel):,} related pairs")
        print(rep[-1])

    # no skill may be in two splits
    assert sk["id"].map(split).notna().all()
    (out / "esco_pairs_report.md").write_text("\n".join(rep), encoding="utf-8")
    print("Written to", out)


if __name__ == "__main__":
    main()