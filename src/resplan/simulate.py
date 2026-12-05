"""A remediation team works through KEV entries as they are published. Each week it can fix `capacity` entries;
a policy decides which pending entries come first. Entries arrive on their real `dateAdded`.

Policies
  fifo        oldest first (date added)
  due-date    earliest CISA due date first (earliest-deadline-first)
  ransomware  entries with known ransomware use first, then earliest due date
  vendor      the vendor with the most pending entries first (patch batches), oldest first within it
  random      random order (seeded), as a floor
"""
from __future__ import annotations

from typing import Dict, List

import numpy as np
import pandas as pd

POLICIES = ("fifo", "due-date", "ransomware", "vendor", "random")


def _order(pending: pd.DataFrame, policy: str, rng: np.random.Generator) -> pd.Index:
    if policy == "fifo":
        return pending.sort_values(["dateAdded", "cveID"]).index
    if policy == "due-date":
        return pending.sort_values(["dueDate", "dateAdded", "cveID"]).index
    if policy == "ransomware":
        return pending.sort_values(["ransomware", "dueDate", "dateAdded"], ascending=[False, True, True]).index
    if policy == "vendor":
        size = pending.groupby("vendorProject")["cveID"].transform("size")
        return pending.assign(_n=size).sort_values(["_n", "vendorProject", "dateAdded"], ascending=[False, True, True]).index
    if policy == "random":
        return pending.index[rng.permutation(len(pending))]
    raise ValueError(policy)


def simulate(kev: pd.DataFrame, policy: str, capacity: int, start: str, end: str, seed: int = 0) -> pd.DataFrame:
    """Return the entries added in [start, end] with the date each was fixed (NaT if still pending at end)."""
    d = kev[(kev.dateAdded >= start) & (kev.dateAdded <= end)].copy()
    d["fixed"] = pd.NaT
    rng = np.random.default_rng(seed)
    weeks = pd.date_range(pd.Timestamp(start), pd.Timestamp(end) + pd.Timedelta(days=7), freq="7D")
    for wk in weeks[1:]:
        pending = d[(d.dateAdded < wk) & d.fixed.isna()]
        if pending.empty:
            continue
        take = _order(pending, policy, rng)[:capacity]
        d.loc[take, "fixed"] = wk
    return d


def score(d: pd.DataFrame, end: str) -> Dict[str, float]:
    end_ts = pd.Timestamp(end)
    due_by_end = d[d.dueDate <= end_ts]                       # entries whose deadline falls inside the window
    on_time = (due_by_end.fixed.notna() & (due_by_end.fixed <= due_by_end.dueDate))
    late_days = (due_by_end.fixed.fillna(end_ts) - due_by_end.dueDate).dt.days.clip(lower=0)
    rw = due_by_end.ransomware
    return {"entries": int(len(d)), "on_time": float(on_time.mean()),
            "on_time_ransomware": float(on_time[rw].mean()) if rw.any() else float("nan"),
            "median_days_late_if_late": float(late_days[~on_time].median()) if (~on_time).any() else 0.0,
            "overdue_days_total": float(late_days.sum()), "pending_at_end": int(d.fixed.isna().sum())}
