# Step 2058 · Tier 1 handoff

With the true space move and site supplied, the swap peel recovered every letter on all four fresh sheets with four wrong cards and one of four with eight. All four true decks read unchanged, all four nulls produced no legal key, and no last-deck swap that restored both cards advanced the break on any of the five stalled sheets.

| Date / tier / test | Hypothesis | Check | Result |
| --- | --- | --- | --- |
| 2026-11-29 / Tier 1 / 2058 peel repair | Fixing one swap and reranking exposes the rest of a slightly wrong starting deck. | Rank swaps by summed 2057 position votes and keep only those advancing the first replay break. Pilot K=4/16 and a width-three beam. Freeze the strongest setting for four fresh bilingual sheets, with the true move and space site supplied. | **P3 failed.** Frozen K=16, width three read 4/4 at four errors and 1/4 at eight. All four true decks read without swaps. The e=24 rung was 0/2 and every null was keyless. [Report](../PEELREPAIR_20261129.md) |
| 2026-11-29 / Tier 1 / 2058 stalls | Increasing K can expose true repairs missed near the last break. | Rank all remaining wrong positions and replay each swap restoring at least one card after the final accepted swap in all five failed paired cases. | **NOTHING for full-pair repairs.** Rank 1 was wrong in all five cases, yet no swap restoring two cards moved the break later. A one-card repair improved one e=24 case by one cell at swap rank 88. [Diagnostic](../../results/peelrepair_2058_20261129/STAGE2B.json) |

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2058 | Supplied-move conflict-guided starting-deck peel | pr2058-v1 | 0 | Exact named reads e=0 4/4, e=4 4/4, e=8 1/4, e=24 0/2. Heavier paired and scramble arms stayed closed. | 600 CPU s per sheet, 3e+4 swaps per path. 53.962 CPU s on the fresh panel. [Receipt](../../results/peelrepair_2058_20261129/STAGE2.json) |
