# Step 2053 · Tier 1 handoff

The rebuilt reader replayed the previously recovered 1,027-character English practice sheet, but the new language search produced no readable text even with the true deck. That correctness result closed the basin, learned-order and matched-control trials at all three move sizes.

| Date / tier / test | Hypothesis | Check | Result |
| --- | --- | --- | --- |
| 2026-11-29 / Tier 1 / 2053 reader | A crib-free language reader can score nearby decks while preserving an exact read at the true deck. | Rebuild the archived reader and check two toy replays, twenty paired rankings and one full true-start run. | **Correctness gate failed.** Archived replay 1,027/1,027, independent Step 2000 repeat 566/1,027 covered. Toys 2/2 and ranks 10/10 and 9/10. New true-start run 15/1,027 correct, 575/1,027 covered and no replay in 300 CPU s. [Report](../DECKBASIN_20261129.md) |
| 2026-11-29 / Tier 1 / 2053 basin | A language score can recover a true read from perturbed or learned reset decks. | Run a bilingual move-size 4, 8 and 16 comparison with W4 and shuffle controls after the correctness gate. | **Gated off.** Zero pilot runs and zero fresh runs. [Receipt](../../results/deckbasin_2053_20261129/TRACKED_ROW.json) |

| Solver | Family | Supplied | Known letters | Result | Budget |
| --- | --- | --- | ---: | --- | --- |
| ld2053-v1 | Separator16 | True reset deck, zero starting transpositions, unit advance coordinates and move size | 0 | 15/1,027 correct and 575/1,027 covered. No exact replay. 54/83 final deck positions and 37/83 directed neighbours. | 300 CPU s, 300.000342 measured. |
