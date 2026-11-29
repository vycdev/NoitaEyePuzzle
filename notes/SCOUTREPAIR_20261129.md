# Separator scout and deck repair · Step 2070

**Two of eight synthetic practice sheets read exactly.** The tolerant scout cleared all three earlier opening refusals. The loop recovered one formerly missed Finnish sheet. Step 2065 read five of these eight with joint descent. The pilot required six reads, so fresh P14 sheets and its four controls stayed closed. [Pilot grade](../results/scoutrepair_2070_20261129/STAGE1.json)

| Date | Step | Solver | Family version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2070 | sr2070-v1, co2012-v1, br2061-v1, em2064-v1 | Separator, 83 cards, unit advance, supplied space site, planted widths 10–14 | 0 | True-deck moves 4/4. Eight-card pilot 2/8 reads and 0/8 scout refusals. P14 closed. | 500 scout, 600 repair and 1,500 total CPU s per sheet, two workers, 12,600 measured awake s |

The four requested solvers rebuilt to their recorded hashes. The known-key check named all 1,027 characters and independently re-encrypted all nine bodies. The true-deck branch reproduced all four planted moves in 1,256.952 CPU s. On two toys, exhaustive checks agreed on the rankings of 42 singles and 385 distinct two-swap endpoints and on 429 opening checks. The three archived refusal menus each cost 0.080–0.102 CPU s. Admitted swaps retained 57–85 opening cells, versus 0–69 cells through the first marked hole. This priced the swap checks and the opening evidence retained by each option. [Stage 0](../results/scoutrepair_2070_20261129/STAGE0.json)

The scout ranked swaps by exact whole-body score S with a fixed legal two-site proxy move. It checked up to eight singles and eight two-swap endpoints, then searched up to three admissible temporary decks. Frozen br2061 arm K shared its 600 CPU s across the retained moves. Co2012 re-scouted the repaired decks. The final joint descent allowed four additional deck swaps, a bound that uses no planted information. A read required a legal nine-body re-encryption and at least 1,007 of 1,027 characters correct. [Method](../results/scoutrepair_2070_20261129/REPRODUCE.md) · [Output seal](../results/scoutrepair_2070_20261129/STAGE1_SEAL.json)

| Pilot sheet | Step 2065 seed distances | Step 2070 seed distances | Wrong cards after each repair | Final S / wrong cards | Correct chars | CPU s |
| --- | --- | --- | --- | --- | ---: | ---: |
| Archived EN1 | 8, refused | 1, 4, 6 | 21, 39, 38 | 159 / 16 | — | 1,398.121 |
| Archived EN2 | 11, refused | 4, 3, 2 | 28, 39, 38 | 199 / 23 | — | 1,279.925 |
| Archived FI1 | 2, 1, 1 | 2, 1, 1 | 16, 11, 14 | 53 / 9 | — | 1,395.009 |
| Archived FI2 | 13, refused | 2, 3, 5 | 6, 17, 29 | 0 / 0 | 1,027 | 1,402.044 |
| Fresh EN1 | 1, 4, 3 | 4, 2, 1 | 29, 19, 15 | 92 / 11 | — | 1,470.379 |
| Fresh EN2 | 1, 22, 2 | 1, 21, 2 | 30, 64, 35 | 280 / 35 | — | 1,184.893 |
| Fresh FI1 | 4, 2, 1 | 4, 2, 1 | 24, 21, 14 | 133 / 14 | — | 1,470.549 |
| Fresh FI2 | 2, 1, 0 | 2, 0, 1 | 7, 0 | 0 / 0 | 1,027 | 721.118 |

Refusal distances from step 2065 are for its identity fallback. All eight new runs had an admissible seed and at least one admissible re-scout. **Deck repair was the wall.** Twenty of 23 fixed-move attempts drifted beyond the starting eight wrong cards. Four misses ended with the exact move and still had 9, 11, 16 or 23 wrong cards. The pilot used 10,322.037 CPU s versus 2,056.059 CPU s for step 2065. An independent physical replay matched all 23 repair scores, all eight final scores and both complete named outputs. [Per-seed results](../results/scoutrepair_2070_20261129/STAGE1.json)

## Retained EN2 seeds

The three P9 EN2 starts were report-only. All three repaired decks admitted re-scouting, and all three ended on the same move and deck returned by repair. None produced a nine-body replay. The receipt parser was corrected for step 2065's flat seal format before any EN2 solver launch. [Report-only seal](../results/scoutrepair_2070_20261129/EN2_SEAL.json) · [Results](../results/scoutrepair_2070_20261129/EN2.json)

| Seed distance | Step 2065 final S / wrong cards | Step 2070 final S / wrong cards | CPU s |
| ---: | --- | --- | ---: |
| 6 | 292 / 29 | 334 / 45 | 903.092 |
| 5 | 332 / 24 | 316 / 39 | 901.365 |
| 3 | 308 / 32 | 280 / 38 | 903.101 |

EN2 used 2,707.557 CPU s. Independent physical recounts matched all three repair and final scores. The run started at 05:13:51 UTC and reached the retention checkpoint after 10,256.198 measured awake seconds. The pinned scout source, executables, language tables, practice sheets, final decks and moves remain in about 7.5 MiB of ignored storage. All input was synthetic. [Retention](../results/scoutrepair_2070_20261129/RETAINED.json) · [Gate closure](../results/scoutrepair_2070_20261129/P14_CLOSED.json)
