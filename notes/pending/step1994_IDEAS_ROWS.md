# Step 1994 · Tier 1 handoff

With the true space site supplied, the English practice deck read exactly in 209 CPU seconds, while Finnish used all 600 seconds in the wrong side of its first space-or-ordinary split. English was too slow for the round-robin gate, and three wrong sites exhausted keyless while the remaining nine capped.

| Idea | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 1994 supplied space site at K12 | 1 | Once the space site is fixed, an exact read may be fast enough to try the remaining sites in rotation. | Reproduce the archived English K18 witness. Time the original search order with the true K12 sites supplied. Compare twice the projected search cost with 2,400 CPU seconds. | **Gate failed.** English read 1,027/1,027 with exact re-encryption at 9,560 nodes and 209.23 CPU s, giving a 19,667 CPU s projection. Finnish capped at 27,606 nodes with zero keys and 2,862 candidate reset entries at the interrupted node. Round-robin and fresh runs stayed gated. [Report](../SITEROUND_20261128.md) |
| 1994 wrong space sites | 1 | A wrong space site can often be ruled out cheaply once the move is supplied. | Draw six wrong sites per deck from the archived open sites with frozen seeds and a 120 CPU-second cap. | **UNCLEAR.** Three of six English sites exhausted in 0.028–115.047 CPU s. The other three English sites and all six Finnish sites capped. Zero keys, 99.6 CPU s per wrong site on average. [Pilot](../../results/siteround_1994_20261128/STAGE1.json) |

| Date | Step | Solver and model | Key supply | Crib | Development and fresh results | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1994 | cc1992-v1, Separator16, supplied-site trace | Space move and space site supplied | Spaces only, 12 cells per message and 39 distinct tree cells | Development 1/2 exact, zero wrong-site keys, fresh gated at 0 cases run | 600 CPU s per true site, 120 per wrong site, two workers. [Tracked row](../../results/siteround_1994_20261128/TRACKED_ROW.json) |
