#!/usr/bin/env python3
# ESCOBio -- synthetic postings with a known increase and a new skill.
# Paper section: 4.3.  Part of step 5 of the pipeline (see README.md).
"""Synthetic job postings for testing the agent end to end (agent_live.py).

Each posting is a short English text built from a role, a few generic sentences and a list of skills taken from the
real skill vocabulary (the ESCO labels, so ESCOX should find them again). The skill frequencies follow the
vocabulary (records_with_skill). From a chosen onset in the test period, one gap skill is demanded k times more
often, so that the agent has a known increase to find. A few generic phrases that are not in the vocabulary
(for example "valid driving licence") test the handling of skills outside the vocabulary.

The postings use the structure of the stream SE / jobbland, so that agent_live.py reads them as one stream:
baseline 2024-08..2024-12, test 2025-01..2025-03 (change with --unit-country/--unit-source and the periods in
drift_eval.py). They are synthetic: nothing about them says anything about real demand.

Usage (from the repository root):
    python scripts/5_agent/make_synthetic_postings.py --vocab data/work/skills_vocabulary_demand.csv
        --mismatch data/work/graph_results_occ/mismatch_scores.csv --out data/work/graph_results_occ/synthetic
Then:
    python scripts/5_agent/agent_live.py --jsonl data/work/graph_results_occ/synthetic/synthetic_postings.jsonl --vocab data/work/skills_vocabulary_demand.csv
        --mismatch data/work/graph_results_occ/mismatch_scores.csv --out data/work/graph_results_occ/synthetic/live --limit 0
"""
import argparse
import json
import os

import numpy as np
import pandas as pd
from escobio.paths import ESCO

ROLES = ["registered nurse", "nursing assistant", "care worker", "physician", "dental assistant",
         "physiotherapist", "occupational therapist", "midwife", "radiographer", "pharmacy technician"]
PLACES = ["a regional hospital", "a university clinic", "a municipal care home", "a private practice",
          "a rehabilitation centre", "a community health centre"]
OPENERS = ["We are looking for a {role} to join {place}.", "{place} is hiring a {role}.",
           "Join our team as a {role} at {place}.", "A new position as {role} is open at {place}."]
LEADS = ["Your tasks include:", "You will be responsible for the following:", "In this role you will:",
         "What we expect from you:"]
WRAPS = ["{x}", "{x}", "{x}", "experience in {x}", "knowledge of {x}"]  # most skills appear verbatim
PERKS = ["We offer a permanent contract and flexible working hours.", "Training and development are supported.",
         "We offer a pleasant working environment and a supportive team.", "Shift work is part of the position.",
         "A competitive salary and good pension conditions are offered."]
GENERIC = ["valid driving licence", "good command of the local language", "proficient in Microsoft Excel",
           "willingness to work shifts", "team player", "patient and reliable", "own initiative",
           "experience with electronic patient records", "first aid certificate", "flexible and motivated"]
GEN_URI = "http://data.europa.eu/esco/skill/gen_{}"
NEW_URI = "http://data.europa.eu/esco/skill/newskill_1"
MONTHS_BASE = ["2024-08", "2024-09", "2024-10", "2024-11", "2024-12"]
MONTHS_TEST = ["2025-01", "2025-02", "2025-03"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vocab", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mismatch", default=None, help="mismatch_scores.csv; used to pick a gap skill to increase")
    ap.add_argument("--n-base", type=int, default=3000)
    ap.add_argument("--n-test", type=int, default=3000)
    ap.add_argument("--k", type=float, default=4.0, help="factor by which the chosen skill increases")
    ap.add_argument("--onset", type=float, default=0.4, help="onset as a share of the test period")
    ap.add_argument("--inject-skill", default=None, help="label of the skill to increase (default: a gap skill)")
    ap.add_argument("--mean-skills", type=float, default=5.0)
    ap.add_argument("--generic-rate", type=float, default=0.15, help="probability of each generic phrase per posting")
    ap.add_argument("--new-skill", default="telehealth video consultation", help="phrase that is not in the vocabulary and appears only after --new-onset")
    ap.add_argument("--new-rate", type=float, default=0.06, help="probability of the new phrase per posting after its onset")
    ap.add_argument("--new-onset", type=float, default=0.3)
    ap.add_argument("--country", default="SE")
    ap.add_argument("--source", default="jobbland")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rng = np.random.default_rng(a.seed)

    voc = pd.read_csv(a.vocab)
    ids = voc["skill_id"].astype(str).tolist()
    labels = voc["label"].astype(str).tolist()
    w = voc["records_with_skill"].astype(float).to_numpy()
    w = w / w.sum()

    # choose the skill that will increase
    if a.inject_skill:
        j = labels.index(a.inject_skill)
    else:
        cand = np.arange(len(labels))
        if a.mismatch:
            mm = pd.read_csv(a.mismatch)
            gap = {str(r.demand).strip().lower() for r in mm.itertuples() if r.mismatch >= 1}
            cand = np.array([i for i, l in enumerate(labels) if l.strip().lower() in gap])
        order = cand[np.argsort(-w[cand])]
        j = int(order[min(15, len(order) - 1)])  # a gap skill of moderate frequency
    p_nat = 1 - (1 - w[j]) ** a.mean_skills
    q = min((a.k - 1) * p_nat / (1 - p_nat), 0.9)

    def make_posting(month, day, boosted, new_on=False):
        n = int(np.clip(rng.poisson(a.mean_skills - 1) + 1, 1, 12))
        chosen = list(rng.choice(len(labels), size=min(n, len(labels)), replace=False, p=w))
        if boosted and j not in chosen and rng.random() < q:
            chosen.append(j)
        phrases = [rng.choice(WRAPS).format(x=labels[c]) for c in chosen]
        gi = [k for k in range(len(GENERIC)) if rng.random() < a.generic_rate]
        stored = [f"http://data.europa.eu/esco/skill/{ids[c]}" for c in chosen] + [GEN_URI.format(k) for k in gi]
        if new_on and a.new_skill and rng.random() < a.new_rate:
            phrases.append(a.new_skill)
            stored.append(NEW_URI)
        parts = phrases + [GENERIC[k] for k in gi]
        rng.shuffle(parts)
        role, place = rng.choice(ROLES), rng.choice(PLACES)
        text = (rng.choice(OPENERS).format(role=role, place=place) + " " + rng.choice(LEADS) + " "
                + "; ".join(parts) + ". " + rng.choice(PERKS))
        return dict(country=a.country, source=a.source, month=month, date=f"{month}-{day:02d}", dated=True,
                    temporal_ok=True, synthetic=True, description=text,
                    skills=stored)

    posts = []
    for months, n, test in ((MONTHS_BASE, a.n_base, False), (MONTHS_TEST, a.n_test, True)):
        per = rng.multinomial(n, [1 / len(months)] * len(months))
        block = []
        for m, k_ in zip(months, per):
            for _ in range(k_):
                block.append((m, int(rng.integers(1, 29))))
        block.sort()
        onset_i = int(a.onset * len(block))
        for i, (m, d) in enumerate(block):
            posts.append(make_posting(m, d, boosted=test and i >= onset_i, new_on=test and i >= int(a.new_onset * len(block))))
            if test and i == onset_i:
                onset_date = f"{m}-{d:02d}"

    with open(os.path.join(a.out, "synthetic_postings.jsonl"), "w", encoding="utf-8") as f:
        for r in posts:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    truth = dict(injected_skill=labels[j], skill_id=ids[j], factor=a.k, natural_inclusion_probability=float(p_nat),
                 probability_added_after_onset=float(q), onset_posting_in_test=int(a.onset * a.n_test),
                 onset_date=onset_date, n_baseline=a.n_base, n_test=a.n_test, new_skill=a.new_skill, new_skill_onset_in_test=int(a.new_onset * a.n_test), stream=f"{a.country} {a.source}")
    es = [("http://data.europa.eu/esco/skill/" + i, l) for i, l in zip(ids, labels)]
    es += [(GEN_URI.format(k), g) for k, g in enumerate(GENERIC)] + [(NEW_URI, a.new_skill)]
    pd.DataFrame(es, columns=["conceptUri", "preferredLabel"]).to_csv(os.path.join(a.out, "synthetic_esco_skills.csv"), index=False)
    pd.DataFrame({"label": [l for l in labels[:150]] + ["telehealth video consultations"]}).to_csv(os.path.join(a.out, "synthetic_supply_vocab.csv"), index=False)
    with open(os.path.join(a.out, "ground_truth.json"), "w", encoding="utf-8") as f:
        json.dump(truth, f, indent=2)
    print(json.dumps(truth, indent=2))
    print("\nExample posting:\n" + posts[0]["description"])
    print("\nExample posting (test period):\n" + posts[a.n_base + 5]["description"])
    print(f"\nWrote {len(posts)} postings to {a.out}")


if __name__ == "__main__":
    main()