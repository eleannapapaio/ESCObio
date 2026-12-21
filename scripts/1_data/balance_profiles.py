#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- select the healthcare profiles kept for the study.
# Paper section: 3.1.  Part of step 1 of the pipeline (see README.md).
"""
balance_profiles.py -- OFFLINE (no request to the tracker). Builds the balanced profile set from what
collect_profiles.py downloaded.

Per country: about as many profiles as job postings (never more) = ceil(RATIO * postings) - profiles you already have.
A profile is kept only if it  (a) is from a wanted country,  (b) has >= 1 medical skill (SKILL_URIS of script 07),
(c) is NEW (not in your existing profiles file), usable = ESCO skill OR bio >= 100 chars, healthcare = medical skill OR healthcare keyword, (d) fits under the country target (random sample, fixed seed).
full_name and url are dropped. Writes the selected profiles (same block structure as your other profile files)
and a table postings vs profiles per country, with bars.

Run:  python scripts/1_data/balance_profiles.py            (optionally --ratio 0.5 --countries DE FR SE NL ES)
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import math
import random
import re
from collections import Counter
from pathlib import Path
from escobio.paths import RAW, ESCO
from escobio import healthcare_vocabulary

DATA_DIR = RAW
RAW_DOWNLOAD = DATA_DIR / "processed" / "medical_occupations_profiles_records.json"
JOBS_FILE = DATA_DIR / "raw" / "healthcare_occupations_jobs_full.json"
EXISTING_PROFILES = [DATA_DIR / "processed" / "healthcare_occupations_profiles_with_labels.json"]
SELECTED_FILE = DATA_DIR / "processed" / "healthcare_profiles_matched_to_demand.json"
EXTRACT_SCRIPT = Path(healthcare_vocabulary.__file__)

COUNTRIES = ["DE", "FR", "SE", "NL", "ES", "GR"]
RATIO = 1.0
MIN_POSTINGS = 100
TEXT_CAP = 1                     # keep the FIRST copy of an identical text (same rule as the audit); use 5 for a sensitivity check
DROP_FIELDS = ["full_name", "url"]
SEED = 42

NAMES = {"AT": "Austria", "BE": "Belgium", "BG": "Bulgaria", "HR": "Croatia", "CY": "Cyprus", "CZ": "Czechia",
         "DK": "Denmark", "EE": "Estonia", "FI": "Finland", "FR": "France", "DE": "Germany", "GR": "Greece",
         "HU": "Hungary", "IE": "Ireland", "IT": "Italy", "LV": "Latvia", "LT": "Lithuania", "LU": "Luxembourg",
         "MT": "Malta", "NL": "Netherlands", "PL": "Poland", "PT": "Portugal", "RO": "Romania", "SK": "Slovakia",
         "SI": "Slovenia", "ES": "Spain", "SE": "Sweden", "GB": "United Kingdom", "NO": "Norway", "CH": "Switzerland"}
BY_NAME = {v.casefold(): k for k, v in NAMES.items()}
BY_NAME.update({"czech republic": "CZ", "the netherlands": "NL", "uk": "GB", "great britain": "GB"})
SENT = {"", "empty", "--", "null", "none", "nan", "n/a", "na", "unknown"}
SOURCE_ALIAS = {"jobbland.se": "jobbland", "jobbguru.se": "jobbguru", "lesjeudis.com": "lesjeudis", "jobmedic.co.uk": "jobmedic"}


def missing(v):
    return v is None or (isinstance(v, str) and v.strip().lower() in SENT)


def iso2(v):
    if missing(v):
        return "MISSING"
    s = str(v).strip()
    u = {"EL": "GR", "UK": "GB"}.get(s.upper(), s.upper())
    return u if len(u) == 2 and u in NAMES else BY_NAME.get(s.casefold(), "OTHER")


import unicodedata

_HC = ["nurs", "physician", "doctor", "medic", "pharmac", "physio", "therap", "clinic", "hospital", "patient",
       "health", "caregiver", "midwi", "surgeon", "dental", "dentist", "radiolog", "paramedic", "ambulance",
       "infirm", "medecin", "kinesi", "soignant", "hopital", "sante", "pflege", "kranken", "arzt", "aerzt",
       "klinik", "apothek", "gesundheit", "hebamme", "verpleeg", "zorg", "ziekenhuis", "huisarts",
       "sjukskoters", "sjukhus", "lakare", "omsorg", "vard", "enferm", "farmac", "fisioter",
       "νοσηλ", "ιατρ", "φαρμακ", "φυσικοθεραπ", "νοσοκομ", "οδοντ", "μαια", "ακτινολ", "διατροφ", "υγεια", "υγειον"]


def fold(t):
    t = unicodedata.normalize("NFKD", str(t).casefold())
    return "".join(ch for ch in t if not unicodedata.combining(ch))


HC_STEMS = sorted({fold(x) for x in _HC})
BIO_MIN_CHARS = 100          # same rule as the audit: a bio of >= 100 characters is usable text


def has_bio(r):
    c = r.get("content")
    return (not missing(c)) and len(str(c).strip()) >= BIO_MIN_CHARS


def hc_hit(r):
    t = fold(f"{r.get('occupation') or ''} {r.get('content') or ''} {r.get('company') or ''}")
    return any(x in t for x in HC_STEMS)


def classify(r, med):
    """-> 'no_text_or_skill' | 'not_healthcare' | 'usable'. usable = (ESCO skill OR bio) AND (medical skill OR healthcare keyword)."""
    sk = set(r.get("skills") or [])
    if not sk and not has_bio(r):
        return "no_text_or_skill"
    if (sk & med) or hc_hit(r):
        return "usable"
    return "not_healthcare"


def key(r):
    return f"{SOURCE_ALIAS.get(str(r.get('source')).lower(), r.get('source'))}|{r.get('source_id')}"


def blocks(path):
    try:
        import ijson
        with open(path, "rb") as f:
            for b in ijson.items(f, "item"):
                yield b
    except ImportError:
        with open(path, "r", encoding="utf-8") as f:
            for b in json.load(f):
                yield b


def bar(done, total, width=30):
    f = 1.0 if total <= 0 else min(1.0, done / total)
    n = int(round(f * width))
    return "[" + "#" * n + "-" * (width - n) + f"] {100 * f:5.1f}%"


def main():
    global RATIO
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ratio", type=float, default=RATIO)
    ap.add_argument("--countries", nargs="+", default=COUNTRIES)
    a = ap.parse_args()
    countries = [c.upper() for c in a.countries]
    RATIO = a.ratio

    spec = importlib.util.spec_from_file_location("extract07", EXTRACT_SCRIPT)
    ex = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ex)
    med = set(ex.SKILL_URIS)
    print(f"{len(med)} medical skills (from {EXTRACT_SCRIPT.name})")

    # postings per country
    seen, hashes, postings = set(), Counter(), Counter()
    for b in blocks(JOBS_FILE):
        for r in b.get("records") or []:
            if missing(r.get("source_id")):
                continue
            k = key(r)
            if k in seen:
                continue
            seen.add(k)
            c = iso2(r.get("location_code"))
            if c not in countries:
                continue
            d = r.get("description")
            if not missing(d):
                h = hashlib.md5(re.sub(r"\s+", " ", d.strip().lower()).encode()).hexdigest()
                hashes[h] += 1
                if hashes[h] > TEXT_CAP:
                    continue
            postings[c] += 1

    # profiles you already have
    owned, own = set(), Counter()
    for fp in EXISTING_PROFILES:
        for b in blocks(fp):
            for r in b.get("records") or []:
                k = key(r)
                if k in owned:
                    continue
                owned.add(k)
                if classify(r, med) == "usable":
                    own[iso2(r.get("country") if not missing(r.get("country")) else r.get("user_country"))] += 1

    target = {c: max(0, math.ceil(RATIO * postings[c]) - own[c]) for c in countries if postings[c] >= MIN_POSTINGS}

    # candidates from the raw download
    rng = random.Random(SEED)
    pool = {c: [] for c in target}
    seen = set()
    n_raw = 0
    why = Counter()
    other_countries = Counter()
    owned_by_occ = Counter()
    for e in blocks(RAW_DOWNLOAD):
        for r in e.get("records") or []:
            n_raw += 1
            k = key(r)
            c = iso2(r.get("country") if not missing(r.get("country")) else r.get("user_country"))
            cl = classify(r, med)
            if k in seen:
                why["1 duplicate inside the download"] += 1
            elif k in owned:
                why["2 you already own it"] += 1
                owned_by_occ[e.get("occupation_label")] += 1
            elif c not in pool:
                why["3 country not in your list"] += 1
                other_countries[c if c not in ("MISSING", "OTHER") else str(r.get("country") or r.get("user_country"))] += 1
            elif cl == "no_text_or_skill":
                why["4 target country, but no ESCO skill AND no bio"] += 1
            elif cl == "not_healthcare":
                why["5 target country, has text/skill, but not healthcare"] += 1
            else:
                why["6 USABLE (new, target country, skill-or-bio, healthcare)"] += 1
                why["   of which with ESCO skill / bio only"] += 0
                why["   - has ESCO skill"] += 1 if r.get("skills") else 0
                why["   - bio only (skills must be extracted from text)"] += 0 if r.get("skills") else 1
            if k in seen or k in owned:
                continue
            seen.add(k)
            if c in pool and cl == "usable":
                pool[c].append((e["occupation_id"], e["occupation_label"], r))
    print(f"{n_raw:,} downloaded profiles read. WHY they were (not) kept:")
    for k_, v_ in sorted(why.items()):
        if k_.startswith('   of which'):
            continue
        print(f"   {k_:<55}{v_:>8,}  ({100 * v_ / max(1, n_raw):4.1f}%)")
    print("   most frequent other countries:", other_countries.most_common(8))
    print("   occupations with most already-owned profiles:", owned_by_occ.most_common(4))

    out, taken = {}, Counter()
    for c, items in pool.items():
        rng.shuffle(items)
        for oid, lab, r in items[:target[c]]:
            for f in DROP_FIELDS:
                r.pop(f, None)
            r["_country_iso2"] = c
            r["_n_med_skills"] = len(set(r.get("skills") or []) & med)
            r["_has_esco_skill"] = bool(r.get("skills"))
            r["_has_bio"] = has_bio(r)
            out.setdefault(oid, {"occupation_id": oid, "occupation_label": lab, "total_profiles": 0,
                                 "records_fetched": 0, "records": []})["records"].append(r)
            taken[c] += 1
    out_blocks = list(out.values())
    for b in out_blocks:
        b["total_profiles"] = b["records_fetched"] = len(b["records"])
    SELECTED_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SELECTED_FILE, "w", encoding="utf-8") as f:
        json.dump(out_blocks, f, ensure_ascii=False, indent=1)

    rep = SELECTED_FILE.with_name(SELECTED_FILE.stem + "_postings_vs_profiles.csv")
    with open(rep, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["country", "postings", "profiles_already_owned", "profiles_new_selected", "profiles_total", "ratio"])
        for c in countries:
            tot = own[c] + taken[c]
            w.writerow([c, postings[c], own[c], taken[c], tot, round(tot / postings[c], 2) if postings[c] else ""])

    print(f"\n{'country':8}{'postings':>10}{'owned':>8}{'new':>8}{'available':>11}   progress to target")
    for c in countries:
        if c in target:
            print(f"{c:8}{postings[c]:>10}{own[c]:>8}{taken[c]:>8}{len(pool[c]):>11}   {bar(taken[c], target[c])} {taken[c]}/{target[c]}")
        else:
            print(f"{c:8}{postings[c]:>10}  (fewer than {MIN_POSTINGS} postings: ignored)")
    print(f"\nSelected {sum(taken.values()):,} new profiles -> {SELECTED_FILE}\nTable: {rep}")


if __name__ == "__main__":
    main()