"""A remediation team works through KEV entries as they are published. Each week it can fix ``capacity`` entries;
a policy decides which pending entries come first. Entries arrive on their real ``dateAdded``.

Policies
  fifo              oldest first (date added)
  due-date          earliest CISA due date first (earliest-deadline-first, EDF)
  edf-feasible      EDF over entries that can still be fixed on time; entries already past due go last
  ransomware        known ransomware use first, then earliest due date, using the catalogue's CURRENT flag
                    (an oracle: some flags were set weeks after the entry was added)
  ransomware-known  the same, but a flag counts only from the date it actually appeared in the catalogue
  vendor            the vendor with the most pending entries first (patch batches), oldest first within it
  random            random order (seeded), as a floor

Cycle: ``cycle_days=1`` is daily triage, ``cycle_days=7`` a weekly patch window.

Surge: with ``surge > 1``, capacity is multiplied by ``surge`` in any week where the backlog exceeds ``surge_after``
weeks of normal capacity, as a team that brings in extra hands during bursts.
"""
from __future__ import annotations

from typing import Dict

import numpy as np
import pandas as pd

POLICIES = ("fifo", "due-date", "edf-feasible", "ransomware", "ransomware-known", "vendor", "random")


def _order(pending: pd.DataFrame, policy: str, week: pd.Timestamp, rng: np.random.Generator) -> pd.Index:
    if policy == "fifo":
        return pending.sort_values(["dateAdded", "cveID"]).index
    if policy == "due-date":
        return pending.sort_values(["dueDate", "dateAdded", "cveID"]).index
    if policy == "edf-feasible":
        late = pending["dueDate"] < week
        return pending.assign(_late=late).sort_values(["_late", "dueDate", "dateAdded", "cveID"]).index
    if policy in ("ransomware", "ransomware-known"):
        flag = pending["ransomware"] if policy == "ransomware" else pending["rw_known_since"].le(week)
        return (pending.assign(_rw=flag)
                .sort_values(["_rw", "dueDate", "dateAdded", "cveID"], ascending=[False, True, True, True]).index)
    if policy == "vendor":
        size = pending.groupby("vendorProject")["cveID"].transform("size")
        return (pending.assign(_n=size)
                .sort_values(["_n", "vendorProject", "dateAdded", "cveID"], ascending=[False, True, True, True]).index)
    if policy == "random":
        return pending.index[rng.permutation(len(pending))]
    raise ValueError(f"unknown policy: {policy}")


def simulate(kev: pd.DataFrame, policy: str, capacity: int, start: str, end: str, seed: int = 0,
             surge: float = 1.0, surge_after: float = 2.0, cycle_days: int = 1) -> pd.DataFrame:
    """Return the entries added in [start, end] with the date each was fixed (NaT if still pending at end).

    ``capacity`` is fixes per week. The team works in cycles of ``cycle_days`` days (1 = daily triage, 7 = a weekly
    patch window); each cycle it gets ``capacity * cycle_days / 7`` fixes, with fractions carried to the next cycle.
    An entry can be fixed in the first cycle that ends after the day it was added.
    """
    if capacity < 1:
        raise ValueError("capacity must be at least 1")
    d = kev[(kev.dateAdded >= start) & (kev.dateAdded <= end)].copy()
    if "rw_known_since" not in d:
        d["rw_known_since"] = d["dateAdded"].where(d["ransomware"])
    d["fixed"] = pd.NaT
    d["surge_week"] = False
    rng = np.random.default_rng(seed)
    if cycle_days < 1:
        raise ValueError("cycle_days must be at least 1")
    ticks = pd.date_range(pd.Timestamp(start), pd.Timestamp(end) + pd.Timedelta(days=cycle_days),
                          freq=f"{cycle_days}D")
    per_cycle, budget = capacity * cycle_days / 7, 0.0
    for wk in ticks[1:]:
        budget += per_cycle
        pending = d[(d.dateAdded < wk) & d.fixed.isna()]
        if pending.empty:
            budget = min(budget, per_cycle)  # idle capacity is not banked
            continue
        boost = surge if surge > 1 and len(pending) > surge_after * capacity else 1.0
        n = int(budget * boost + 1e-9)
        if n == 0:
            continue
        budget -= n / boost
        take = _order(pending, policy, wk, rng)[:n]
        d.loc[take, "fixed"] = wk
        d.loc[take, "surge_week"] = boost > 1
    return d


def score(d: pd.DataFrame, end: str) -> Dict[str, float]:
    end_ts = pd.Timestamp(end)
    due = d[d.dueDate <= end_ts]  # entries whose deadline falls inside the window
    on_time = due.fixed.notna() & (due.fixed <= due.dueDate)
    late_days = (due.fixed.fillna(end_ts) - due.dueDate).dt.days.clip(lower=0)
    rw = due.ransomware
    return {
        "entries": int(len(d)),
        "on_time": float(on_time.mean()),
        "on_time_ransomware": float(on_time[rw].mean()) if rw.any() else float("nan"),
        "on_time_other": float(on_time[~rw].mean()) if (~rw).any() else float("nan"),
        "median_days_late_if_late": float(late_days[~on_time].median()) if (~on_time).any() else 0.0,
        "p90_days_late": float(late_days.quantile(0.9)),
        "overdue_days_total": float(late_days.sum()),
        "pending_at_end": int(d.fixed.isna().sum()),
        "surge_fixes": int(d.surge_week.sum()) if "surge_week" in d else 0,
    }
