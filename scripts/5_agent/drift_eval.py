#!/usr/bin/env python3
# ESCOBio -- injected increases; rule vs CUSUM, Kleinberg, count test, ADWIN.
# Paper section: 3.6, 4.3, Table 6.  Part of step 5 of the pipeline (see README.md).
"""Drift detection evaluation with synthetic increases injected into real advertisements.

Protocol (frozen before running):
  * Countries/periods: SE, FR, DE, contiguous baseline and test periods (PERIODS below), temporal_ok ads only.
  * Tracked skills: the healthcare skill vocabulary (skills_vocabulary_demand.csv).
  * The test stream is cut into consecutive windows of N=500 ads (the remainder is dropped).
  * Fixed rule: d_s = (m_s / N) / p_s, p_s = baseline frequency (1 / n_baseline if absent);
    alert if d_s >= FACTOR (3) and m_s >= MIN_M (10). Only increases are alerted.
  * Comparators on the same window counts: CUSUM (one-sided), ADWIN (river), Kleinberg bursts (two-state).
    Their one parameter is set so that the number of alerts on the UNMODIFIED test stream does not exceed
    that of the fixed rule (equal alert rate). All methods use the same minimum of MIN_M mentions.
  * Injection: skill s, factor k in {2,3,5}, onset window w0: from w0 to the end of the test stream each ad
    gets the skill with probability (k-1)p/(1-p) (done at window level with binomial draws). Skills are
    grouped into low/medium/high baseline frequency (terciles among skills with >= 5 baseline mentions).
  * Detected = an alert for that skill within HORIZON ads after the onset window starts. Delay in ads.

Usage (from the repository root):
    pip install river            (for ADWIN; skipped if missing)
    python scripts/5_agent/drift_eval.py --jsonl data/work/analysis_set/demand_analysis.jsonl
        --vocab data/work/skills_vocabulary_demand.csv --out data/work/graph_results_occ/drift_v3 --sensitivity
"""
import argparse
import json
import math
import os

import numpy as np
import pandas as pd
from scipy.stats import nbinom

# One stream per (country, source): sources differ a lot in how many skills are extracted per ad
# (e.g. DE eures 7.3 vs eures-escox 3.8; FR eures has none), so mixing them would let changes in the
# source mix look like changes in demand. Ads from sources outside this list are not used.
# unit name: (country, source, baseline start, baseline end, test start, test end) (months, inclusive)
UNITS = {
    "SE jobbland": ("SE", "jobbland", "2024-08", "2024-12", "2025-01", "2025-03"),
    "FR eures-escox": ("FR", "eures-escox", "2025-11", "2026-01", "2026-02", "2026-02"),
    "DE eures": ("DE", "eures", "2025-11", "2025-12", "2026-01", "2026-02"),
    "DE eures-escox": ("DE", "eures-escox", "2025-11", "2025-12", "2026-01", "2026-02"),
}
PERIODS = {u: v[2:] for u, v in UNITS.items()}
UNIT_KEY = {(v[0], v[1]): u for u, v in UNITS.items()}
N_WIN, FACTOR, MIN_M, HORIZON_ADS = 500, 3.0, 10, 2000
KS = (2, 3, 5)
CUSUM_H = [1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 50, 100, 200]
KLEIN_G = [0.05, 0.1, 0.25, 0.5, 1, 2, 3, 5, 8, 12, 20, 40]
CNT_A = [0.5, 0.2, 0.1, 0.05, 0.01, 1e-3, 1e-4, 1e-5, 1e-6, 1e-8, 1e-10, 1e-12, 1e-16, 1e-20, 1e-30]
TOPK = 10
ADWIN_D = [0.5, 0.2, 0.1, 0.05, 0.02, 0.01, 0.002, 1e-3, 1e-4, 1e-6, 1e-8, 1e-12]


# ----------------------------------------------------------------------------- data
def truthy(v):
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes")
    return bool(v)


def month_of(r):
    m = r.get("month")
    if m:
        return str(m)[:7]
    d = r.get("date")
    return str(d)[:7] if d else None


def sid(e):
    if isinstance(e, dict):
        e = e.get("uri") or e.get("id") or ""
    return str(e).rstrip("/").split("/")[-1]


def load(jsonl, vocab_csv, gaps_csv=None, confirmed_only=False):
    voc = pd.read_csv(vocab_csv)
    if gaps_csv:
        g = pd.read_csv(gaps_csv)
        vl = set(voc["label"].astype(str).str.strip().str.lower())
        col = max(g.columns, key=lambda c: g[c].astype(str).str.strip().str.lower().isin(vl).sum())
        print(f"Gap file columns: {list(g.columns)}; skill names read from '{col}'")
        if confirmed_only and "covered" not in g.columns:
            raise SystemExit("--confirmed-only needs a 'covered' column in the gaps file")
        if confirmed_only and "covered" in g.columns:
            g = g[g["covered"] == 0]
        keep = set(g[col].astype(str).str.strip().str.lower())
        voc = voc[voc["label"].astype(str).str.strip().str.lower().isin(keep)].reset_index(drop=True)
        print(f"Restricted to gap skills: {len(voc)} of {len(keep)} listed skills found in the vocabulary")
    ids = [str(x) for x in voc["skill_id"]]
    idx = {s: i for i, s in enumerate(ids)}
    data = {c: {"base": [], "test": []} for c in PERIODS}
    with open(jsonl, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            c = UNIT_KEY.get((r.get("country"), str(r.get("source", ""))))
            if c is None or not truthy(r.get("temporal_ok", False)):
                continue
            m = month_of(r)
            if not m:
                continue
            b0, b1, t0, t1 = PERIODS[c]
            part = "base" if b0 <= m <= b1 else ("test" if t0 <= m <= t1 else None)
            if part is None:
                continue
            sk = sorted({idx[s] for s in map(sid, r.get("skills") or []) if s in idx})
            data[c][part].append((str(r.get("date") or m), np.array(sk, dtype=int)))
    for c in data:
        for part in data[c]:
            data[c][part].sort(key=lambda t: t[0])
            data[c][part] = [t[1] for t in data[c][part]]
    return ids, data


def window_counts(ads, S, N):
    W = len(ads) // N
    M = np.zeros((S, W))
    for w in range(W):
        for a in ads[w * N:(w + 1) * N]:
            M[a, w] += 1
    return M


def prepare(ads_base, ads_test, S, N):
    n_base = len(ads_base)
    cnt = np.zeros(S)
    for a in ads_base:
        cnt[a] += 1
    p = np.where(cnt > 0, cnt / n_base, 1.0 / n_base)
    return dict(M=window_counts(ads_test, S, N), B=window_counts(ads_base, S, N),
                p=p, cnt=cnt, n_base=n_base, N=N, K=S)


# ----------------------------------------------------------------------------- detectors
# every detector takes M (skills x windows), p (skills) and returns a boolean alert matrix
def fixed_alerts(M, p, N, factor=FACTOR, min_m=MIN_M, **_):
    return ((M / N) / p[:, None] >= factor) & (M >= min_m)


def cusum_alerts(M, p, N, h, min_m=MIN_M, k=0.5, **_):
    S, W = M.shape
    z = (M - N * p[:, None]) / np.sqrt(N * p[:, None] * (1 - p[:, None]))
    out = np.zeros((S, W), bool)
    cs = np.zeros(S)
    for w in range(W):
        cs = np.maximum(0, cs + z[:, w] - k)
        a = (cs > h) & (M[:, w] >= min_m)
        out[:, w] = a
        cs[a] = 0
    return out


def kleinberg_alerts(M, p, N, gamma, min_m=MIN_M, s=FACTOR, **_):
    S, W = M.shape
    q0 = np.minimum(p, 0.95)
    q1 = np.minimum(s * p, 0.95)
    tau = gamma * math.log(max(W, 2))
    c0 = -(M * np.log(q0)[:, None] + (N - M) * np.log1p(-q0)[:, None])
    c1 = -(M * np.log(q1)[:, None] + (N - M) * np.log1p(-q1)[:, None])
    f0, f1 = np.zeros(S), np.full(S, tau)
    burst = np.zeros((S, W), bool)
    for w in range(W):
        n0 = np.minimum(f0, f1) + c0[:, w]
        n1 = np.minimum(f1, f0 + tau) + c1[:, w]
        f0, f1 = n0, n1
        burst[:, w] = f1 < f0
    prev = np.concatenate([np.zeros((S, 1), bool), burst[:, :-1]], axis=1)
    return burst & ~prev & (M >= min_m)


def adwin_alerts(M, p, N, delta, B, min_m=MIN_M, **_):
    from river.drift import ADWIN
    # ADWIN needs many observations, so each window is split into BLOCKS blocks of N/BLOCKS ads and the
    # window's mentions are spread over the blocks at random (same distribution as the ad-level stream).
    S, W = M.shape
    out = np.zeros((S, W), bool)
    rng = np.random.default_rng(0)
    blocks = 20
    size = N / blocks
    pv = np.full(blocks, 1.0 / blocks)
    for s in range(S):
        if M[s].max() < min_m:
            continue
        try:
            d = ADWIN(delta=delta, clock=1, min_window_length=2, grace_period=4)
        except TypeError:
            d = ADWIN(delta=delta, clock=1)
        for m in B[s]:
            for x in rng.multinomial(int(m), pv):
                d.update(float(x / size))
        for w in range(W):
            hit = False
            for x in rng.multinomial(int(M[s, w]), pv):
                before = d.estimation
                d.update(float(x / size))
                if d.drift_detected and d.estimation > before:
                    hit = True
            out[s, w] = hit and M[s, w] >= min_m
    return out


def count_score(M, cnt, n_base, N, min_m=MIN_M):
    """-log P(X >= m) under the gamma-Poisson predictive distribution of the baseline (gated)."""
    a = (cnt + 0.5)[:, None]
    pnb = n_base / (n_base + N)
    sc = -nbinom.logsf(M - 1, a, pnb)
    return np.where(M >= min_m, np.minimum(sc, 1e6), -np.inf)


def count_alerts(M, cnt, n_base, N, alpha, K, min_m=MIN_M, **_):
    """Alert if the Bonferroni-corrected p-value (over the K tracked skills) is <= alpha."""
    sc = count_score(M, cnt, n_base, N, min_m)
    return sc >= -math.log(alpha / K)


def have_adwin():
    try:
        import river.drift  # noqa: F401
        return True
    except Exception:
        return False


METHODS = {"Fixed rule": None, "Count test": ("alpha", CNT_A), "CUSUM": ("h", CUSUM_H), "Kleinberg bursts": ("gamma", KLEIN_G),
           "ADWIN": ("delta", ADWIN_D)}


def run(method, prep, rows, param):
    M = prep["M"][rows]
    p = prep["p"][rows]
    N = prep["N"]
    if method == "Fixed rule":
        return fixed_alerts(M, p, N)
    if method == "Count test":
        return count_alerts(M, prep["cnt"][rows], prep["n_base"], N, alpha=param, K=prep["K"])
    if method == "CUSUM":
        return cusum_alerts(M, p, N, h=param)
    if method == "Kleinberg bursts":
        return kleinberg_alerts(M, p, N, gamma=param)
    return adwin_alerts(M, p, N, delta=param, B=prep["B"][rows])


def calibrate(method, prep, target):
    """Pick the most sensitive parameter whose alert count on the unmodified stream is <= target."""
    name, grid = METHODS[method]
    allrows = np.arange(prep["M"].shape[0])
    best = None
    for g in grid:  # grids run from sensitive to strict for CUSUM/Kleinberg; ADWIN from loose to strict
        n = int(run(method, prep, allrows, g).sum())
        if n <= target:
            return g, n
        best = (g, n)
    return best  # strictest value, even if it still exceeds the target


# ----------------------------------------------------------------------------- injection
def inject(row, p, k, w0, N, rng):
    m = row.copy()
    q = min((k - 1) * p / (1 - p), 0.95)
    for w in range(w0, len(m)):
        m[w] += rng.binomial(max(int(N - m[w]), 0), q)
    return m


def trials(prep, S, params, methods, rng, n_skills, n_onsets, ks=KS, groups=True, seed=1):
    M, p, cnt, N = prep["M"], prep["p"], prep["cnt"], prep["N"]
    W = M.shape[1]
    H = max(1, math.ceil(HORIZON_ADS / N))
    elig = np.where(cnt >= 5)[0]
    if len(elig) < 3 or W < H + 2:
        return []
    freq = p[elig]
    t1, t2 = np.quantile(freq, [1 / 3, 2 / 3])
    grp = {"low": elig[freq <= t1], "medium": elig[(freq > t1) & (freq <= t2)], "high": elig[freq > t2]}
    onset_pool = np.arange(1, max(2, W - H))
    out = []
    Lc = count_score(M, cnt, prep["n_base"], N)
    ratio = np.where(M >= MIN_M, (M / N) / p[:, None], -np.inf)
    for g, pool in grp.items():
        if len(pool) == 0:
            continue
        sk = rng.choice(pool, size=min(n_skills, len(pool)), replace=False)
        for s in sk:
            ons = rng.choice(onset_pool, size=min(n_onsets, len(onset_pool)), replace=False)
            for k in ks:
                if k * p[s] > 0.9:
                    continue
                for w0 in ons:
                    mod = inject(M[s], p[s], k, int(w0), N, np.random.default_rng([seed, int(s), int(w0), int(round(k * 100))]))
                    sub = dict(M=mod[None, :], B=prep["B"][[s]], p=p[[s]], N=N, cnt=cnt[[s]], n_base=prep["n_base"], K=prep["K"])
                    lc_mod = count_score(mod[None, :], cnt[[s]], prep["n_base"], N)[0]
                    r_mod = np.where(mod >= MIN_M, (mod / N) / p[s], -np.inf)
                    for name, own, table in (("Count test (top-%d)" % TOPK, lc_mod, Lc),
                                             ("Ratio (top-%d)" % TOPK, r_mod, ratio)):
                        first = None
                        for w in range(w0, w0 + H):
                            if not np.isfinite(own[w]):
                                continue
                            col = table[:, w].copy()
                            col[s] = -np.inf
                            if (col > own[w]).sum() < TOPK:
                                first = w - w0
                                break
                        out.append(dict(method=name, group=g, k=k, skill=int(s), onset=int(w0),
                                        detected=int(first is not None),
                                        delay_ads=(first + 1) * N if first is not None else np.nan))
                    for meth in methods:
                        a = run(meth, sub, np.array([0]), params[meth])[0]
                        hit = np.where(a[w0:w0 + H])[0]
                        out.append(dict(method=meth, group=g, k=k, skill=int(s), onset=int(w0),
                                        detected=int(len(hit) > 0),
                                        delay_ads=(int(hit[0]) + 1) * N if len(hit) else np.nan))
    return out


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jsonl", required=True)
    ap.add_argument("--vocab", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--skills-per-group", type=int, default=20)
    ap.add_argument("--onsets", type=int, default=5)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--sensitivity", action="store_true")
    ap.add_argument("--ks", default="1.5,2,3,4,5,7,10", help="sizes of the injected increases (times the baseline rate)")
    ap.add_argument("--gaps", default=None, help="CSV with the gap skills (e.g. gap_ranking_reviewed.csv); restricts the tracked skills")
    ap.add_argument("--confirmed-only", action="store_true", help="with --gaps: keep rows with covered == 0")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    ks = tuple(float(x) for x in a.ks.split(","))

    ids, data = load(a.jsonl, a.vocab, a.gaps, a.confirmed_only)
    S = len(ids)
    methods = [m for m in METHODS if m != "ADWIN" or have_adwin()]
    if "ADWIN" not in methods:
        print("river is not installed: ADWIN skipped (pip install river)")

    fa_rows, tr_rows, par_rows = [], [], []
    for c in PERIODS:
        base, test = data[c]["base"], data[c]["test"]
        print(f"\n{c}: baseline {len(base):,} ads, test {len(test):,} ads")
        prep = prepare(base, test, S, N_WIN)
        W = prep["M"].shape[1]
        print(f"   {W} test windows of {N_WIN} ads")
        if W < 4:
            print("   too few windows, skipped")
            continue
        allrows = np.arange(S)
        target = int(fixed_alerts(prep["M"], prep["p"], N_WIN).sum())
        params = {"Fixed rule": None}
        for m in methods:
            if m == "Fixed rule":
                n = target
            else:
                params[m], n = calibrate(m, prep, target)
            fa_rows.append(dict(country=c, method=m, param=params.get(m), alerts=n,
                                ads=W * N_WIN, per_1000_ads=1000 * n / (W * N_WIN)))
            print(f"   {m}: parameter {params.get(m)}, alerts on unmodified stream {n}")
        for r in trials(prep, S, params, methods, rng, a.skills_per_group, a.onsets, ks=ks, seed=a.seed):
            r["country"] = c
            tr_rows.append(r)

    fa = pd.DataFrame(fa_rows)
    tr = pd.DataFrame(tr_rows)
    fa.to_csv(os.path.join(a.out, "drift_false_alarms.csv"), index=False)
    tr.to_csv(os.path.join(a.out, "drift_trials.csv"), index=False)

    def summarise(df, keys):
        g = df.groupby(keys)
        return pd.DataFrame({"trials": g.size(), "detected_pct": 100 * g.detected.mean(),
                             "median_delay_ads": g.delay_ads.median()}).reset_index()

    summarise(tr, ["country", "method", "group", "k"]).to_csv(
        os.path.join(a.out, "drift_detection_by_country.csv"), index=False)
    pooled = summarise(tr, ["method", "k"])
    fa_pool = fa.groupby("method").agg(alerts=("alerts", "sum"), ads=("ads", "sum")).reset_index()
    fa_pool["false_alarms_per_1000_ads"] = 1000 * fa_pool.alerts / fa_pool.ads
    pooled = pooled.merge(fa_pool[["method", "false_alarms_per_1000_ads"]], on="method", how="left")
    pooled.to_csv(os.path.join(a.out, "drift_table.csv"), index=False)
    summarise(tr, ["method", "group", "k"]).to_csv(os.path.join(a.out, "drift_detection_by_group.csv"), index=False)
    pd.set_option("display.width", 200)
    print("\nPooled over countries (rows: method, k):")
    print(pooled.round(1).to_string(index=False))
    print("\nBy baseline frequency group (k=3):")
    print(summarise(tr[tr.k == 3], ["method", "group"]).round(1).to_string(index=False))

    if a.sensitivity:
        rows = []
        for N in (250, 500, 1000):
            for factor in (2.0, 3.0, 4.0):
                for min_m in (5, 10, 20):
                    det, delay, alerts, ads = [], [], 0, 0
                    for c in PERIODS:
                        prep = prepare(data[c]["base"], data[c]["test"], S, N)
                        if prep["M"].shape[1] < 4:
                            continue
                        alerts += int(fixed_alerts(prep["M"], prep["p"], N, factor, min_m).sum())
                        ads += prep["M"].shape[1] * N
                        M, p, cnt = prep["M"], prep["p"], prep["cnt"]
                        W = M.shape[1]
                        H = max(1, math.ceil(HORIZON_ADS / N))
                        elig = np.where(cnt >= 5)[0]
                        if len(elig) < 3 or W < H + 2:
                            continue
                        r2 = np.random.default_rng(a.seed)
                        for s in r2.choice(elig, size=min(60, len(elig)), replace=False):
                            for w0 in r2.choice(np.arange(1, max(2, W - H)), size=min(3, max(1, W - H - 1)), replace=False):
                                if 3 * p[s] > 0.9:
                                    continue
                                mod = inject(M[s], p[s], 3, int(w0), N, r2)
                                al = fixed_alerts(mod[None, :], p[[s]], N, factor, min_m)[0][w0:w0 + H]
                                hit = np.where(al)[0]
                                det.append(len(hit) > 0)
                                delay.append((hit[0] + 1) * N if len(hit) else np.nan)
                    rows.append(dict(window=N, factor=factor, min_mentions=min_m,
                                     detected_pct=100 * np.mean(det) if det else np.nan,
                                     median_delay_ads=np.nanmedian(delay) if det else np.nan,
                                     false_alarms_per_1000_ads=1000 * alerts / ads if ads else np.nan))
        sens = pd.DataFrame(rows)
        sens.to_csv(os.path.join(a.out, "drift_sensitivity.csv"), index=False)
        print("\nSensitivity of the fixed rule (k=3):")
        print(sens.round(2).to_string(index=False))
    print(f"\nFiles written to {a.out}")


if __name__ == "__main__":
    main()