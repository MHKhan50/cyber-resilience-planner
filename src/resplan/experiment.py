from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

import pandas as pd

from .simulate import POLICIES, score, simulate

START, END = "2022-01-01", None
FACTORS = (0.8, 1.0, 1.25, 1.5)
COLORS = {"fifo": "#E3A800", "due-date": "#1F4E9C", "ransomware": "#C8102E", "vendor": "#5FA65A"}


def run(kev: pd.DataFrame, out: str, revision: str = "") -> Dict:
    o = Path(out); o.mkdir(parents=True, exist_ok=True)
    end = str(kev.dateAdded.max().date())
    window = kev[(kev.dateAdded >= START) & (kev.dateAdded <= end)]
    weeks = (pd.Timestamp(end) - pd.Timestamp(START)).days / 7
    rate = len(window) / weeks
    rows = []
    for f in FACTORS:
        cap = max(1, round(rate * f))
        for p in POLICIES:
            runs = [score(simulate(kev, p, cap, START, end, s), end) for s in (range(20) if p == "random" else [0])]
            m = {k: float(pd.Series([r[k] for r in runs]).mean()) for k in runs[0]}
            rows.append({"capacity_factor": f, "capacity_per_week": cap, "policy": p, **m})
    res = {"kev_revision": revision, "window": [START, end], "entries": int(len(window)),
           "ransomware_share": float(window.ransomware.mean()), "arrivals_per_week": rate, "results": rows}
    (o / "summary.json").write_text(json.dumps(res, indent=1))
    df = pd.DataFrame(rows)
    df.to_csv(o / "policies.csv", index=False)
    (o / "summary.md").write_text(markdown(res, df))
    chart(df, str(o / "on_time.svg"))
    return res


def markdown(res: Dict, df: pd.DataFrame) -> str:
    L = [f"KEV entries added {res['window'][0]} to {res['window'][1]}: {res['entries']} "
         f"({res['ransomware_share']*100:.1f}% with known ransomware use); {res['arrivals_per_week']:.2f} per week.", "",
         "| Capacity (x arrival rate) | per week | Policy | on time | on time, ransomware-linked | median days late (late ones) | pending at end |",
         "|---|---|---|---|---|---|---|"]
    for r in df.itertuples():
        L.append(f"| {r.capacity_factor} | {r.capacity_per_week} | {r.policy} | {r.on_time*100:.1f}% | "
                 f"{r.on_time_ransomware*100:.1f}% | {r.median_days_late_if_late:.0f} | {r.pending_at_end:.0f} |")
    return "\n".join(L) + "\n"


def chart(df: pd.DataFrame, path: str) -> None:
    facs = sorted(df.capacity_factor.unique())
    W, H, L, R, T, B = 760, 400, 70, 130, 60, 60
    X = lambda i: L + i * (W - L - R) / (len(facs) - 1)
    Y = lambda v: T + (1 - v) * (H - T - B)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="white"/>',
         f'<text x="{L}" y="26" font-size="15" font-weight="bold" fill="#1a1a1a">Share of KEV entries fixed by CISA\'s due date</text>',
         f'<text x="{L}" y="44" fill="#666">weekly fixing capacity relative to the average arrival rate; random order = dashed</text>']
    for v in (0, .25, .5, .75, 1):
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#e5e5e5"/><text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end" fill="#666">{int(v*100)}%</text>')
    for i, f in enumerate(facs):
        o.append(f'<text x="{X(i):.1f}" y="{H-B+20}" text-anchor="middle" fill="#333">{f}x</text>')
    rnd = [df[(df.policy == "random") & (df.capacity_factor == f)].on_time.iloc[0] for f in facs]
    o.append(f'<polyline points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(rnd))}" fill="none" stroke="#777" stroke-width="1.5" stroke-dasharray="5 4"/>')
    ends = []
    for p, c in COLORS.items():
        vals = [df[(df.policy == p) & (df.capacity_factor == f)].on_time.iloc[0] for f in facs]
        pts = [(X(i), Y(v)) for i, v in enumerate(vals)]
        o.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{c}" stroke-width="2"/>')
        o += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{c}" stroke="white" stroke-width="2"/>' for x, y in pts]
        ends.append([pts[-1][1] + 4, pts[-1][0] + 10, p])
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 15)
    o += [f'<text x="{x:.1f}" y="{y:.1f}" fill="#1a1a1a">{p}</text>' for y, x, p in ends]
    o.append("</svg>")
    Path(path).write_text("\n".join(o))
