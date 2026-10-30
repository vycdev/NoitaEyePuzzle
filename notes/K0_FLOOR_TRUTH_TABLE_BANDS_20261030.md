# K0 six-floor truth table and independent recount — step 559

**FLOORS_AGREE.** All 384 synthetic groups matched the saved per-group graph values and named decisions; the six pass counts and 179 joint passes match step 515. No readable text appeared or was sought.

The 21-row truth table tests each floor at its threshold and one either side, closure UNKNOWN and an insufficient AT_LEAST bound, and a triangle conflict. All 15 threshold swaps were detected. The 24-group pilot and the full recount had zero discrepancies. All comparisons round-trip both sides through JSON and compare sorted-key dumps. The counters are independently written; they consume saved synthetic carrier sequences and passage records, so passage discovery and the source stream remain shared dependencies. No Eye data was read or fitted.

| Floor | Threshold | Pass | 2.5% | Median | 97.5% | Leave this floor out |
|---|---:|---:|---:|---:|---:|---:|
| passages | 18 | 359 | 14 | 36 | 75 | 179 |
| extras | 13 | 377 | 14 | 36 | 75 | 179 |
| max_offsets | 4 | 369 | 3 | 4 | 4 | 182 |
| closures | 69 | 347 | 16 | 70 | 70 | 182 |
| noncommuting | 119 | 366 | 75 | 819 | 5007 | 179 |
| triangle_agreements | 25 | 192 | 19 | 24 | 30 | 337 |

Quantiles use nearest rank on 384 recorded values. Closure is capped at 70: AT_LEAST values and their margins are lower bounds, so its median and upper quantile are censored; 347 are AT_LEAST and 37 EXACT. A closure marked UNKNOWN, or an AT_LEAST bound below threshold, gives UNKNOWN; a false floor makes the joint result false even when another floor is unknown. Triangle requires zero conflicts. No closure UNKNOWN or triangle conflict occurred here. Triangle is most binding: omitting it increases joint passes from 179 to 337 (+158).

| Pair | 00 | 01 | 10 | 11 | phi |
|---|---:|---:|---:|---:|---:|
| passages, extras | 7 | 18 | 0 | 359 | 0.516364 |
| passages, max_offsets | 7 | 18 | 8 | 351 | 0.328171 |
| passages, closures | 25 | 0 | 12 | 347 | 0.808140 |
| passages, noncommuting | 15 | 10 | 3 | 356 | 0.690559 |
| passages, triangle_agreements | 18 | 7 | 174 | 185 | 0.116112 |
| extras, max_offsets | 6 | 1 | 9 | 368 | 0.575369 |
| extras, closures | 7 | 0 | 30 | 347 | 0.417294 |
| extras, noncommuting | 7 | 0 | 11 | 366 | 0.614444 |
| extras, triangle_agreements | 6 | 1 | 186 | 191 | 0.097331 |
| max_offsets, closures | 7 | 8 | 30 | 339 | 0.253027 |
| max_offsets, noncommuting | 7 | 8 | 11 | 358 | 0.400425 |
| max_offsets, triangle_agreements | 11 | 4 | 181 | 188 | 0.094089 |
| closures, noncommuting | 16 | 21 | 2 | 345 | 0.595634 |
| closures, triangle_agreements | 27 | 10 | 165 | 182 | 0.150032 |
| noncommuting, triangle_agreements | 13 | 5 | 179 | 187 | 0.098563 |

Pair-table rows and columns are FAIL then PASS, in the stated floor order; no UNKNOWN values were excluded. The strongest association is passages/closures, phi = 0.808140. These are descriptive associations on a shared synthetic stream.

| Language or book | Joint passes / groups | Rate |
|---|---:|---:|
| language en | 88 / 192 | 0.4583 |
| language fi | 91 / 192 | 0.4740 |
| book 11940 | 13 / 32 | 0.4062 |
| book 1342 | 25 / 64 | 0.3906 |
| book 13691 | 19 / 32 | 0.5938 |
| book 13920 | 14 / 32 | 0.4375 |
| book 1400 | 27 / 64 | 0.4219 |
| book 36190 | 10 / 32 | 0.3125 |
| book 45046 | 18 / 32 | 0.5625 |
| book 5186 | 36 / 64 | 0.5625 |
| book 7000 | 17 / 32 | 0.5312 |

| k | Eight-group cohorts with ≥ k joint passes (of 48) | Sixteen-group unions with ≥ k joint passes (of 24) |
|---:|---:|---:|
| 0 | 48 | 24 |
| 1 | 47 | 24 |
| 2 | 47 | 24 |
| 3 | 38 | 24 |
| 4 | 26 | 24 |
| 5 | 15 | 22 |
| 6 | 6 | 19 |
| 7 | 0 | 17 |
| 8 | 0 | 11 |
| 9 | — | 7 |
| 10 | — | 3 |
| 11 | — | 2 |
| 12 | — | 2 |
| 13 | — | 0 |
| 14 | — | 0 |
| 15 | — | 0 |
| 16 | — | 0 |

Each 16-group union is the adjacent pair of 8-group cohorts in step 515; both ordered joint-count sequences match its saved cohort tables exactly. The two rows of each union are nested, not independent samples. Per-group threshold margins, statuses and conflict counts are in [MARGINS.json](../results/k0_floor_truth_table_bands_20261030/MARGINS.json); [SUMMARY.json](../results/k0_floor_truth_table_bands_20261030/SUMMARY.json) contains all tables. The 70 cap means closure margins marked AT_LEAST are lower bounds.

An empty-directory rebuild reproduced every truth, pilot and main JSON output after JSON normalization; [REBUILD.json](../results/k0_floor_truth_table_bands_20261030/REBUILD.json) records the comparisons. [truth.json](../results/k0_floor_truth_table_bands_20261030/truth.json) records expected and observed cases and mutations, and [COMPARISON.json](../results/k0_floor_truth_table_bands_20261030/COMPARISON.json) records the group and published-count checks. Start 2026-10-30 07:08:29 UTC; all four stages completed well inside the awake-time limits, with one worker. No recovery-gate credit or family exclusion follows.

NEXT: Independently recount the underlying passage discovery on fresh synthetic carriers and test its sensitivity to passage and anchor definitions.
