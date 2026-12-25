"""Rebuilds data/kev_ransomware_flag_history.csv from the git history of github.com/cisagov/kev-data.

For every CVE it records the first commit date it appears in the catalogue and the first commit date its
``knownRansomwareCampaignUse`` field reads "Known". The kev-data repository starts on 2025-01-27, so for entries
added before that date the history only says whether the flag was already set by then.

Usage: python tools/build_flag_history.py /path/to/kev-data-clone data/kev_ransomware_flag_history.csv
"""
from __future__ import annotations

import io
import subprocess
import sys

import pandas as pd


def main(repo: str, out: str) -> None:
    log = subprocess.run(["git", "-C", repo, "log", "--reverse", "--format=%H|%cI", "--",
                          "known_exploited_vulnerabilities.csv"], capture_output=True, text=True, check=True)
    first, known = {}, {}
    for line in log.stdout.split():
        sha, date = line.split("|")
        raw = subprocess.run(["git", "-C", repo, "show", f"{sha}:known_exploited_vulnerabilities.csv"],
                             capture_output=True, check=True).stdout
        df = pd.read_csv(io.BytesIO(raw), usecols=["cveID", "knownRansomwareCampaignUse"])
        for cve, flag in zip(df.cveID, df.knownRansomwareCampaignUse):
            first.setdefault(cve, date[:10])
            if flag == "Known":
                known.setdefault(cve, date[:10])
    res = pd.DataFrame({"first_seen": pd.Series(first)}).join(pd.Series(known, name="ransomware_known_since"))
    res.index.name = "cveID"
    res.sort_index().to_csv(out)
    print(f"{len(res)} CVEs, {res.ransomware_known_since.notna().sum()} with a ransomware flag")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
