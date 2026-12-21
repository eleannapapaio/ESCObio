#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ESCOBio -- freeze the analysis set: deduplicate ads, clean profiles.
# Paper section: 3.1.  Part of step 1 of the pipeline (see README.md).
"""
build_analysis_set.py -- freeze ONE analysis set.

Reads the final demand file (OJAs with ESCOX skills) and the final supply files (profiles with ESCOX skills) and
applies every cleaning rule once. All later steps read only the files written here, so every number in the paper
traces back to this script and its manifest.

DEMAND  (ads)
  1. identify an ad by (normalised source, source_id); the same ad often sits in several occupation blocks, we
     keep ONE record and remember all its blocks (occupation_blocks)
  2. text de-duplication: of identical description texts inside one country we keep the first TEXT_CAP copies
     (default 1 = first copy; earliest date wins, ties by key). Use --text-cap 5 for the robustness check.
  3. keep the study countries
  4. time: keep ads dated inside [START, END]; ads with no date are KEPT (flag dated=false, used in static analyses
     only); ads dated outside the window are dropped
  5. batch days: a (source, day) with >= BATCH_MIN ads and >= BATCH_SHARE of that source's dated ads is flagged
     batch_day=true. temporal_ok = dated AND in window AND NOT batch_day  (drift analyses use only temporal_ok ads)
SUPPLY  (profiles, from the files in PROFILE_FILES, first sighting of a key wins)
  keep: study country AND >= 1 ESCO skill AND healthcare (medical skill OR healthcare term in title/bio/employer).
  (--allow-bio-only also keeps profiles with only a bio >= 100 chars; they carry no skill information.)
  full_name, url, sex_predicted and ethnicity_predicted are NOT written (data minimisation).

Outputs (OUT_DIR): demand_analysis.jsonl, profiles_analysis.jsonl, table1_counts.csv, demand_funnel.csv,
  profiles_funnel.csv, demand_by_country_source.csv, demand_by_month_source.csv, analysis_set_report.md, manifest.json

Run:  python scripts/1_data/build_analysis_set.py            (needs: pip install ijson)
      python scripts/1_data/build_analysis_set.py --text-cap 5 --out-dir data/work/analysis_set_cap5     (robustness version)
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from escobio.paths import RAW, ESCO
from escobio import healthcare_vocabulary

# ============================================================================ CONFIG
DATA_DIR = RAW
JOBS_FILE = DATA_DIR / "raw" / "healthcare_occupations_jobs_full.json"
PROFILE_FILES = [
    DATA_DIR / "processed" / "healthcare_occupations_profiles_with_labels.json",   # what you already had
    DATA_DIR / "processed" / "healthcare_profiles_matched_to_demand.json",         # the 1,046 added by 08 (optional)
]
OUT_DIR = DATA_DIR / "processed" / "analysis_set"
EXTRACT_SCRIPT = Path(healthcare_vocabulary.__file__)       # source of the medical skill list

COUNTRIES = ["DE", "FR", "SE", "NL", "ES", "GR"]
START = date(2024, 8, 1)
END = date(2026, 4, 30)
TEXT_CAP = 1
BATCH_MIN = 1000
BATCH_SHARE = 0.05
BIO_MIN_CHARS = 100
REQUIRE_SKILL = True      # a profile must carry >= 1 ESCO skill (bio-only profiles have no skill information)
SOURCE_ALIAS = {"jobbland.se": "jobbland", "jobbguru.se": "jobbguru", "lesjeudis.com": "lesjeudis", "jobmedic.co.uk": "jobmedic"}
# ============================================================================

NAMES = {"AT": "Austria", "BE": "Belgium", "BG": "Bulgaria", "HR": "Croatia", "CY": "Cyprus", "CZ": "Czechia",
         "DK": "Denmark", "EE": "Estonia", "FI": "Finland", "FR": "France", "DE": "Germany", "GR": "Greece",
         "HU": "Hungary", "IE": "Ireland", "IT": "Italy", "LV": "Latvia", "LT": "Lithuania", "LU": "Luxembourg",
         "MT": "Malta", "NL": "Netherlands", "PL": "Poland", "PT": "Portugal", "RO": "Romania", "SK": "Slovakia",
         "SI": "Slovenia", "ES": "Spain", "SE": "Sweden", "GB": "United Kingdom", "NO": "Norway", "CH": "Switzerland"}
BY_NAME = {v.casefold(): k for k, v in NAMES.items()}
BY_NAME.update({"czech republic": "CZ", "the netherlands": "NL", "uk": "GB", "great britain": "GB"})
SENT = {"", "empty", "--", "null", "none", "nan", "n/a", "na", "unknown"}

_HC = ["nurs", "physician", "doctor", "medic", "pharmac", "physio", "therap", "clinic", "hospital", "patient",
       "health", "caregiver", "midwi", "surgeon", "dental", "dentist", "radiolog", "paramedic", "ambulance",
       "infirm", "medecin", "kinesi", "soignant", "hopital", "sante", "pflege", "kranken", "arzt", "aerzt",
       "klinik", "apothek", "gesundheit", "hebamme", "verpleeg", "zorg", "ziekenhuis", "huisarts",
       "sjukskoters", "sjukhus", "lakare", "omsorg", "vard", "enferm", "farmac", "fisioter",
       "νοσηλ", "ιατρ", "φαρμακ", "φυσικοθεραπ", "νοσοκομ", "οδοντ", "μαια", "ακτινολ", "διατροφ", "υγεια", "υγειον"]


def missing(v):
    return v is None or (isinstance(v, str) and v.strip().lower() in SENT)


def fold(t):
    t = unicodedata.normalize("NFKD", str(t).casefold())
    return "".join(ch for ch in t if not unicodedata.combining(ch))


HC_STEMS = sorted({fold(x) for x in _HC})


def iso2(v):
    if missing(v):
        return "MISSING"
    s = str(v).strip()
    u = {"EL": "GR", "UK": "GB"}.get(s.upper(), s.upper())
    return u if len(u) == 2 and u in NAMES else BY_NAME.get(s.casefold(), "OTHER")


def canon_source(s):
    s = str(s).strip().lower() if s is not None else "none"
    return SOURCE_ALIAS.get(s, s)


def parse_date(v):
    if missing(v):
        return None
    try:
        return date.fromisoformat(str(v).strip()[:10])
    except ValueError:
        return None


def text_hash(s):
    return hashlib.md5(re.sub(r"\s+", " ", str(s).strip().lower()).encode("utf-8")).hexdigest()


def iter_blocks(path):
    try:
        import ijson
    except ImportError:
        sys.exit("pip install ijson   (needed to stream the large JSON files)")
    with open(path, "rb") as f:
        for b in ijson.items(f, "item"):
            yield b


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def num(x):
    """ijson returns Decimal for numbers: make json-safe."""
    from decimal import Decimal
    if isinstance(x, Decimal):
        return int(x) if x == x.to_integral_value() else float(x)
    if isinstance(x, dict):
        return {k: num(v) for k, v in x.items()}
    if isinstance(x, list):
        return [num(v) for v in x]
    return x


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


# ============================================================================ demand
def build_demand(out_dir, with_text):
    info = {}                       # key -> dict(source, source_id, country, date, hash, blocks)
    funnel = Counter()
    for bi, block in enumerate(iter_blocks(JOBS_FILE), 1):
        oid = block.get("occupation_id")
        for i, r in enumerate(block.get("records") or []):
            funnel["A raw records"] += 1
            sid = r.get("source_id")
            if missing(sid):
                funnel["x records without source_id (dropped)"] += 1
                continue
            key = f"{canon_source(r.get('source'))}|{sid}"
            e = info.get(key)
            if e is None:
                d = r.get("description")
                info[key] = e = {"source": canon_source(r.get("source")), "source_id": str(sid),
                                 "country": iso2(r.get("location_code")), "date": parse_date(r.get("upload_date")),
                                 "hash": text_hash(d) if not missing(d) else None, "blocks": [oid]}
            elif oid not in e["blocks"]:
                e["blocks"].append(oid)
        if bi % 10 == 0:
            print(f"[demand pass 1] block {bi}, {len(info):,} unique ads")
    funnel["B unique ads (normalised source, source_id)"] = len(info)

    # text de-duplication inside (hash, country): keep first TEXT_CAP by (date, key); undated last
    groups = defaultdict(list)
    for k, e in info.items():
        if e["hash"] is not None:
            groups[(e["hash"], e["country"])].append(k)
    drop_text = set()
    for ks in groups.values():
        if len(ks) > TEXT_CAP:
            ks.sort(key=lambda k: (info[k]["date"] or date(9999, 12, 31), k))
            drop_text.update(ks[TEXT_CAP:])
    kept = {k for k in info if k not in drop_text}
    funnel[f"C after text de-dup (cap {TEXT_CAP} per country)"] = len(kept)
    kept = {k for k in kept if info[k]["country"] in COUNTRIES}
    funnel[f"D in the study countries {COUNTRIES}"] = len(kept)

    cls = {}
    for k in kept:
        d = info[k]["date"]
        cls[k] = "undated" if d is None else "before" if d < START else "after" if d > END else "in_window"
    c = Counter(cls.values())
    funnel[f"   of which dated before {START}"] = c["before"]
    funnel[f"   of which dated after {END}"] = c["after"]
    funnel["   of which undated (kept)"] = c["undated"]
    funnel[f"   of which dated inside the window"] = c["in_window"]
    kept = {k for k in kept if cls[k] in ("in_window", "undated")}
    funnel["E ANALYSIS SET (in window + undated)"] = len(kept)

    # batch days (on the analysis set)
    per_src_dated, per_day = Counter(), Counter()
    for k in kept:
        d = info[k]["date"]
        if d is not None:
            per_src_dated[info[k]["source"]] += 1
            per_day[(info[k]["source"], d)] += 1
    batch = {(s, d) for (s, d), n in per_day.items() if n >= BATCH_MIN and n / per_src_dated[s] >= BATCH_SHARE}
    batch_rows = [{"source": s, "day": d.isoformat(), "n": per_day[(s, d)],
                   "share_of_source_dated_pct": round(100 * per_day[(s, d)] / per_src_dated[s], 2)} for s, d in sorted(batch)]
    write_csv(out_dir / "demand_batch_days.csv", batch_rows, ["source", "day", "n", "share_of_source_dated_pct"])
    n_temporal = sum(1 for k in kept if info[k]["date"] is not None and (info[k]["source"], info[k]["date"]) not in batch)
    funnel["F temporal_ok (dated, in window, not a batch day)"] = n_temporal

    # pass 2: write records
    out_path = out_dir / "demand_analysis.jsonl"
    written = set()
    stats = Counter()
    by_cs = defaultdict(lambda: Counter())
    by_ms = defaultdict(lambda: Counter())
    with open(out_path, "w", encoding="utf-8") as fo:
        for bi, block in enumerate(iter_blocks(JOBS_FILE), 1):
            for r in block.get("records") or []:
                sid = r.get("source_id")
                if missing(sid):
                    continue
                key = f"{canon_source(r.get('source'))}|{sid}"
                if key not in kept or key in written:
                    continue
                written.add(key)
                e = info[key]
                skills = list(r.get("skills") or [])
                d = e["date"]
                temporal = d is not None and (e["source"], d) not in batch
                rec = {"key": key, "source": e["source"], "source_id": e["source_id"], "country": e["country"],
                       "date": d.isoformat() if d else None, "month": d.strftime("%Y-%m") if d else None,
                       "dated": d is not None, "batch_day": d is not None and (e["source"], d) in batch,
                       "temporal_ok": temporal, "title": r.get("title"), "organization": r.get("organization"),
                       "occupations": num(list(r.get("occupations") or [])), "occupation_blocks": e["blocks"],
                       "skills": skills, "n_skills": len(skills)}
                if with_text:
                    rec["description"] = r.get("description")
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
                cs = by_cs[(e["country"], e["source"])]
                cs["ads"] += 1
                cs["dated"] += d is not None
                cs["temporal_ok"] += temporal
                cs["with_skill"] += len(skills) > 0
                cs["skills_total"] += len(skills)
                if temporal:
                    by_ms[(rec["month"], e["source"])]["n"] += 1
                stats["written"] += 1
            if bi % 10 == 0:
                print(f"[demand pass 2] block {bi}, written {stats['written']:,}")
    rows = [{"country": c, "source": s, "ads": v["ads"], "dated": v["dated"], "temporal_ok": v["temporal_ok"],
             "ads_with_skill": v["with_skill"], "mean_skills": round(v["skills_total"] / v["ads"], 2)}
            for (c, s), v in sorted(by_cs.items())]
    write_csv(out_dir / "demand_by_country_source.csv", rows,
              ["country", "source", "ads", "dated", "temporal_ok", "ads_with_skill", "mean_skills"])
    write_csv(out_dir / "demand_by_month_source.csv",
              [{"month": m, "source": s, "n": v["n"]} for (m, s), v in sorted(by_ms.items())], ["month", "source", "n"])
    write_csv(out_dir / "demand_funnel.csv", [{"step": k, "n": v} for k, v in funnel.items()], ["step", "n"])
    return funnel, rows, out_path, {k: info[k] for k in kept}


# ============================================================================ supply
def build_supply(out_dir, med):
    funnel = Counter()
    seen = set()
    keep = {}                                  # key -> record
    by_country = Counter()

    def has_bio(r):
        c = r.get("content")
        return (not missing(c)) and len(str(c).strip()) >= BIO_MIN_CHARS

    def hc_hit(r):
        t = fold(f"{r.get('occupation') or ''} {r.get('content') or ''} {r.get('company') or ''}")
        return any(x in t for x in HC_STEMS)

    for fp in PROFILE_FILES:
        if not Path(fp).exists():
            print(f"[warn] profile file not found: {fp}")
            continue
        print(f"[supply] reading {fp}")
        for block in iter_blocks(fp):
            oid = block.get("occupation_id")
            for r in block.get("records") or []:
                key = f"{canon_source(r.get('source'))}|{r.get('source_id')}"
                if key in seen:
                    if key in keep and oid not in keep[key]["occupation_blocks"]:
                        keep[key]["occupation_blocks"].append(oid)
                    continue
                seen.add(key)
                funnel["A unique profiles"] += 1
                c = iso2(r.get("country") if not missing(r.get("country")) else r.get("user_country"))
                if c not in COUNTRIES:
                    funnel["x not in the study countries"] += 1
                    continue
                funnel["B in the study countries"] += 1
                sk = list(r.get("skills") or [])
                bio = has_bio(r)
                if not sk and not bio:
                    funnel["y neither ESCO skill nor bio"] += 1
                    continue
                if REQUIRE_SKILL and not sk:
                    funnel["y2 has a bio but NO ESCO skill (excluded: no skill information)"] += 1
                    continue
                funnel["C usable (>= 1 ESCO skill)" if REQUIRE_SKILL else "C usable (ESCO skill or bio)"] += 1
                if not ((set(sk) & med) or hc_hit(r)):
                    funnel["z usable but not healthcare"] += 1
                    continue
                funnel["D ANALYSIS SET (usable and healthcare)"] += 1
                funnel["   with ESCO skill"] += 1 if sk else 0
                funnel["   bio only (skills must come from text)"] += 0 if sk else 1
                keep[key] = {"key": key, "source": canon_source(r.get("source")), "source_id": str(r.get("source_id")),
                             "country": c, "occupation_blocks": [oid], "occupation_uris": num(list(r.get("occupation_uris") or [])),
                             "occupation": r.get("occupation"), "company": r.get("company"), "skills": sk,
                             "n_skills": len(sk), "has_esco_skill": bool(sk), "has_bio": bio,
                             "content": r.get("content") if not missing(r.get("content")) else None}
    out_path = out_dir / "profiles_analysis.jsonl"
    with open(out_path, "w", encoding="utf-8") as fo:
        for rec in keep.values():
            fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
            by_country[rec["country"]] += 1
    write_csv(out_dir / "profiles_funnel.csv", [{"step": k, "n": v} for k, v in funnel.items()], ["step", "n"])
    return funnel, by_country, out_path, keep


# ============================================================================ main
def main():
    global START, END, TEXT_CAP, COUNTRIES, OUT_DIR, JOBS_FILE, PROFILE_FILES, REQUIRE_SKILL, BIO_MIN_CHARS, EXTRACT_SCRIPT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", type=Path, default=JOBS_FILE)
    ap.add_argument("--profiles", type=Path, nargs="+", default=PROFILE_FILES)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--countries", nargs="+", default=COUNTRIES)
    ap.add_argument("--start", type=date.fromisoformat, default=START)
    ap.add_argument("--end", type=date.fromisoformat, default=END)
    ap.add_argument("--text-cap", type=int, default=TEXT_CAP)
    ap.add_argument("--allow-bio-only", action="store_true", help="also keep profiles that only have a bio (no ESCO skill)")
    ap.add_argument("--bio-min-chars", type=int, default=BIO_MIN_CHARS, help="minimum profile text length; 1 = any non-empty text")
    ap.add_argument("--extract-script", type=Path, default=EXTRACT_SCRIPT, help="the script that holds SKILL_URIS (medical skill list)")
    ap.add_argument("--no-text", action="store_true", help="do not write the ad descriptions (smaller file)")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    REQUIRE_SKILL = not a.allow_bio_only
    BIO_MIN_CHARS = a.bio_min_chars
    EXTRACT_SCRIPT = a.extract_script
    JOBS_FILE, PROFILE_FILES, OUT_DIR = a.jobs, a.profiles, a.out_dir
    COUNTRIES, START, END, TEXT_CAP = [c.upper() for c in a.countries], a.start, a.end, a.text_cap
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    med = set()
    if EXTRACT_SCRIPT.exists():
        spec = importlib.util.spec_from_file_location("extract07", EXTRACT_SCRIPT)
        ex = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ex)
        med = set(ex.SKILL_URIS)
        print(f"{len(med)} medical skills loaded from {EXTRACT_SCRIPT.name}")
    else:
        print(f"[warn] {EXTRACT_SCRIPT.name} not found: healthcare = keyword rule only")

    d_funnel, d_rows, d_path, d_kept = build_demand(OUT_DIR, with_text=not a.no_text)
    p_funnel, p_country, p_path, p_keep = build_supply(OUT_DIR, med)

    # Table 1 counts
    t1 = []
    for c in COUNTRIES:
        ads = sum(r["ads"] for r in d_rows if r["country"] == c)
        dated = sum(r["dated"] for r in d_rows if r["country"] == c)
        temp = sum(r["temporal_ok"] for r in d_rows if r["country"] == c)
        pr = [v for v in p_keep.values() if v["country"] == c]
        t1.append({"country": c, "ads": ads, "ads_dated": dated, "ads_temporal_ok": temp, "profiles": len(pr),
                   "profiles_with_esco_skill": sum(1 for v in pr if v["has_esco_skill"]),
                   "profiles_bio_only": sum(1 for v in pr if not v["has_esco_skill"]),
                   "profiles_per_100_ads": round(100 * len(pr) / ads, 1) if ads else ""})
    t1.append({"country": "TOTAL", **{k: sum(r[k] for r in t1) for k in
              ["ads", "ads_dated", "ads_temporal_ok", "profiles", "profiles_with_esco_skill", "profiles_bio_only"]},
               "profiles_per_100_ads": ""})
    write_csv(OUT_DIR / "table1_counts.csv", t1, list(t1[0].keys()))

    manifest = {"created": datetime.now().isoformat(timespec="seconds"),
                "params": {"countries": COUNTRIES, "start": START.isoformat(), "end": END.isoformat(), "text_cap": TEXT_CAP,
                           "batch_min": BATCH_MIN, "batch_share": BATCH_SHARE, "bio_min_chars": BIO_MIN_CHARS,
                           "source_alias": SOURCE_ALIAS, "profile_files": [str(p) for p in PROFILE_FILES]},
                "demand_funnel": dict(d_funnel), "profiles_funnel": dict(p_funnel), "table1": t1,
                "outputs": {p.name: {"sha256": sha256(p), "bytes": p.stat().st_size} for p in [d_path, p_path]}}
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    md = ["# Analysis set (step 1)\n", f"_Window {START} .. {END}; text cap {TEXT_CAP}; countries {COUNTRIES}_\n",
          "## Demand funnel\n", "| step | n |\n|---|---|"]
    md += [f"| {k} | {v:,} |" for k, v in d_funnel.items()]
    md += ["\n## Supply funnel\n", "| step | n |\n|---|---|"]
    md += [f"| {k} | {v:,} |" for k, v in p_funnel.items()]
    md += ["\n## Table 1 counts\n", "| " + " | ".join(t1[0].keys()) + " |", "|" + "---|" * len(t1[0])]
    md += ["| " + " | ".join(str(v) for v in r.values()) + " |" for r in t1]
    (OUT_DIR / "analysis_set_report.md").write_text("\n".join(md), encoding="utf-8")

    print("\n" + "\n".join(md))
    print(f"\nWritten to {OUT_DIR}")


if __name__ == "__main__":
    main()