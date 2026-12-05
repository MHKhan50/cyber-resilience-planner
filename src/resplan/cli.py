from __future__ import annotations

import argparse
import subprocess

from .experiment import run
from .kev import load


def main(argv=None):
    ap = argparse.ArgumentParser(description="Patch-queue policies on the CISA KEV catalogue")
    ap.add_argument("--kev", default=None, help="local known_exploited_vulnerabilities.csv (default: download)")
    ap.add_argument("--revision", default="", help="kev-data commit, recorded in the results")
    ap.add_argument("--out", default="results")
    a = ap.parse_args(argv)
    run(load(a.kev), a.out, a.revision)
    print(open(f"{a.out}/summary.md").read())


if __name__ == "__main__":
    main()
