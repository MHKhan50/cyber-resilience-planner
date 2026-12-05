import pandas as pd

from resplan.simulate import POLICIES, score, simulate


def kev():
    rows = []
    for i in range(30):
        added = pd.Timestamp("2024-01-01") + pd.Timedelta(days=7 * (i // 3))
        rows.append({"cveID": f"CVE-{i}", "vendorProject": "A" if i % 2 else "B", "dateAdded": added,
                     "dueDate": added + pd.Timedelta(days=21), "ransomware": i % 5 == 0})
    return pd.DataFrame(rows)


def test_enough_capacity_fixes_everything_on_time():
    for p in POLICIES:
        s = score(simulate(kev(), p, 3, "2024-01-01", "2024-03-30"), "2024-03-30")
        assert s["on_time"] == 1.0 and s["pending_at_end"] == 0


def test_ransomware_first_protects_ransomware_entries():
    s_rw = score(simulate(kev(), "ransomware", 1, "2024-01-01", "2024-03-30"), "2024-03-30")
    s_fifo = score(simulate(kev(), "fifo", 1, "2024-01-01", "2024-03-30"), "2024-03-30")
    assert s_rw["on_time_ransomware"] >= s_fifo["on_time_ransomware"]
