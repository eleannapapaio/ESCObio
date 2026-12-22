#!/usr/bin/env python3
# ESCOBio -- the agent: sliding window, alert rule, status, saved state.
# Paper section: 3.6.  Part of step 4 of the pipeline (see README.md).
"""The drift agent: sliding window of the last N postings, drift rule, skills it has not seen before, gap status,
and a state that can be saved and loaded.

For every new posting the agent receives the ESCO skill URIs found in it and
  * counts them in a sliding window of N=500 postings,
  * raises an alert for a skill when its count in the window reaches max(3 x baseline share x N, 10)
    (baseline share = 1 / n_baseline for a skill that was never seen in the baseline, so new skills are tracked too),
  * records skills that were never seen in the baseline (first and last date, number of postings),
  * gives every alert a gap status: the status of the skill in the skill graph if it is in the graph, otherwise
    "covered" (identical label in the supply data), "similar" (cosine >= tau to a supply skill) or "gap",
  * can save its whole state (counts, window, registry) and continue from it later.
"""
import json
import zlib
from collections import deque

import numpy as np
from escobio.paths import ESCO


def sid(u):
    return str(u).rstrip("/").split("/")[-1]


class SbertEncoder:
    def __init__(self, name_or_path):
        from sentence_transformers import SentenceTransformer
        self.m = SentenceTransformer(name_or_path)

    def encode(self, texts):
        return np.asarray(self.m.encode(list(texts), normalize_embeddings=True, show_progress_bar=False))


class HashEncoder:
    """Only for tests without a model: hashed character trigrams."""

    def __init__(self, dim=256):
        self.dim = dim

    def encode(self, texts):
        out = np.zeros((len(texts), self.dim))
        for i, t in enumerate(texts):
            t = f"  {t.lower()}  "
            for j in range(len(t) - 2):
                out[i, zlib.crc32(t[j:j + 3].encode()) % self.dim] += 1
        n = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.maximum(n, 1e-9)


class StatusResolver:
    """Gap status of a skill label: from the graph if known, else identical label / cosine to the supply skills."""

    def __init__(self, supply_labels, graph_status=None, esco_labels=None, encoder=None, tau=0.75):
        self.supply = list(supply_labels)
        self.supply_lower = {l.strip().lower(): l for l in self.supply}
        self.graph = {str(k).strip().lower(): v for k, v in (graph_status or {}).items()}  # label -> (status, nearest, cos)
        self.esco = dict(esco_labels or {})
        self.encoder, self.tau = encoder, tau
        self._emb, self._cache = None, {}
        self.lookups = 0

    def label(self, skill_id):
        return self.esco.get(skill_id)

    def status(self, label):
        if label is None:
            return ("unknown", "", float("nan"))
        key = label.strip().lower()
        if key in self._cache:
            return self._cache[key]
        self.lookups += 1
        if key in self.graph:
            r = self.graph[key]
        elif key in self.supply_lower:
            r = ("covered", self.supply_lower[key], 1.0)
        elif self.encoder is None or not self.supply:
            r = ("unknown", "", float("nan"))
        else:
            if self._emb is None:
                self._emb = self.encoder.encode(self.supply)
            v = self.encoder.encode([label])[0]
            sims = self._emb @ v
            j = int(np.argmax(sims))
            r = ("similar" if sims[j] >= self.tau else "gap", self.supply[j], float(sims[j]))
        self._cache[key] = r
        return r


class DriftAgent:
    def __init__(self, base_counts, n_base, labels=None, resolver=None, n=500, factor=3.0, min_m=10):
        self.base = dict(base_counts)
        self.n_base = n_base
        self.labels = dict(labels or {})
        self.resolver = resolver
        self.n, self.factor, self.min_m = n, factor, min_m
        self.reset()

    def reset(self):
        self.counts, self.active, self.win, self.new, self._thr = {}, set(), deque(), {}, {}
        self.seen, self.n_seen = {}, 0  # skills in the postings processed since the last consolidation

    def threshold(self, s):
        t = self._thr.get(s)
        if t is None:
            c = self.base.get(s, 0)
            p = c / self.n_base if c > 0 else 1.0 / self.n_base
            t = max(self.factor * p * self.n, self.min_m)
            self._thr[s] = t
        return t

    def _label(self, s):
        lab = self.labels.get(s)
        if lab is None and self.resolver is not None:
            lab = self.resolver.label(s)
        return lab

    def warm(self, ids_list):
        """Fill the window with earlier postings (no alerts)."""
        for ids in ids_list:
            self.observe_ids(ids, track=False)
        self.active = set()

    def observe(self, uris, date=None):
        uri_of = {sid(u): u for u in uris}
        return self.observe_ids(sorted(uri_of), date, uri_of)

    def observe_ids(self, ids, date=None, uri_of=None, track=True):
        c, thr = self.counts, self.threshold
        for s in (ids if track else ()):
            if s not in self.base:
                rec = self.new.get(s)
                if rec is None:
                    rec = self.new[s] = dict(uri=(uri_of or {}).get(s, s), first_seen=date, last_seen=date, postings=0)
                rec["postings"] += 1
                rec["last_seen"] = date
        if track:
            self.n_seen += 1
            for s in ids:
                self.seen[s] = self.seen.get(s, 0) + 1
        self.win.append(ids)
        for s in ids:
            c[s] = c.get(s, 0) + 1
        if len(self.win) > self.n:
            for s in self.win.popleft():
                c[s] -= 1
                if s in self.active and c[s] < thr(s):
                    self.active.discard(s)
        alerts = []
        for s in ids:
            if c[s] >= thr(s) and s not in self.active:
                self.active.add(s)
                alerts.append(self._alert(s, date))
        return alerts

    def _alert(self, s, date):
        lab = self._label(s)
        st, near, cos = self.resolver.status(lab) if self.resolver is not None else ("unknown", "", float("nan"))
        m = self.counts[s]
        p = self.base.get(s, 0) / self.n_base if self.base.get(s, 0) > 0 else 1.0 / self.n_base
        return dict(date=date, skill_id=s, skill=lab or s, status=st, nearest_supply=near, cosine=cos,
                    new=s not in self.base, mentions_in_window=m, ratio=(m / self.n) / p)

    def consolidate(self):
        """Add the postings processed so far to the baseline: skills seen for the first time become known skills with
        a baseline share, so the next run does not treat them as new. Returns the number of skills that became known."""
        added = [s for s in self.seen if s not in self.base]
        for s, v in self.seen.items():
            self.base[s] = self.base.get(s, 0) + v
        self.n_base += self.n_seen
        self.seen, self.n_seen, self._thr = {}, 0, {}
        for s in added:
            self.new.setdefault(s, {})["in_baseline"] = True
        return len(added)

    # ---- state
    def save(self, path):
        state = dict(config=dict(n=self.n, factor=self.factor, min_m=self.min_m), base=self.base, n_base=self.n_base,
                     labels=self.labels, counts={k: v for k, v in self.counts.items() if v},
                     active=sorted(self.active), window=list(self.win), new=self.new, seen=self.seen, n_seen=self.n_seen)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(state, f)

    @classmethod
    def load(cls, path, resolver=None):
        with open(path, encoding="utf-8") as f:
            st = json.load(f)
        a = cls(st["base"], st["n_base"], st["labels"], resolver, **st["config"])
        a.counts, a.active = st["counts"], set(st["active"])
        a.win = deque(st["window"])
        a.new = st["new"]
        a.seen, a.n_seen = st.get("seen", {}), st.get("n_seen", 0)
        return a