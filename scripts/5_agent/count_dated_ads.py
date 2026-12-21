#!/usr/bin/env python3
# ESCOBio -- dated ads per country and month (choice of periods).
# Paper section: 3.6.  Part of step 5 of the pipeline (see README.md).
"""Count advertisements per country and month, to choose the baseline, tuning and test periods
for the drift evaluation.

Usage (from the repository root):
    python scripts/5_agent/count_dated_ads.py --jsonl data/work/analysis_set/demand_analysis.jsonl --out data/work/graph_results_occ/drift

Writes:
    ads_by_country_month.csv   country, month, n_all, n_dated, n_temporal_ok, n_with_skill
    ads_by_country_month_source.csv   the same, split by source
    ads_by_month_wide.csv      temporal_ok ads, one column per country (easy to read)
Prints the wide table and the first/last month with >= --min-ads temporal_ok ads per country.
"""
import argparse
import json
import os
from collections import defaultdict

import pandas as pd


def truthy(v):
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes")
    return bool(v)


def month_of(rec):
    m = rec.get("month")
    if m:
        return str(m)[:7]
    d = rec.get("date")
    return str(d)[:7] if d else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jsonl", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-ads", type=int, default=500,
                    help="minimum temporal_ok ads in a month to call it usable")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    cnt = defaultdict(lambda: [0, 0, 0, 0])  # all, dated, temporal_ok, with_skill
    n = 0
    with open(a.jsonl, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            n += 1
            c = r.get("country", "?")
            s = r.get("source", "?")
            m = month_of(r) or "undated"
            k = (c, s, m)
            cnt[k][0] += 1
            if truthy(r.get("dated", False)):
                cnt[k][1] += 1
            if truthy(r.get("temporal_ok", False)):
                cnt[k][2] += 1
            if r.get("skills"):
                cnt[k][3] += 1
    print(f"{n:,} ads read")

    rows = [dict(country=c, source=s, month=m, n_all=v[0], n_dated=v[1],
                 n_temporal_ok=v[2], n_with_skill=v[3])
            for (c, s, m), v in cnt.items()]
    df = pd.DataFrame(rows).sort_values(["country", "source", "month"])
    df.to_csv(os.path.join(a.out, "ads_by_country_month_source.csv"), index=False)

    by_cm = (df.groupby(["country", "month"])[["n_all", "n_dated", "n_temporal_ok", "n_with_skill"]]
             .sum().reset_index())
    by_cm.to_csv(os.path.join(a.out, "ads_by_country_month.csv"), index=False)

    wide = (by_cm.pivot(index="month", columns="country", values="n_temporal_ok")
            .fillna(0).astype(int))
    wide["all"] = wide.sum(axis=1)
    wide.to_csv(os.path.join(a.out, "ads_by_month_wide.csv"))
    pd.set_option("display.width", 200)
    print("\nTemporal_ok ads per month and country:")
    print(wide.to_string())

    print(f"\nMonths with >= {a.min_ads} temporal_ok ads, per country:")
    for c in sorted(by_cm.country.unique()):
        sub = by_cm[(by_cm.country == c) & (by_cm.month != "undated")
                    & (by_cm.n_temporal_ok >= a.min_ads)]
        tot = int(by_cm[(by_cm.country == c) & (by_cm.month != "undated")].n_temporal_ok.sum())
        if len(sub):
            print(f"  {c}: {len(sub)} months, {sub.month.min()} to {sub.month.max()}, "
                  f"{int(sub.n_temporal_ok.sum()):,} ads (all temporal_ok: {tot:,})")
        else:
            print(f"  {c}: no month reaches the minimum (all temporal_ok: {tot:,})")


if __name__ == "__main__":
    main()