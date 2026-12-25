KEV entries added 2022-01-01 to 2026-12-23: 1556 (18.1% with known ransomware use now); 5.99 per week.

## All policies, daily triage, constant capacity

| Capacity | per week | Policy | on time | ransomware-linked on time | others on time | median days late | 90th pct days late |
|---|---|---|---|---|---|---|---|
| 0.8x | 5 | fifo | 3.5% | 5.7% | 3.0% | 202 | 402 |
| 0.8x | 5 | due-date | 3.0% | 3.2% | 3.0% | 201 | 398 |
| 0.8x | 5 | edf-feasible | 69.0% | 72.0% | 68.3% | 620 | 962 |
| 0.8x | 5 | ransomware | 16.5% | 85.8% | 1.0% | 226 | 455 |
| 0.8x | 5 | ransomware-known | 14.3% | 73.8% | 1.0% | 220 | 455 |
| 0.8x | 5 | vendor | 19.6% | 10.6% | 21.6% | 137 | 652 |
| 0.8x | 5 | random | 8.3% | 9.2% | 8.1% | 158 | 562 |
| 1.0x | 6 | fifo | 30.4% | 25.2% | 31.6% | 140 | 298 |
| 1.0x | 6 | due-date | 31.0% | 24.5% | 32.5% | 142 | 296 |
| 1.0x | 6 | edf-feasible | 74.7% | 77.3% | 74.1% | 394 | 543 |
| 1.0x | 6 | ransomware | 40.8% | 92.6% | 29.2% | 176 | 334 |
| 1.0x | 6 | ransomware-known | 40.5% | 89.4% | 29.6% | 175 | 334 |
| 1.0x | 6 | vendor | 44.0% | 34.8% | 46.1% | 106 | 344 |
| 1.0x | 6 | random | 37.2% | 31.5% | 38.4% | 85 | 342 |
| 1.25x | 7 | fifo | 42.7% | 40.1% | 43.3% | 100 | 222 |
| 1.25x | 7 | due-date | 44.4% | 39.0% | 45.6% | 102 | 222 |
| 1.25x | 7 | edf-feasible | 77.8% | 79.1% | 77.5% | 293 | 324 |
| 1.25x | 7 | ransomware | 52.9% | 98.9% | 42.7% | 127 | 243 |
| 1.25x | 7 | ransomware-known | 53.3% | 98.6% | 43.2% | 130 | 243 |
| 1.25x | 7 | vendor | 54.2% | 45.4% | 56.2% | 98 | 234 |
| 1.25x | 7 | random | 49.7% | 46.5% | 50.4% | 74 | 246 |
| 1.5x | 9 | fifo | 60.4% | 56.0% | 61.4% | 88 | 134 |
| 1.5x | 9 | due-date | 61.8% | 55.0% | 63.3% | 94 | 130 |
| 1.5x | 9 | edf-feasible | 81.6% | 81.6% | 81.6% | 218 | 202 |
| 1.5x | 9 | ransomware | 68.7% | 100.0% | 61.7% | 121 | 155 |
| 1.5x | 9 | ransomware-known | 68.8% | 100.0% | 61.8% | 121 | 155 |
| 1.5x | 9 | vendor | 65.2% | 59.9% | 66.4% | 60 | 138 |
| 1.5x | 9 | random | 65.7% | 61.7% | 66.5% | 66 | 142 |

## Surge capacity (x1.5 when the backlog exceeds two weeks of work)

| Capacity | per week | Policy | on time | ransomware-linked on time | others on time | median days late | 90th pct days late |
|---|---|---|---|---|---|---|---|
| 0.8x | 5 | fifo | 40.8% | 37.6% | 41.5% | 73 | 195 |
| 0.8x | 5 | edf-feasible | 77.4% | 79.4% | 77.0% | 263 | 283 |
| 0.8x | 5 | vendor | 53.2% | 43.6% | 55.4% | 74 | 207 |
| 1.0x | 6 | fifo | 53.2% | 50.0% | 53.9% | 67 | 139 |
| 1.0x | 6 | edf-feasible | 79.8% | 81.2% | 79.5% | 206 | 207 |
| 1.0x | 6 | vendor | 59.9% | 53.9% | 61.3% | 50 | 141 |
| 1.25x | 7 | fifo | 58.7% | 59.2% | 58.5% | 57 | 105 |
| 1.25x | 7 | edf-feasible | 82.2% | 82.6% | 82.2% | 174 | 163 |
| 1.25x | 7 | vendor | 66.6% | 65.2% | 66.9% | 46 | 108 |
| 1.5x | 9 | fifo | 65.2% | 66.3% | 64.9% | 35 | 62 |
| 1.5x | 9 | edf-feasible | 85.8% | 85.5% | 85.9% | 115 | 106 |
| 1.5x | 9 | vendor | 74.3% | 74.8% | 74.2% | 31 | 47 |

## Weekly patch window instead of daily triage (constant capacity)

| Capacity | per week | Policy | on time | ransomware-linked on time | others on time | median days late | 90th pct days late |
|---|---|---|---|---|---|---|---|
| 0.8x | 5 | fifo | 4.0% | 5.7% | 3.6% | 197 | 395 |
| 0.8x | 5 | edf-feasible | 66.9% | 69.5% | 66.4% | 546 | 834 |
| 0.8x | 5 | vendor | 23.6% | 16.0% | 25.3% | 143 | 646 |
| 1.0x | 6 | fifo | 31.3% | 25.2% | 32.7% | 137 | 291 |
| 1.0x | 6 | edf-feasible | 71.7% | 74.5% | 71.1% | 344 | 505 |
| 1.0x | 6 | vendor | 43.7% | 33.3% | 46.1% | 94 | 331 |
| 1.25x | 7 | fifo | 40.8% | 37.6% | 41.6% | 92 | 215 |
| 1.25x | 7 | edf-feasible | 73.4% | 75.9% | 72.8% | 261 | 316 |
| 1.25x | 7 | vendor | 52.4% | 43.3% | 54.5% | 80 | 227 |
| 1.5x | 9 | fifo | 57.2% | 52.8% | 58.2% | 71 | 131 |
| 1.5x | 9 | edf-feasible | 76.1% | 77.3% | 75.8% | 176 | 196 |
| 1.5x | 9 | vendor | 61.7% | 56.0% | 63.0% | 40 | 128 |

## 2025 onwards: weekly patch window

| Capacity | per week | Policy | on time | ransomware-linked on time | others on time | median days late | 90th pct days late |
|---|---|---|---|---|---|---|---|
| 0.8x | 5 | fifo | 27.9% | 28.6% | 27.8% | 25 | 58 |
| 0.8x | 5 | edf-feasible | 63.1% | 62.5% | 63.2% | 67 | 89 |
| 0.8x | 5 | vendor | 45.7% | 42.9% | 46.0% | 18 | 79 |
| 1.0x | 6 | fifo | 53.3% | 57.1% | 52.9% | 10 | 29 |
| 1.0x | 6 | edf-feasible | 66.3% | 66.1% | 66.3% | 23 | 31 |
| 1.0x | 6 | vendor | 55.5% | 57.1% | 55.3% | 7 | 26 |
| 1.25x | 8 | fifo | 61.5% | 64.3% | 61.2% | 6 | 11 |
| 1.25x | 8 | edf-feasible | 66.6% | 66.1% | 66.7% | 9 | 15 |
| 1.25x | 8 | vendor | 64.6% | 64.3% | 64.7% | 4 | 4 |
| 1.5x | 9 | fifo | 64.1% | 66.1% | 63.9% | 4 | 5 |
| 1.5x | 9 | edf-feasible | 66.6% | 66.1% | 66.7% | 4 | 8 |
| 1.5x | 9 | vendor | 65.8% | 64.3% | 65.9% | 3 | 4 |
| 0.8x | 5 | vendor | 51.3% | 50.0% | 51.5% | 21 | 73 |
| 1.0x | 6 | vendor | 67.3% | 71.4% | 66.8% | 11 | 25 |
| 1.25x | 8 | vendor | 82.1% | 92.9% | 81.0% | 4 | 4 |
| 1.5x | 9 | vendor | 86.4% | 98.2% | 85.2% | 4 | 2 |

## CISA due windows

| Added | entries | median days to due | under 7 days | 3 days or less |
|---|---|---|---|---|
| 2022-01-01 to 2025-01-27 | 941 | 21 | 1.0% | 0.1% |
| 2025-01-28 to 2026-12-23 | 615 | 14 | 39.0% | 38.9% |

## Ransomware flag timing (2025-01-28 onwards)

- ransomware-flagged entries added in this window: 56
- flag present within a day of the entry being added: 13
- flag added later: 43 (median 35 days later); after the entry's due date: 36
- median due window: 14 days

| Capacity | per week | Policy | on time | ransomware-linked on time | others on time | median days late | 90th pct days late |
|---|---|---|---|---|---|---|---|
| 0.8x | 5 | fifo | 33.2% | 32.1% | 33.3% | 25 | 55 |
| 0.8x | 5 | edf-feasible | 74.6% | 89.3% | 73.1% | 86 | 100 |
| 0.8x | 5 | ransomware | 36.0% | 96.4% | 29.9% | 29 | 55 |
| 0.8x | 5 | ransomware-known | 34.2% | 58.9% | 31.7% | 27 | 55 |
| 1.0x | 6 | fifo | 58.1% | 66.1% | 57.3% | 10 | 26 |
| 1.0x | 6 | edf-feasible | 83.1% | 98.2% | 81.5% | 25 | 15 |
| 1.0x | 6 | ransomware | 59.6% | 98.2% | 55.7% | 9 | 27 |
| 1.0x | 6 | ransomware-known | 59.0% | 82.1% | 56.6% | 9 | 27 |
| 1.25x | 8 | fifo | 70.4% | 87.5% | 68.7% | 7 | 9 |
| 1.25x | 8 | edf-feasible | 90.7% | 100.0% | 89.7% | 14 | 0 |
| 1.25x | 8 | ransomware | 71.9% | 100.0% | 69.0% | 6 | 8 |
| 1.25x | 8 | ransomware-known | 72.4% | 98.2% | 69.8% | 6 | 7 |
| 1.5x | 9 | fifo | 78.4% | 92.9% | 76.9% | 3 | 3 |
| 1.5x | 9 | edf-feasible | 93.4% | 100.0% | 92.7% | 4 | 0 |
| 1.5x | 9 | ransomware | 84.1% | 100.0% | 82.4% | 3 | 2 |
| 1.5x | 9 | ransomware-known | 84.2% | 100.0% | 82.6% | 3 | 2 |
