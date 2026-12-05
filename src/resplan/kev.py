"""CISA Known Exploited Vulnerabilities (KEV) catalogue: every vulnerability CISA has seen exploited in the wild,
with the date it was added and the remediation due date for US federal agencies (BOD 22-01 / 26-04).
Source: https://github.com/cisagov/kev-data (public domain, US government work)."""
from __future__ import annotations

import io
import urllib.request
from typing import Optional

import pandas as pd

URL = "https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.csv"


def load(path: Optional[str] = None) -> pd.DataFrame:
    raw = open(path, "rb").read() if path else urllib.request.urlopen(URL, timeout=120).read()
    d = pd.read_csv(io.BytesIO(raw))
    d["dateAdded"] = pd.to_datetime(d["dateAdded"])
    d["dueDate"] = pd.to_datetime(d["dueDate"])
    d["ransomware"] = d["knownRansomwareCampaignUse"].eq("Known")
    return d.sort_values(["dateAdded", "cveID"]).reset_index(drop=True)
