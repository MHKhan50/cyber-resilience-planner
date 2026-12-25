from __future__ import annotations

import argparse

from . import __version__
from .experiment import run
from .kev import load


def main(argv=None):
    ap = argparse.ArgumentParser(prog="resplan", description="Patch-queue policies on the CISA KEV catalogue")
    ap.add_argument("--kev", default=None, help="local known_exploited_vulnerabilities.csv (default: download)")
    ap.add_argument("--history", default=None, help="ransomware flag history CSV (default: the one in data/)")
    ap.add_argument("--revision", default="", help="kev-data commit, recorded in the results")
    ap.add_argument("--out", default="results")
    ap.add_argument("--figures", default="figures")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    run(load(a.kev, a.history), a.out, a.figures, a.revision)
    print(open(f"{a.out}/summary.md").read())


if __name__ == "__main__":
    main()
