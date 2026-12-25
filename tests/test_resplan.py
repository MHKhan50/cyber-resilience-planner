import numpy as np
import pandas as pd
import pytest

from resplan.experiment import flag_timing
from resplan.kev import attach_flag_history
from resplan.simulate import POLICIES, score, simulate

S, E = "2024-01-01", "2024-03-30"


def kev(n=30, window=21):
    rows = []
    for i in range(n):
        added = pd.Timestamp(S) + pd.Timedelta(days=7 * (i // 3))
        rows.append({"cveID": f"CVE-{i:03d}", "vendorProject": "A" if i % 2 else "B", "dateAdded": added,
                     "dueDate": added + pd.Timedelta(days=window), "ransomware": i % 5 == 0})
    d = pd.DataFrame(rows)
    d["rw_known_since"] = d["dateAdded"].where(d["ransomware"])
    return d


@pytest.mark.parametrize("cycle", [1, 7])
def test_enough_capacity_fixes_everything_on_time(cycle):
    for p in POLICIES:
        s = score(simulate(kev(), p, 3, S, E, cycle_days=cycle), E)
        assert s["on_time"] == 1.0 and s["pending_at_end"] == 0, p


def test_capacity_is_respected_over_time():
    d = simulate(kev(), "fifo", 1, S, E)
    per_week = d.dropna(subset=["fixed"]).groupby(pd.Grouper(key="fixed", freq="7D")).size()
    assert per_week.max() <= 2  # 1 a week, with at most one carried fraction landing in the same week
    assert d.fixed.notna().sum() <= 13


def test_nothing_is_fixed_before_it_is_added():
    for p in POLICIES:
        d = simulate(kev(), p, 2, S, E).dropna(subset=["fixed"])
        assert (d.fixed > d.dateAdded).all()


def test_ransomware_first_protects_ransomware_entries():
    rw = score(simulate(kev(), "ransomware", 1, S, E), E)
    fifo = score(simulate(kev(), "fifo", 1, S, E), E)
    assert rw["on_time_ransomware"] > fifo["on_time_ransomware"]


def test_late_flags_are_not_used_by_the_realistic_policy():
    d = kev()
    d["rw_known_since"] = d["dateAdded"].where(d["ransomware"]) + pd.Timedelta(days=60)  # flags appear late
    oracle = score(simulate(d, "ransomware", 1, S, E), E)["on_time_ransomware"]
    known = score(simulate(d, "ransomware-known", 1, S, E), E)["on_time_ransomware"]
    fifo = score(simulate(d, "fifo", 1, S, E), E)["on_time_ransomware"]
    assert oracle > known and known == pytest.approx(fifo)


def test_edf_feasible_beats_edf_under_overload():
    d = kev(n=60)
    edf = score(simulate(d, "due-date", 1, S, E), E)["on_time"]
    feas = score(simulate(d, "edf-feasible", 1, S, E), E)["on_time"]
    assert feas > edf


def test_surge_adds_capacity_only_when_backlogged():
    base = simulate(kev(n=60), "fifo", 1, S, E)
    surged = simulate(kev(n=60), "fifo", 1, S, E, surge=2.0, surge_after=1.0)
    assert surged.fixed.notna().sum() > base.fixed.notna().sum()
    assert simulate(kev(), "fifo", 3, S, E, surge=2.0).surge_week.sum() == 0


def test_short_deadlines_need_daily_triage():
    d = kev(window=3)
    daily = score(simulate(d, "edf-feasible", 3, S, E, cycle_days=1), E)["on_time"]
    weekly = score(simulate(d, "edf-feasible", 3, S, E, cycle_days=7), E)["on_time"]
    assert daily > weekly


def test_bad_arguments():
    with pytest.raises(ValueError):
        simulate(kev(), "fifo", 0, S, E)
    with pytest.raises(ValueError):
        simulate(kev(), "no-such-policy", 1, S, E)


def test_flag_history_and_timing(tmp_path):
    d = kev().assign(dateAdded=lambda x: x.dateAdded + pd.Timedelta(days=500),
                     dueDate=lambda x: x.dueDate + pd.Timedelta(days=500))
    h = pd.DataFrame({"cveID": d.cveID, "first_seen": d.dateAdded,
                      "ransomware_known_since": (d.dateAdded + pd.Timedelta(days=30)).where(d.ransomware)})
    p = tmp_path / "h.csv"
    h.to_csv(p, index=False)
    out = attach_flag_history(d.drop(columns="rw_known_since"), str(p))
    assert (out.loc[out.ransomware, "rw_known_since"] - out.loc[out.ransomware, "dateAdded"]).dt.days.eq(30).all()
    ft = flag_timing(out)
    assert ft["ransomware_flagged"] == 6 and ft["flagged_later"] == 6 and ft["flagged_after_due_date"] == 6
    assert np.isclose(ft["median_lag_days_if_later"], 30)
