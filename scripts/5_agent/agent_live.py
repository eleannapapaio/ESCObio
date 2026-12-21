#!/usr/bin/env python3
# ESCOBio -- the agent on a stream, with live ESCOX extraction and timing.
# Paper section: 4.3.  Part of step 5 of the pipeline (see README.md).
"""The agent with live skill extraction, skills it has not seen, gap status and a saved state.

For every new posting (text): ESCOX extracts the ESCO skills -> DriftAgent (sliding window of 500, rule
count >= max(3 x baseline share x 500, 10)) -> alerts with a gap status. Skills that were never seen in the
baseline are tracked as new skills (baseline share 1/n_baseline) and listed with first and last date. The status
of a skill outside the skill graph is found by comparing its ESCO label with the supply skills (identical label,
or cosine >= 0.75 with the encoder). The state can be saved and the run continued later (--resume).

Baseline shares come from the skills already stored for the baseline period; the test postings go through ESCOX.

Usage (from the repository root; drift_eval.py and drift_agent.py must stay in the same folder):
    python scripts/5_agent/agent_live.py --jsonl <file with the posting text and the stored skills>
        --vocab data/work/skills_vocabulary_demand.csv --supply-vocab data/work/skills_vocabulary_supply.csv
        --mismatch data/work/graph_results_occ/mismatch_scores.csv --esco-skills <ESCO skills_en.csv>
        --encoder data/work/models/minilm_ft_syn_s13 --out data/work/graph_results_occ/agent_live --limit 1500 --state
    then, to continue from where it stopped:   ... --resume --skip 1500 --limit 1500 --state
--text-field names the text column (found among text, description, content, ...). --stub tests without ESCOX
and without a model (the text is searched for known skill labels; a hashed-trigram encoder is used).
"""
import argparse
import json
import os
import platform
import sys
import time

import numpy as np
import pandas as pd

import drift_eval as de
from drift_agent import DriftAgent, HashEncoder, SbertEncoder, StatusResolver, sid
from escobio.paths import ESCO

TEXT_FIELDS = ["text", "description", "content", "body", "job_description", "full_text", "ad_text", "raw_text"]


class StubExtractor:
    """Only for tests (not ESCOX): finds the known skill labels that occur literally in the text."""

    def __init__(self, label_by_id):
        self.pairs = [(i, l.lower()) for i, l in label_by_id.items() if len(l) > 3]

    def get_skills(self, texts):
        return [[f"http://data.europa.eu/esco/skill/{i}" for i, l in self.pairs if l in x.lower()] for x in texts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jsonl", required=True)
    ap.add_argument("--vocab", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--supply-vocab", default=None)
    ap.add_argument("--mismatch", default=None)
    ap.add_argument("--esco-skills", default=None, help="ESCO skills csv with conceptUri and preferredLabel")
    ap.add_argument("--encoder", default="sentence-transformers/all-MiniLM-L6-v2")
    ap.add_argument("--tau", type=float, default=0.75)
    ap.add_argument("--text-field", default=None)
    ap.add_argument("--limit", type=int, default=2000, help="test postings per stream (0 = all)")
    ap.add_argument("--skip", type=int, default=0, help="test postings to skip (for --resume)")
    ap.add_argument("--state", action="store_true", help="save the state of each stream at the end")
    ap.add_argument("--consolidate", action="store_true",
                    help="before saving, add the processed postings to the baseline so that new skills become known skills")
    ap.add_argument("--resume", action="store_true", help="load the saved state of each stream")
    ap.add_argument("--device", default=None)
    ap.add_argument("--skill-threshold", type=float, default=0.6)
    ap.add_argument("--live-baseline", type=int, default=0,
                    help="extract the last N baseline postings of each stream with the same live extractor and use them as baseline "
                         "(so that baseline and new postings come from the same extraction)")
    ap.add_argument("--trace", default="",
                    help="comma-separated labels (or ids) of skills whose window count is written to trace_<skip>.csv, "
                         "for the figure made by plot_agent.py")
    ap.add_argument("--stub", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    voc = pd.read_csv(a.vocab)
    labels = {str(i): str(l) for i, l in zip(voc["skill_id"], voc["label"])}
    if a.esco_skills:
        es = pd.read_csv(a.esco_skills)
        for u, l in zip(es["conceptUri"], es["preferredLabel"]):
            labels.setdefault(sid(u), str(l))
    graph = {}
    if a.mismatch:
        mm = pd.read_csv(a.mismatch)
        for r in mm.itertuples():
            st = "gap" if r.mismatch >= 1 else "similar" if r.mismatch > 0 else "covered"
            graph[str(r.demand)] = (st, str(getattr(r, "best_supply", "")), float(getattr(r, "best_cosine", float("nan"))))
    supply = []
    if a.supply_vocab:
        supply = pd.read_csv(a.supply_vocab)["label"].astype(str).tolist()
    encoder = HashEncoder() if a.stub else (SbertEncoder(a.encoder) if supply else None)
    resolver = StatusResolver(supply, graph, labels, encoder, a.tau)

    by_label = {l.strip().lower(): i for i, l in labels.items()}
    trace_ids = {}
    for t in [x.strip() for x in a.trace.split(",") if x.strip()]:
        i = by_label.get(t.lower(), t)
        trace_ids[i] = labels.get(i, t)
    trace_rows = []

    # ---- read the postings of the evaluation streams
    streams = {u: {"base": [], "test": []} for u in de.UNITS}
    field = a.text_field
    with open(a.jsonl, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if field is None:
                field = next((k for k in TEXT_FIELDS if k in r), None)
                if field is None:
                    raise SystemExit("No text field found. The first posting has the keys: " + ", ".join(r.keys())
                                     + "\nUse --text-field NAME, or point --jsonl at the file with the posting text.")
                print(f"Text field: {field}")
            u = de.UNIT_KEY.get((r.get("country"), str(r.get("source", ""))))
            if u is None or not de.truthy(r.get("temporal_ok", False)):
                continue
            m = de.month_of(r)
            if not m:
                continue
            b0, b1, t0, t1 = de.PERIODS[u]
            part = "base" if b0 <= m <= b1 else ("test" if t0 <= m <= t1 else None)
            if part is None:
                continue
            streams[u][part].append((str(r.get("date") or m), sorted({sid(x) for x in (r.get("skills") or [])}),
                                     r.get(field) or ""))
    for u in streams:
        for part in streams[u]:
            streams[u][part].sort(key=lambda t: t[0])

    # ---- extractor
    if a.stub:
        ext = StubExtractor(labels)
    else:
        from esco_skill_extractor import SkillExtractor
        kw = {"skills_threshold": a.skill_threshold}
        if a.device:
            kw["device"] = a.device
        ext = SkillExtractor(**kw)
        ext.get_skills(["warm-up text for the model"])  # the first call builds embeddings, not timed

    rows, alerts, new_rows = [], [], []
    for u in de.UNITS:
        state_path = os.path.join(a.out, f"state_{u.replace(' ', '_')}.json")
        if a.live_baseline and not (a.resume and os.path.exists(state_path)):
            bt = streams[u]["base"][-a.live_baseline:]
            print(f"\n{u}: extracting {len(bt):,} baseline postings live ...")
            live_ids = []
            for k in range(0, len(bt), 16):
                for uris in ext.get_skills([t[2] for t in bt[k:k + 16]]):
                    live_ids.append(sorted({sid(x) for x in uris}))
            base = live_ids
        else:
            base = [t[1] for t in streams[u]["base"]]
        test = streams[u]["test"][a.skip:]
        if a.limit:
            test = test[:a.limit]
        state_path = os.path.join(a.out, f"state_{u.replace(' ', '_')}.json")
        if not base or len(test) < 10:
            print(f"{u}: not enough postings, skipped")
            continue
        if a.resume and os.path.exists(state_path):
            agent = DriftAgent.load(state_path, resolver)
            print(f"\n{u}: state loaded from {state_path}, window holds {len(agent.win)} postings, "
                  f"{len(agent.new)} new skills known")
        else:
            cnt = {}
            for ids in base:
                for s in ids:
                    cnt[s] = cnt.get(s, 0) + 1
            agent = DriftAgent(cnt, len(base), labels, resolver)
            agent.warm(base[-agent.n:])
            print(f"\n{u}: baseline {len(base):,} postings, {len(test):,} test postings")

        t_ext, t_agent, jac, same, n_ev, n_new_alerts = [], [], [], 0, 0, 0
        l0 = resolver.lookups
        for i, (d, stored, text) in enumerate(test):
            t0 = time.perf_counter_ns()
            uris = ext.get_skills([text])[0]
            t1 = time.perf_counter_ns()
            ev = agent.observe(uris, d)
            for ti, tl in trace_ids.items():
                trace_rows.append(dict(stream=u, posting=a.skip + i, date=d, skill_id=ti, skill=tl,
                                       count=agent.counts.get(ti, 0), threshold=agent.threshold(ti),
                                       alert=int(any(e["skill_id"] == ti for e in ev))))
            t2 = time.perf_counter_ns()
            t_ext.append(t1 - t0)
            t_agent.append(t2 - t1)
            live, st = {sid(x) for x in uris}, set(stored)
            jac.append(1.0 if not live and not st else len(live & st) / len(live | st))
            same += live == st
            for e in ev:
                e.update(stream=u, posting=a.skip + i)
                alerts.append(e)
                n_ev += 1
                n_new_alerts += e["new"]
        te, ta = np.array(t_ext) / 1e6, np.array(t_agent) / 1e6
        rows.append(dict(stream=u, postings=len(test), extraction_ms_median=np.median(te),
                         extraction_ms_p95=np.percentile(te, 95), agent_ms_median=np.median(ta),
                         agent_ms_p95=np.percentile(ta, 95), agent_ms_max=ta.max(),
                         postings_per_second=len(test) / ((te.sum() + ta.sum()) / 1e3),
                         identical_skill_sets=same / len(test), mean_jaccard=float(np.mean(jac)),
                         new_skills=len(agent.new), alerts=n_ev, alerts_on_new_skills=n_new_alerts,
                         status_lookups=resolver.lookups - l0))
        for s, rec in agent.new.items():
            lab = agent.labels.get(s) or resolver.label(s)
            new_rows.append(dict(stream=u, skill_id=s, skill=lab or "", uri=rec["uri"], postings=rec["postings"],
                                 first_seen=rec["first_seen"], last_seen=rec["last_seen"]))
        print(f"   extraction median {np.median(te):.1f} ms, agent median {np.median(ta) * 1000:.0f} us, "
              f"identical skill sets {100 * same / len(test):.1f}%, new skills {len(agent.new)}, alerts {n_ev}")
        if a.consolidate:
            print(f"   baseline updated: {agent.consolidate()} new skills now part of the baseline (n_baseline = {agent.n_base:,})")
        if a.state:
            agent.save(state_path)
            print(f"   state saved to {state_path}")

    res = pd.DataFrame(rows)
    al = pd.DataFrame(alerts)
    nw = pd.DataFrame(new_rows)
    if len(nw):
        nw = nw.sort_values("postings", ascending=False)
    if trace_rows:
        pd.DataFrame(trace_rows).to_csv(os.path.join(a.out, f"trace_{a.skip}.csv"), index=False)
    res.to_csv(os.path.join(a.out, "agent_live_summary.csv"), index=False)
    al.to_csv(os.path.join(a.out, "agent_live_alerts.csv"), index=False)
    nw.to_csv(os.path.join(a.out, "agent_live_new_skills.csv"), index=False)
    pd.set_option("display.width", 240)
    print("\nTime per posting and agreement with the stored extraction:")
    print(res.round(3).to_string(index=False))
    if len(al):
        print("\nAlerts by gap status (new = skill never seen in the baseline):")
        print(al.groupby(["status", "new"]).size().to_string())
    print(f"\nSkills never seen in the baseline: {len(nw)} (agent_live_new_skills.csv)")
    print(f"\nPython {sys.version.split()[0]}, {platform.platform()}, processor: {platform.processor()}")
    print(f"Files written to {a.out}")


if __name__ == "__main__":
    main()