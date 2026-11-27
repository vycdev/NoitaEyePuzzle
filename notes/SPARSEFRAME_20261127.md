# Sparse W4 release rounds · Step 1919

**Sparse rebuilds did not produce a readable EN1-600 solution within the frozen budget.**

| Practice deck or pilot | Given letters | Result | Rounds | Solver CPU s | Conflicts | Rows released by round |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| EN1, frozen four rows | 600 | Scoped keyless | 1 | 93.46 | 21,585 | — |
| EN1, frozen eight rows | 600 | Capped | 1 | 300.11 | 85,590 | — |
| EN1 loop | 600 | Capped | 3 | 2000.10 | 714,539 | 1: 23, 16, 25, 9 / 2: 21, 2, 15, 6 |
| EN1 shuffle loop | 600 | Capped | 5 | 2000.03 | 7,845,970 | 1: 23, 16, 25, 9 / 2: 21, 2, 15, 6 / 3: 1, 10, 22, 5 / 4: 12, 20, 3, 13 |
| FA loop | 480 | Gated | 0 | — | — | — |
| FA loop | 360 | Gated | 0 | — | — | — |
| FB loop | 360 | Gated | 0 | — | — | — |
| 360-letter shuffle loop | 360 | Gated | 0 | — | — | — |

The rebuild uses step 1896's menu choices for held rows and step 1910's native W4 moves for released rows. The held assumptions jointly activate each compiled formula, so the raw core usually starts with every material held row. Each deletion gets a fresh exact formula with the omitted rows free. The loop releases up to four rows from the resulting core, ranked by distinct supplied glyph pairs with row-index ties. A read needs at least 98% correct letters and exact replay of all nine messages. A capped shuffle leaves key existence unresolved. [Freeze](../results/sparseframe_1919_20261127/sf1919_FREEZE.json)

Step 1914 was the closest ledger and research-map entry, and step 1910 supplied the sparse encoding. The digests matched. The planted EN1 and FA keys replayed 1,027 letters each. The archived FA alternative reproduced 1,025 correct letters with exact replay. The frozen sparse solver matched 50 exhaustive toy decks and the step 1914 verdicts. Its 78 rounds included 41 verified deletion checks, 10 keyless decks and coupled two- and three-row cases. The full-size planted key was accepted and the legal wrong move on row 3 was rejected. [Intake](../results/sparseframe_1919_20261127/sf1919_STAGE0.json) [Checks](../results/sparseframe_1919_20261127/sf1919_TOYS.json)

Four rows began with 11,395 variables and 124,715 clauses and ended with 246,022 and 4,031,194. Eight rows began with 19,788 variables and 230,730 clauses and ended with 367,273 and 7,777,280.

The final English formula reached 10,787,808 clauses after adding replay failures. Step 1914 ended with 8,004,446 clauses at different replay prefixes. 48 of 48 fresh deletion checks reached their individual limits.

Completed core sizes before and after deletion were EN1-600 26→26 / 22→22, shuffle-600 26→26 / 22→22 / 18→18 / 14→14.

The EN1 audit found 2 of 2 missing rows among 8 releases, for 100.0% recall and 25.0% precision. 6 released rows already had a replay-equivalent move. Both missing rows were free after round 2. The two completed cores recalled every missing row still held, with precision 2/26 and 1/22. The audit holds the planted starting deck and other moves fixed. [Audit](../results/sparseframe_1919_20261127/sf1919_STAGE4.json)

The UTC start was 10:57:44. Audit completed at 4,866.85 awake seconds. The measured experiment used 4,416.91 CPU seconds including controls and audit. The retained local 0.23 MiB contains owned round logs, sealed outputs and control inputs for replay. The larger source decks and menus remain in the verified prior-step locations. Every run used opened synthetic decks. [Decisions](../results/sparseframe_1919_20261127/sf1919_DECISIONS.json)

| UTC date | Step | Solver | Family | Given letters and result | Budget |
| --- | --- | --- | --- | --- | --- |
| 2026-11-27 | 1919 · opened | sf1919-v1 / CaDiCaL 1.9.5 | W4 / wr1910-v1 / jm1896 | EN1 600 · Capped · 360 gated | 300 CPU s per fixed-set pilot, 2,000 CPU s per deck, 60 CPU s per deletion pass, 6,000 CPU s aggregate target. [Tracked number](../results/sparseframe_1919_20261127/sf1919_TRACKED_ROW.json) |

NEXT: Retest the frozen eight-row EN1 scope with one shared update for hidden letters to reduce the cost of encoding the unknown suffix.
