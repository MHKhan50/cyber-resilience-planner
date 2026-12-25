"""CISA Known Exploited Vulnerabilities (KEV) catalogue: every vulnerability CISA has seen exploited in the wild,
with the date it was added and the remediation due date for US federal agencies (BOD 22-01).
Source: https://github.com/cisagov/kev-data (public domain, US government work)."""
from __future__ import annotations

import io
import urllib.request
from importlib import resources
from pathlib import Path
from typing import Optional

import pandas as pd

URL = "https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.csv"
# The kev-data git history begins on this date; ransomware-flag timing is only observable for later additions.
HISTORY_START = pd.Timestamp("2025-01-28")


def load(path: Optional[str] = None, history: Optional[str] = None) -> pd.DataFrame:
    raw = open(path, "rb").read() if path else urllib.request.urlopen(URL, timeout=120).read()
    d = pd.read_csv(io.BytesIO(raw))
    d["dateAdded"] = pd.to_datetime(d["dateAdded"])
    d["dueDate"] = pd.to_datetime(d["dueDate"])
    d["ransomware"] = d["knownRansomwareCampaignUse"].eq("Known")
    d = attach_flag_history(d, history)
    return d.sort_values(["dateAdded", "cveID"]).reset_index(drop=True)


def default_history_path() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "kev_ransomware_flag_history.csv"


def attach_flag_history(d: pd.DataFrame, history: Optional[str] = None) -> pd.DataFrame:
    """Adds ``rw_known_since``: the date the ransomware flag was first seen set (NaT if never).

    For entries added before the history starts, the flag date is unknown; if the flag was already set on the first
    snapshot, the entry's own ``dateAdded`` is used (the most generous assumption).
    """
    p = Path(history) if history else default_history_path()
    d = d.copy()
    if not p.exists():
        d["rw_known_since"] = d["dateAdded"].where(d["ransomware"])
        return d
    h = pd.read_csv(p, parse_dates=["first_seen", "ransomware_known_since"]).set_index("cveID")
    since = d["cveID"].map(h["ransomware_known_since"])
    before = d["dateAdded"] < HISTORY_START
    since = since.where(~(before & since.notna()), d["dateAdded"])
    # Flag set now but never seen in the history (set after the last snapshot): treat as not yet known.
    d["rw_known_since"] = since
    return d
