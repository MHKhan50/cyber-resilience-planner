# Cyber Resilience Planner

[![CI](https://github.com/MHKhan50/cyber-resilience-planner/actions/workflows/ci.yml/badge.svg)](https://github.com/MHKhan50/cyber-resilience-planner/actions/workflows/ci.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25128668.svg)](https://doi.org/10.5281/zenodo.25128668)

**A security team can only fix so many vulnerabilities a week. Replaying the real stream of CISA's Known Exploited
Vulnerabilities (KEV), which ordering rule meets the most remediation deadlines, and what happens when the team falls
behind?**

Version `0.1.0` · Python 3.9+ · numpy, pandas · seconds on a laptop

## Data
The **CISA KEV catalogue** ([github.com/cisagov/kev-data](https://github.com/cisagov/kev-data), US government work)
lists every vulnerability CISA has confirmed as exploited in the wild. For each one it gives:
- the date it was added;
- the federal remediation due date;
- whether it is known to be used in ransomware campaigns.

This study uses kev-data commit `3e9ea62`: 1,503 entries added from 1 January 2022 to 4 December 2026, 18.5% of them
ransomware-linked. That is 5.85 entries a week on average, but the arrivals are bursty: 95 entries were added on
3 March 2022 alone.

## Simulation
Entries arrive on their real date. Each week a team fixes `capacity` pending entries, chosen by a policy:

| Policy | Order |
|---|---|
| fifo | oldest first |
| due-date | earliest CISA due date first (earliest-deadline-first) |
| ransomware | ransomware-linked first, then earliest due date |
| vendor | the vendor with the most pending entries first, which mimics patch batches |
| random | random order (mean of 20 seeds), as a floor |

The capacity is set at 0.8, 1.0, 1.25 and 1.5 times the average arrival rate, which gives 5, 6, 7 and 9 fixes a week.
An entry is **on time** if it is fixed by its CISA due date.

## Results

![On time](results/on_time.svg)

| Capacity | fifo | due-date | ransomware | vendor | random |
|---|---|---|---|---|---|
| 0.8x (5/week) | 3.5% | 3.0% | 15.8% | **23.3%** | 8.5% |
| 1.0x (6/week) | 29.4% | 29.1% | 39.4% | **44.1%** | 36.8% |
| 1.25x (7/week) | 40.7% | 41.2% | 50.5% | **52.4%** | 48.0% |
| 1.5x (9/week) | 57.6% | 57.9% | **65.2%** | 61.8% | 62.7% |

The table shows the share of entries fixed by their due date. Ransomware-linked entries were on time for 83–96% under
the ransomware policy, against 6–53% under fifo (`results/summary.md`).

What this shows:
1. **Average capacity is not enough.** Even at 1.5 times the average arrival rate, no policy meets more than about
   two thirds of the deadlines. The bursts (dozens of entries on one day, against mostly 21-day deadlines) create
   backlogs that take months to clear. Planning for the average week is planning to be late.
2. **Earliest-deadline-first breaks down under overload.** At 0.8x capacity, due-date ordering meets only 3% of
   deadlines, worse than random order (8.5%). It keeps working on entries that are already late, so the next ones
   become late too. This is the classic domino effect of deadline scheduling in overload. Because most KEV due dates
   are 21 days after addition, due-date and fifo behave almost the same.
3. **Explicit triage pays.** Fixing ransomware-linked entries first protects most of them (83% even at 0.8x
   capacity), at the cost of other entries. Batching by vendor meets the most deadlines overall when capacity is
   tight, because clearing one vendor's backlog finishes many entries that arrived together.

## Limitations
- The ransomware flag is the catalogue's **current** value. Some entries were flagged after they were added, so the
  ransomware policy sees information a team would not have had at the time. Its advantage is therefore an upper bound.
- Every entry is assumed to apply to the organisation and to cost one unit of effort. Real teams have different
  assets, and fixes differ in effort.
- The capacity is constant. Real teams add effort during bursts.

## Run
```bash
python3 -m pytest -q
PYTHONPATH=src python3 -m resplan.cli --out results                       # downloads the current KEV catalogue
PYTHONPATH=src python3 -m resplan.cli --kev known_exploited_vulnerabilities.csv --revision <commit> --out results
```

## Licence and citation
Code: MIT. See `CITATION.cff`. KEV data: CISA, public domain.

## Authors

**Muzammal Hussain**

Software engineer, data scientist and AI researcher based in Glasgow, United Kingdom (ORCID: [0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)).
