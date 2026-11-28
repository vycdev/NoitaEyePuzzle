# Step 2012 · Tier 1 handoff

With the starting deck and advance supplied, the reader recovered readable text on five of six development sheets and all four fresh sealed sheets, and every read recovered the hidden size. None of the ten matched controls yielded a legal key, and independent replay reproduced all nine bodies for every read.

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2012 deck-supplied reader | 1 | A reader given the starting deck and advance can recover text with the move size and all letter names withheld. | Committed co2012-v1 with moves of 2–35 cards, then sealed six pilot plants and four fresh plants with matched W4 and glyph-shuffle controls. Verified all selected reads independently. | **Passed the synthetic gate.** Pilot 5/6 with sizes 11, 16, 16, 16 and 21. Fresh 4/4 with sizes 2, 3, 4 and 11. Three fresh texts were exact, and the single residual character was ciphertext-equivalent. Legal control keys 0/2 and 0/8. [Report](../DECKREADY_20261128.md) |

| Date | Step | Solver and version | Family version | Known cells and supplied key | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 2012 | `co2012-v1` | Separator, move size withheld across 2–35 | Zero named letters. Starting deck and advance supplied. | Pilot 5/6 legal reads with true size. Fresh 4/4 legal reads, all with true size. Legal matched control keys 0/2 pilot and 0/8 fresh. | 900 and 1,200 CPU s per case, respectively. 3,695.46 pilot and 10,335.41 fresh CPU s, at most two workers. [Tracked row](../../results/deckready_2012_20261128/TRACKED_ROW.json) |
