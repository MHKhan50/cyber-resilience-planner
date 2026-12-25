"""Runs every policy at several capacities on two windows and writes results/ and figures/.

* full window (2022-01-01 to the latest entry): all policies, with and without surge capacity
* flag-timing window (2025-01-28 onwards, where the kev-data git history shows when each ransomware flag appeared):
  the oracle ransomware policy against the one that only uses flags already published
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd

from .kev import HISTORY_START
from .simulate import POLICIES, score, simulate

START = "2022-01-01"
FACTORS = (0.8, 1.0, 1.25, 1.5)
BLUE, YELLOW, RED, GREEN = "#1f4e9c", "#e8b100", "#c8102e", "#7bc96f"


def flag_timing(kev: pd.DataFrame) -> Dict:
    new = kev[(kev.dateAdded >= HISTORY_START) & kev.ransomware]
    lag = (new.rw_known_since - new.dateAdded).dt.days
    due_gap = (new.dueDate - new.dateAdded).dt.days
    flagged_after_due = int((new.rw_known_since > new.dueDate).sum())
    return {
        "entries_added_since_history_start": int((kev.dateAdded >= HISTORY_START).sum()),
        "ransomware_flagged": int(len(new)),
        "flagged_within_1_day": int((lag <= 1).sum()),
        "flagged_later": int((lag > 1).sum()),
        "flagged_after_due_date": flagged_after_due,
        "not_yet_in_history": int(new.rw_known_since.isna().sum()),
        "median_lag_days_if_later": float(lag[lag > 1].median()) if (lag > 1).any() else 0.0,
        "median_due_window_days": float(due_gap.median()),
    }


def due_windows(kev: pd.DataFrame, end: str) -> Dict:
    out = {}
    for name, lo, hi in (("2022-01-01 to 2025-01-27", START, "2025-01-27"), (f"2025-01-28 to {end}", "2025-01-28", end)):
        w = kev[(kev.dateAdded >= lo) & (kev.dateAdded <= hi)]
        g = (w.dueDate - w.dateAdded).dt.days
        out[name] = {"entries": int(len(w)), "median_days": float(g.median()),
                     "share_under_7_days": float((g < 7).mean()), "share_3_days_or_less": float((g <= 3).mean())}
    return out


def sweep(kev: pd.DataFrame, start: str, end: str, policies, surge: float = 1.0, seeds: int = 20,
          cycle_days: int = 1) -> List[Dict]:
    window = kev[(kev.dateAdded >= start) & (kev.dateAdded <= end)]
    rate = len(window) / ((pd.Timestamp(end) - pd.Timestamp(start)).days / 7)
    rows = []
    for f in FACTORS:
        cap = max(1, round(rate * f))
        for p in policies:
            runs = [score(simulate(kev, p, cap, start, end, s, surge=surge, cycle_days=cycle_days), end)
                    for s in (range(seeds) if p == "random" else [0])]
            m = {k: float(np.nanmean([r[k] for r in runs])) for k in runs[0]}
            rows.append({"capacity_factor": f, "capacity_per_week": cap, "policy": p, "surge": surge,
                         "cycle_days": cycle_days, **m})
    return rows


def run(kev: pd.DataFrame, out: str, figures: str = "figures", revision: str = "") -> Dict:
    o = Path(out)
    o.mkdir(parents=True, exist_ok=True)
    end = str(kev.dateAdded.max().date())
    window = kev[(kev.dateAdded >= START) & (kev.dateAdded <= end)]
    rate = len(window) / ((pd.Timestamp(end) - pd.Timestamp(START)).days / 7)
    full = sweep(kev, START, end, POLICIES)
    surge = sweep(kev, START, end, ("fifo", "edf-feasible", "vendor"), surge=1.5)
    weekly = sweep(kev, START, end, ("fifo", "edf-feasible", "vendor"), cycle_days=7)
    hist = sweep(kev, str(HISTORY_START.date()), end, ("fifo", "edf-feasible", "ransomware", "ransomware-known"))
    hist_weekly = sweep(kev, str(HISTORY_START.date()), end, ("fifo", "edf-feasible", "vendor"), cycle_days=7)
    hist_daily = sweep(kev, str(HISTORY_START.date()), end, ("vendor",))
    res = {
        "kev_revision": revision, "window": [START, end], "entries": int(len(window)),
        "ransomware_share": float(window.ransomware.mean()), "arrivals_per_week": rate,
        "flag_timing": flag_timing(kev), "results": full, "surge_results": surge, "weekly_cycle_results": weekly,
        "due_window_days": due_windows(kev, end),
        "flag_window": [str(HISTORY_START.date()), end], "flag_window_results": hist,
        "flag_window_weekly_results": hist_weekly, "flag_window_vendor_daily": hist_daily,
    }
    (o / "summary.json").write_text(json.dumps(res, indent=1))
    pd.DataFrame(full + surge).to_csv(o / "policies.csv", index=False)
    pd.DataFrame(hist).to_csv(o / "flag_window.csv", index=False)
    (o / "summary.md").write_text(markdown(res))
    charts(res, Path(figures))
    return res


def _table(rows: List[Dict], cols) -> List[str]:
    L = ["| Capacity | per week | Policy | on time | ransomware-linked on time | others on time | median days late | 90th pct days late |",
         "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['capacity_factor']}x | {r['capacity_per_week']} | {r['policy']} | {r['on_time']*100:.1f}% | "
                 f"{r['on_time_ransomware']*100:.1f}% | {r['on_time_other']*100:.1f}% | "
                 f"{r['median_days_late_if_late']:.0f} | {r['p90_days_late']:.0f} |")
    return L


def markdown(res: Dict) -> str:
    ft = res["flag_timing"]
    L = [f"KEV entries added {res['window'][0]} to {res['window'][1]}: {res['entries']} "
         f"({res['ransomware_share']*100:.1f}% with known ransomware use now); {res['arrivals_per_week']:.2f} per week.",
         "", "## All policies, daily triage, constant capacity", ""]
    L += _table(res["results"], None)
    L += ["", "## Surge capacity (x1.5 when the backlog exceeds two weeks of work)", ""]
    L += _table(res["surge_results"], None)
    L += ["", "## Weekly patch window instead of daily triage (constant capacity)", ""]
    L += _table(res["weekly_cycle_results"], None)
    L += ["", "## 2025 onwards: weekly patch window", ""]
    L += _table(res["flag_window_weekly_results"] + res["flag_window_vendor_daily"], None)
    L += ["", "## CISA due windows", "", "| Added | entries | median days to due | under 7 days | 3 days or less |",
          "|---|---|---|---|---|"]
    for k, v in res["due_window_days"].items():
        L.append(f"| {k} | {v['entries']} | {v['median_days']:.0f} | {v['share_under_7_days']*100:.1f}% | "
                 f"{v['share_3_days_or_less']*100:.1f}% |")
    L += ["", f"## Ransomware flag timing ({res['flag_window'][0]} onwards)", "",
          f"- ransomware-flagged entries added in this window: {ft['ransomware_flagged']}",
          f"- flag present within a day of the entry being added: {ft['flagged_within_1_day']}",
          f"- flag added later: {ft['flagged_later']} (median {ft['median_lag_days_if_later']:.0f} days later); "
          f"after the entry's due date: {ft['flagged_after_due_date']}",
          f"- median due window: {ft['median_due_window_days']:.0f} days", ""]
    L += _table(res["flag_window_results"], None)
    return "\n".join(L) + "\n"


def charts(res: Dict, out: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(res["results"])
    style = {"fifo": (YELLOW, "-"), "due-date": (BLUE, "--"), "edf-feasible": (BLUE, "-"),
             "ransomware": (RED, "-"), "vendor": (GREEN, "-"), "random": ("#888888", ":")}
    fig, ax = plt.subplots(figsize=(6.4, 4))
    for p, (c, ls) in style.items():
        s = df[df.policy == p].sort_values("capacity_factor")
        ax.plot(s.capacity_factor, s.on_time * 100, color=c, ls=ls, marker="o", lw=2, label=p)
    ax.set_xticks(FACTORS, [f"{f}x" for f in FACTORS])
    ax.set_xlabel("weekly fixing capacity relative to the average arrival rate")
    ax.set_ylabel("KEV entries fixed by the CISA due date (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=8, ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "on_time_by_policy.png", dpi=160)
    plt.close(fig)

    h = pd.DataFrame(res["flag_window_results"])
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    for ax, col, title in zip(axes, ("on_time_ransomware", "on_time"),
                              ("ransomware-linked entries", "all entries")):
        for p, c, ls in (("ransomware", RED, "-"), ("ransomware-known", RED, "--"), ("edf-feasible", BLUE, "-"),
                         ("fifo", YELLOW, "-")):
            s = h[h.policy == p].sort_values("capacity_factor")
            ax.plot(s.capacity_factor, s[col] * 100, color=c, ls=ls, marker="o", lw=2,
                    label={"ransomware": "ransomware (current flag, oracle)",
                           "ransomware-known": "ransomware (flag as published)"}.get(p, p))
        ax.set_title(title, fontsize=10)
        ax.set_xticks(FACTORS, [f"{f}x" for f in FACTORS])
        ax.set_xlabel("capacity")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("fixed by due date (%)")
    axes[0].set_ylim(0, 100)
    axes[1].legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(out / "ransomware_flag_timing.png", dpi=160)
    plt.close(fig)

    daily25 = pd.DataFrame(res["flag_window_results"] + res["flag_window_vendor_daily"])
    weekly25 = pd.DataFrame(res["flag_window_weekly_results"])
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for p, c in (("fifo", YELLOW), ("edf-feasible", BLUE), ("vendor", GREEN)):
        a = daily25[daily25.policy == p].sort_values("capacity_factor")
        b = weekly25[weekly25.policy == p].sort_values("capacity_factor")
        ax.plot(a.capacity_factor, a.on_time * 100, color=c, ls="-", marker="o", lw=2, label=p)
        ax.plot(b.capacity_factor, b.on_time * 100, color=c, ls="--", marker="o", lw=1.5)
    ax.plot([], [], color="#555555", ls="-", label="daily triage")
    ax.plot([], [], color="#555555", ls="--", label="weekly patch window")
    ax.set_title(f"entries added {res['flag_window'][0]} onwards", fontsize=10)
    ax.set_xticks(FACTORS, [f"{f}x" for f in FACTORS])
    ax.set_xlabel("weekly fixing capacity relative to the average arrival rate")
    ax.set_ylabel("fixed by due date (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "daily_vs_weekly.png", dpi=160)
    plt.close(fig)

    s = pd.DataFrame(res["surge_results"])
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for p, c in (("fifo", YELLOW), ("edf-feasible", BLUE), ("vendor", GREEN)):
        a = df[df.policy == p].sort_values("capacity_factor")
        b = s[s.policy == p].sort_values("capacity_factor")
        ax.plot(a.capacity_factor, a.on_time * 100, color=c, ls="--", marker="o", lw=1.5)
        ax.plot(b.capacity_factor, b.on_time * 100, color=c, ls="-", marker="o", lw=2, label=p)
    ax.plot([], [], color="#555555", ls="--", label="constant capacity")
    ax.plot([], [], color="#555555", ls="-", label="with surge")
    ax.set_xticks(FACTORS, [f"{f}x" for f in FACTORS])
    ax.set_xlabel("base weekly capacity relative to the average arrival rate")
    ax.set_ylabel("fixed by due date (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "surge_capacity.png", dpi=160)
    plt.close(fig)
