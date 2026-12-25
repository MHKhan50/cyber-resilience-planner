# Cyber Resilience Planner: Patch-Queue Policies on the Real CISA KEV Stream

[![CI](https://github.com/MHKhan50/cyber-resilience-planner/actions/workflows/ci.yml/badge.svg)](https://github.com/MHKhan50/cyber-resilience-planner/actions/workflows/ci.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25128668.svg)](https://doi.org/10.5281/zenodo.25128668)

**A security team can only fix so many vulnerabilities a week. If you replay the real stream of CISA's Known
Exploited Vulnerabilities (KEV), which ordering rule meets the most remediation deadlines? What happens when the
team falls behind? And how much of a "ransomware first" policy's advantage is real, once you only use what the team
knew at the time?**

Version `0.2.0` · Python 3.10+ · numpy, pandas, matplotlib · about 7 minutes on a laptop

## Key findings

1. **Skipping entries that are already late beats every other rule.** Earliest-deadline-first (EDF) restricted to
   entries that can still be fixed on time meets 69% of deadlines at 0.8 times average capacity.
   - Plain EDF meets 3.0% at the same capacity, and first-in-first-out (fifo) meets 3.5%.
   - Plain EDF fails because of the domino effect: it keeps working on entries that are already late, so the next
     ones go late too.
   - The price is a long tail. Entries that do go late wait much longer, so this rule needs a separate clean-up
     queue.
2. **The "ransomware first" advantage was mostly hindsight.** The kev-data git history (from 28 January 2025) shows
   when each ransomware flag actually appeared.
   - Of 56 ransomware-linked entries added since then, only 13 were flagged on the day they were added.
   - 36 were flagged after their own due date.
   - Using the current flag, the ransomware-first policy fixes 96% of ransomware-linked entries on time at 0.8x
     capacity.
   - Using only flags that had been published at the time, it fixes 59%.
   - EDF over feasible entries reaches 89% without using the flag at all.
3. **Since 2025, a weekly patch window caps the team at about two thirds of deadlines.**
   - 39% of entries added since 28 January 2025 had a due date three days or less after they were added. Before
     2025, 1% did.
   - With a weekly window, no policy gets above 67% for these entries, however much capacity the team has.
   - With daily triage and the same capacity, edf-feasible reaches 93% at 1.5x.
4. **Surge capacity helps the simple rules most.** Adding 50% capacity in weeks where the backlog exceeds two weeks of
   work lifts fifo from 3.5% to 40.8% of deadlines met at 0.8x capacity. fifo with surge is still well below
   edf-feasible without it (69.0%).

## Data

The **CISA KEV catalogue** ([github.com/cisagov/kev-data](https://github.com/cisagov/kev-data), US government work,
public domain) lists every vulnerability CISA has confirmed as exploited in the wild. For each one it gives:
- the date it was added
- the federal remediation due date
- whether it is known to be used in ransomware campaigns

This study uses kev-data commit `2907ab2`: 1,556 entries added from 1 January 2022 to 23 December 2026, 18.1% of them
ransomware-linked now. That is 5.99 entries a week on average, but arrivals are bursty: 95 entries were added on
3 March 2022 alone.

**Ransomware flag history.** `data/kev_ransomware_flag_history.csv` records two dates for each entry:
- the first commit in which it appears
- the first commit in which its ransomware flag reads "Known"

It is built from all 354 commits to the catalogue file by `tools/build_flag_history.py`. The repository's history
starts on 27 January 2025, so for older entries the flag is taken as known on the day they were added. That is the
most generous assumption, and the reason the clean comparison uses the 2025 onwards window only.

## Simulation

Entries arrive on their real date. The team gets `capacity` fixes a week:
- in daily triage, the capacity is spread over every day, with fractions carried forward
- in a weekly patch window, all of it is used once a week

A policy decides which pending entries come first:

| Policy | Order |
|---|---|
| fifo | oldest first |
| due-date | earliest CISA due date first (EDF) |
| edf-feasible | EDF over entries whose due date has not passed; late entries go last |
| ransomware | ransomware-linked first, then earliest due date, using the **current** flag (an oracle) |
| ransomware-known | the same, but a flag counts only from the day it appeared in the catalogue |
| vendor | the vendor with the most pending entries first, which mimics patch batches |
| random | random order (mean of 20 seeds), as a floor |

Capacity is set at 0.8, 1.0, 1.25 and 1.5 times the average arrival rate. An entry is **on time** if it is fixed by
its CISA due date.

## Results

![On time by policy](figures/on_time_by_policy.png)

**Daily triage, share of entries fixed by the due date (2022–2026)**

| Capacity | fifo | due-date | edf-feasible | ransomware (oracle) | ransomware-known | vendor | random |
|---|---|---|---|---|---|---|---|
| 0.8x (5/week) | 3.5% | 3.0% | **69.0%** | 16.5% | 14.3% | 19.6% | 8.3% |
| 1.0x (6/week) | 30.4% | 31.0% | **74.7%** | 40.8% | 40.5% | 44.0% | 37.2% |
| 1.25x (7/week) | 42.7% | 44.4% | **77.8%** | 52.9% | 53.3% | 54.2% | 49.7% |
| 1.5x (9/week) | 60.4% | 61.8% | **81.6%** | 68.7% | 68.8% | 65.2% | 65.7% |

EDF over feasible entries pays for its deadlines in the tail. At 1.0x capacity, the late entries it leaves behind
have a median of 394 days late, against 140 for fifo (full tables in `results/summary.md`). In practice it should run
next to a small fixed effort that clears the oldest late entries.

### Hindsight in the ransomware flag (2025 onwards)

![Ransomware flag timing](figures/ransomware_flag_timing.png)

| Capacity | ransomware-linked on time: oracle flag | flag as published | edf-feasible | fifo |
|---|---|---|---|---|
| 0.8x | 96.4% | **58.9%** | 89.3% | 32.1% |
| 1.0x | 98.2% | **82.1%** | 98.2% | 66.1% |
| 1.25x | 100.0% | 98.2% | 100.0% | 87.5% |
| 1.5x | 100.0% | 100.0% | 100.0% | 92.9% |

The gap matters exactly when the team is overloaded: at 0.8x capacity, hindsight adds 37 points. Treat any published
"prioritise by ransomware use" result that uses today's flag on past entries as an upper bound.

### Daily triage against a weekly patch window

![Daily against weekly](figures/daily_vs_weekly.png)

| Added | median days to due | due in under 7 days |
|---|---|---|
| 2022-01-01 to 2025-01-27 | 21 | 1.0% |
| 2025-01-28 to 2026-12-23 | 14 | 39.0% |

Share of entries added from 28 January 2025 that were fixed by the due date:

| Capacity | fifo: daily / weekly | edf-feasible: daily / weekly | vendor: daily / weekly |
|---|---|---|---|
| 0.8x | 33.2% / 27.9% | 74.6% / 63.1% | 51.3% / 45.7% |
| 1.0x | 58.1% / 53.3% | 83.1% / 66.3% | 67.3% / 55.5% |
| 1.25x | 70.4% / 61.5% | 90.7% / 66.6% | 82.1% / 64.6% |
| 1.5x | 78.4% / 64.1% | 93.4% / 66.6% | 86.4% / 65.8% |

A team that patches once a week should expect to miss the three-day deadlines, whatever it prioritises.

### Surge capacity

![Surge capacity](figures/surge_capacity.png)

## Limitations

- Every entry is assumed to apply to the organisation and to cost one unit of effort. Real teams have different
  assets, and fixes differ in effort.
- The flag history covers only entries added from 28 January 2025 (615 entries, 56 ransomware-linked), so the
  hindsight estimate rests on a small set.
- Federal due dates are used as the target for every team. Other organisations set their own.
- The policies are rules, not learned models. A learned risk score (for example EPSS) is a natural next comparison.

## Run

```bash
pip install -e ".[dev]"
pytest -q
resplan --out results --figures figures                                     # downloads the current catalogue
resplan --kev known_exploited_vulnerabilities.csv --revision <commit>       # a pinned local copy
python tools/build_flag_history.py /path/to/kev-data data/kev_ransomware_flag_history.csv   # refresh flag history
```

## Project layout

```
src/resplan/
  kev.py          catalogue loader and ransomware flag history
  simulate.py     daily or weekly queue simulation, 7 policies, surge capacity, scoring
  experiment.py   capacity sweeps, flag-timing analysis, tables and figures
  cli.py          the `resplan` command
data/             ransomware flag history built from the kev-data git log
tools/            script that rebuilds the flag history
tests/            11 tests: capacity limits, no fix before arrival, flag timing, EDF overload, surge, daily vs weekly
```

## Changelog

- **0.2.0:**
  - added the edf-feasible policy
  - ransomware flag timing from the kev-data git history, with a ransomware-known policy
  - daily triage against a weekly patch window
  - surge capacity
  - per-group and 90th-percentile lateness
  - matplotlib figures, 11 tests, catalogue updated to 23 December 2026
- **0.1.0:** five policies on a weekly cycle, 2022 to 4 December 2026.

## Licence and citation

Code: MIT. See `CITATION.cff`. KEV data and the derived flag history: CISA, public domain.

## Authors

**Muzammal Hussain**

Software engineer, data scientist and AI researcher based in Glasgow, United Kingdom (ORCID: [0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)).
