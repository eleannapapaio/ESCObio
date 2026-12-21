#!/usr/bin/env python3
# ESCOBio -- collect healthcare professional profiles from the SKILLAB tracker.
# Paper section: 3.1.  Part of step 1 of the pipeline (see README.md).
"""
Downloads the profiles of the 106 healthcare occupations (src/escobio/healthcare_vocabulary.py) from the SKILLAB
tracker API, with a request budget per run and a checkpoint, so it can be stopped and resumed.

Access to the tracker is restricted. The address and the credentials are read from environment variables and
are never stored in the code:
    SKILLAB_API_URL, SKILLAB_USERNAME, SKILLAB_PASSWORD   (and SKILLAB_VERIFY_TLS=0 to skip TLS verification)

Run:  python scripts/1_data/collect_profiles.py
"""
import json
import os
from time import sleep, time

import requests
import urllib3

from escobio.healthcare_vocabulary import MEDICAL_OCCUPATION_IDS, SKILL_URIS
from escobio.paths import RAW


# ============================================================================
#  CONFIG -- everything that controls how much you load the tracker
#  (same as the ICT script; only the URI lists below are medical)
# ============================================================================
API_BASE_URL = os.environ.get("SKILLAB_API_URL", "")
USERNAME = os.environ.get("SKILLAB_USERNAME", "")
PASSWORD = os.environ.get("SKILLAB_PASSWORD", "")

VERIFY_TLS = os.environ.get("SKILLAB_VERIFY_TLS", "1") != "0"
if not VERIFY_TLS:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

TIMEOUT = 120
MAX_RETRIES = 3
SLEEP = 0.2          # pause between requests (pages / combos)
PAGE_SIZE = 100
MAX_PAGES = 1000     # safety valve per query, not a real limit

# --- the two main switches ---
MAX_PROFILES_TOTAL = 20_000     # stops once this many profiles were collected (all runs together, with overlaps)
MAX_REQUESTS_PER_RUN = 300      # HTTP requests allowed in THIS run

# --- how deep we search ---
FETCH_SKILL_BREAKDOWN = False   # True = for every occupation also fetch per skill (occupations x skills requests!)

# --- the only addition: do not download again an occupation you already hold COMPLETELY ---
SKIP_ALREADY_FETCHED = True
ALREADY_FETCHED_FILES = [
    str(RAW / "processed" / "healthcare_occupations_profiles_with_labels.json"),
]

CHECKPOINT_FILE = str(RAW / "processed" / "medical_profiles_checkpoint.json")
OUTFILE = str(RAW / "processed" / "medical_occupations_profiles_records.json")



# ============================================================================
#  Run state (global counters/budgets)
# ============================================================================
class Budget:
    def __init__(self):
        self.requests_made = 0
        self.profiles_collected = 0

    def requests_left(self):
        return MAX_REQUESTS_PER_RUN - self.requests_made

    def profiles_left(self):
        return MAX_PROFILES_TOTAL - self.profiles_collected

    def exhausted(self):
        return self.requests_left() <= 0 or self.profiles_left() <= 0


budget = Budget()


class StopRun(Exception):
    """Raised when the requests/profiles budget of this run is used up."""
    pass


def bar(done, total, width=30):
    f = 1.0 if total <= 0 else min(1.0, done / total)
    n = int(round(f * width))
    return "[" + "#" * n + "-" * (width - n) + f"] {100 * f:5.1f}%"


def print_status(occ_done, occ_total):
    print(f"\n  STATUS  occupations {bar(occ_done, occ_total)} {occ_done}/{occ_total}")
    print(f"          profiles    {bar(budget.profiles_collected, MAX_PROFILES_TOTAL)} "
          f"{budget.profiles_collected}/{MAX_PROFILES_TOTAL}")
    print(f"          requests    {bar(budget.requests_made, MAX_REQUESTS_PER_RUN)} "
          f"{budget.requests_made}/{MAX_REQUESTS_PER_RUN}\n")


# ============================================================================
#  Checkpoint helpers
# ============================================================================
def load_checkpoint():
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "done_totals": [],          # occupation_ids whose "total profiles" were fetched
        "done_skill_combos": [],    # "occ_id|skill_uri" already completed
        "profiles_collected": 0,
    }


def save_checkpoint(cp):
    os.makedirs(os.path.dirname(CHECKPOINT_FILE) or ".", exist_ok=True)
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as f:
        json.dump(cp, f, indent=2, ensure_ascii=False)


def load_results():
    if os.path.exists(OUTFILE):
        with open(OUTFILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_results(results):
    os.makedirs(os.path.dirname(OUTFILE) or ".", exist_ok=True)
    with open(OUTFILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)


def find_or_create_occ_entry(results, occ_id, occ_label):
    for r in results:
        if r["occupation_id"] == occ_id:
            return r
    entry = {
        "occupation_id": occ_id,
        "occupation_label": occ_label,
        "total_profiles": 0,
        "records": [],
        "skill_records": {},
    }
    results.append(entry)
    return entry


def occupations_already_complete():
    """occupation ids that a previous download already holds completely (records >= total_profiles)."""
    done = set()
    for fp in ALREADY_FETCHED_FILES:
        if not os.path.exists(fp):
            print(f"  [warn] not found: {fp}")
            continue
        try:
            import ijson
            with open(fp, "rb") as f:
                for block in ijson.items(f, "item"):
                    tot = block.get("total_profiles")
                    n = len(block.get("records") or [])
                    if tot is not None and n >= tot:
                        done.add(block.get("occupation_id"))
        except ImportError:
            with open(fp, "r", encoding="utf-8") as f:
                for block in json.load(f):
                    tot = block.get("total_profiles")
                    if tot is not None and len(block.get("records") or []) >= tot:
                        done.add(block.get("occupation_id"))
    return done


# ============================================================================
#  Auth
# ============================================================================
def get_token():
    print("\n" + "=" * 70)
    print("STEP 1 - Authentication")
    print("=" * 70)
    t0 = time()
    r = requests.post(
        f"{API_BASE_URL}/login",
        json={"username": USERNAME, "password": PASSWORD},
        headers={"accept": "application/json", "Content-Type": "application/json"},
        verify=VERIFY_TLS
    )
    print(f"  Status: {r.status_code} in {round(time() - t0, 2)}s")
    if r.status_code != 200:
        print("  Authentication failed.")
        raise SystemExit
    print("  Token acquired.")
    return r.text.replace('"', "")


# ============================================================================
#  Fetch respecting the requests + profiles budget
# ============================================================================
def fetch_records_budgeted(endpoint, data, headers, page_size=PAGE_SIZE,
                           max_pages=MAX_PAGES, label=""):
    """
      - stops if the requests budget of the run is used up
      - stops if MAX_PROFILES_TOTAL is reached (cuts the page so it is not exceeded)
    Raises StopRun when the WHOLE run has to stop (not only this query).
    """
    all_items = []
    total_count = None
    page = 1

    while page <= max_pages:
        if budget.requests_left() <= 0:
            raise StopRun("MAX_REQUESTS_PER_RUN reached")
        if budget.profiles_left() <= 0:
            raise StopRun("MAX_PROFILES_TOTAL reached")

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                t0 = time()
                r = requests.post(
                    f"{API_BASE_URL}/{endpoint}?page={page}&page_size={page_size}",
                    headers=headers,
                    data=data,
                    verify=VERIFY_TLS,
                    timeout=TIMEOUT
                )
                budget.requests_made += 1
                if r.status_code == 200:
                    payload = r.json()
                    items = payload.get("items", [])
                    if total_count is None:
                        total_count = payload.get("count", len(items))

                    # do not exceed the global profiles budget
                    room = budget.profiles_left()
                    if len(items) > room:
                        items = items[:room]

                    all_items.extend(items)
                    budget.profiles_collected += len(items)

                    elapsed = round(time() - t0, 2)
                    print(f"         page {page:>4} | got {len(items):>3} items | "
                          f"run total {budget.profiles_collected:>6}/{MAX_PROFILES_TOTAL} | "
                          f"reqs {budget.requests_made}/{MAX_REQUESTS_PER_RUN} | "
                          f"{elapsed}s {('| ' + label) if label else ''}")
                    break
                else:
                    print(f"         page {page:>4} | HTTP {r.status_code} - retry {attempt}")
                    sleep(2 ** attempt)
            except requests.exceptions.ReadTimeout:
                print(f"         page {page:>4} | timeout - retry {attempt}")
                sleep(2 ** attempt)
            except Exception as e:
                print(f"         page {page:>4} | error: {e} - retry {attempt}")
                sleep(2 ** attempt)
        else:
            print(f"         page {page:>4} | FAILED after {MAX_RETRIES} attempts - the query stops")
            break

        if not items or len(all_items) >= (total_count or 0) or budget.profiles_left() <= 0:
            break

        page += 1
        sleep(SLEEP)

    return total_count or len(all_items), all_items


# ============================================================================
#  MAIN
# ============================================================================
def main():
    if not (API_BASE_URL and USERNAME and PASSWORD):
        raise SystemExit("Set SKILLAB_API_URL, SKILLAB_USERNAME and SKILLAB_PASSWORD first "
                         "(access to the SKILLAB tracker is restricted).")
    token = get_token()
    headers = {
        "accept": "application/json",
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Bearer {token}"
    }

    cp = load_checkpoint()
    budget.profiles_collected = cp["profiles_collected"]
    results = load_results()

    skip = occupations_already_complete() if SKIP_ALREADY_FETCHED else set()
    todo_ids = [o for o in MEDICAL_OCCUPATION_IDS if o not in skip]
    print(f"\nCheckpoint: {len(cp['done_totals'])} occupations done (totals), "
          f"{len(cp['done_skill_combos'])} skill-combos done, "
          f"{budget.profiles_collected} profiles collected so far.")
    print(f"{len(MEDICAL_OCCUPATION_IDS)} medical occupations in the list, {len(skip & set(MEDICAL_OCCUPATION_IDS))} "
          f"already held completely (skipped), {len(todo_ids)} to fetch.\n")

    # STEP 2 - resolve occupation labels (light; counts as requests, not as profiles)
    print("=" * 70)
    print("STEP 2 - Resolving medical occupation labels")
    print("=" * 70)
    occ_info = {}
    try:
        for idx, occ_id in enumerate(todo_ids, 1):
            if budget.requests_left() <= 0:
                raise StopRun("requests budget used up while resolving occupation labels")
            short = occ_id.split("/")[-1]
            try:
                r = requests.post(f"{API_BASE_URL}/occupations", headers=headers,
                                  data={"ids": occ_id}, verify=VERIFY_TLS, timeout=15)
                items = r.json().get("items", [])
            except Exception:
                items = []
            budget.requests_made += 1
            occ_info[occ_id] = (items[0].get("label") if items else None) or short
            print(f"  [{idx:02d}/{len(todo_ids)}] {occ_info[occ_id]}")
            sleep(0.1)

        # STEP 3 - resolve skill labels (only if needed)
        skill_info = {}
        if FETCH_SKILL_BREAKDOWN:
            print("\n" + "=" * 70)
            print("STEP 3 - Resolving skill labels")
            print("=" * 70)
            for idx, uri in enumerate(SKILL_URIS, 1):
                if budget.requests_left() <= 0:
                    raise StopRun("requests budget used up while resolving skill labels")
                r = requests.post(f"{API_BASE_URL}/skills", headers=headers,
                                  data={"ids": uri}, verify=VERIFY_TLS, timeout=30)
                budget.requests_made += 1
                items = r.json().get("items", [])
                label = items[0]["label"] if items else uri.split("/")[-1]
                skill_info[uri] = label
                print(f"  [{idx:02d}/{len(SKILL_URIS)}] {label}")
                sleep(0.1)

        # STEP 4 - profiles per occupation (+ optional per-skill)
        print("\n" + "=" * 70)
        print("STEP 4 - Fetching PROFILE RECORDS (budgeted)")
        print("=" * 70)

        for o_idx, occ_id in enumerate(todo_ids, 1):
            occ_label = occ_info[occ_id]
            entry = find_or_create_occ_entry(results, occ_id, occ_label)

            if occ_id not in cp["done_totals"]:
                print(f"\n  [{o_idx:02d}/{len(todo_ids)}] {occ_label} - totals")
                cnt, records = fetch_records_budgeted(
                    "profiles",
                    {"occupation_uris": occ_id, "occupation_uris_logic": "or"},
                    headers,
                    label=f"profiles | {occ_label} | TOTAL"
                )
                entry["total_profiles"] = cnt
                entry["records"] = records
                cp["done_totals"].append(occ_id)
                cp["profiles_collected"] = budget.profiles_collected
                save_checkpoint(cp)
                save_results(results)
                print(f"     saved ({len(records)} records)")
                print_status(o_idx, len(todo_ids))
            else:
                print(f"\n  [{o_idx:02d}/{len(todo_ids)}] {occ_label} - already done, skipped")

            if FETCH_SKILL_BREAKDOWN:
                for s_idx, (uri, label) in enumerate(skill_info.items(), 1):
                    combo_key = f"{occ_id}|{uri}"
                    if combo_key in cp["done_skill_combos"]:
                        continue
                    cnt, records = fetch_records_budgeted(
                        "profiles",
                        {"occupation_uris": occ_id, "occupation_uris_logic": "or",
                         "skill_ids": uri, "skill_ids_logic": "or"},
                        headers,
                        label=f"profiles | {occ_label} | skill {s_idx:02d}/{len(skill_info)}: {label}"
                    )
                    entry["skill_records"][uri] = {"label": label, "count": cnt, "records": records}
                    cp["done_skill_combos"].append(combo_key)
                    cp["profiles_collected"] = budget.profiles_collected
                    save_checkpoint(cp)
                    save_results(results)
                    if cnt > 0:
                        print(f"       '{label}': {cnt} profiles")
                    sleep(SLEEP)

        print("\nAll medical occupations processed within this run.")

    except StopRun as e:
        print(f"\nThe run stopped: {e}")
        print(f"   Requests: {budget.requests_made}/{MAX_REQUESTS_PER_RUN} | "
              f"Profiles: {budget.profiles_collected}/{MAX_PROFILES_TOTAL}")
        print("   Re-run the same script to continue from where it stopped.")

    print(f"\nTotal profiles collected so far: {budget.profiles_collected}/{MAX_PROFILES_TOTAL}")
    print(f"Results:    {OUTFILE}")
    print(f"Checkpoint: {CHECKPOINT_FILE}")


if __name__ == "__main__":
    main()