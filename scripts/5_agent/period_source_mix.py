#!/usr/bin/env python3
# ESCOBio -- source mix of the baseline and test periods.
# Paper section: 3.6.  Part of step 5 of the pipeline (see README.md).
"""Source mix of the baseline and test periods used in drift_eval.py.

Usage (from the repository root):
    python scripts/5_agent/period_source_mix.py --jsonl data/work/analysis_set/demand_analysis.jsonl --out data/work/graph_results_occ/drift

Prints, for each country and period (baseline/test), the number of temporal_ok ads per source, the share of
ads with at least one extracted skill, and the mean number of skills per ad. If the source mix differs between
baseline and test, the alerts on the unmodified stream partly reflect a change of source, not of demand.
"""
import argparse
import json
import os

import pandas as pd

PERIODS = {
    "SE": ("2024-08", "2024-12", "2025-01", "2025-03"),
    "FR": ("2025-11", "2026-01", "2026-02", "2026-02"),
    "DE": ("2025-11", "2025-12", "2026-01", "2026-02"),
}


def truthy(v):
    return v.strip().lower() in ("1", "true", "yes") if isinstance(v, str) else bool(v)


ap = argparse.ArgumentParser()
ap.add_argument("--jsonl", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
rows = []
with open(a.jsonl, encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        c = r.get("country")
        if c not in PERIODS or not truthy(r.get("temporal_ok", False)):
            continue
        m = str(r.get("month") or r.get("date") or "")[:7]
        b0, b1, t0, t1 = PERIODS[c]
        part = "baseline" if b0 <= m <= b1 else ("test" if t0 <= m <= t1 else None)
        if part is None:
            continue
        n = len(r.get("skills") or [])
        rows.append((c, part, str(r.get("source", "?")), m, n))
df = pd.DataFrame(rows, columns=["country", "period", "source", "month", "n_skills"])
g = df.groupby(["country", "period", "source"])
out = pd.DataFrame({"ads": g.size(), "share_with_skill": g.n_skills.apply(lambda s: (s > 0).mean()),
                    "mean_skills": g.n_skills.mean()}).reset_index()
out["share_of_period"] = out.ads / out.groupby(["country", "period"]).ads.transform("sum")
out.to_csv(os.path.join(a.out, "period_source_mix.csv"), index=False)
pd.set_option("display.width", 200)
print(out.round(3).to_string(index=False))