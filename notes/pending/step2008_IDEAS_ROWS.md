# Step 2008 · Tier 1 handoff

Requiring one shared reader bank rejected all four archived wrong decks and certified the true deck on all eight fresh neighborhood tests. Three practice decks came within 16 swaps with the move and early space times supplied, and withholding those clues left all four at least 69 swaps away with no new readable text.

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2008 shared-bank objective | 1 | One legal reader table across a whole sheet resolves the wrong decks tied by independent window votes. | Replay four archived witnesses. With the move and space times supplied, check all single and double transpositions and eight hot starts on each fresh sheet. | **Practice oracle passed 8/8.** All four archived witnesses and all 45,600,200 fresh neighbors were illegal. 2.05 ms median CPU per archived deck evaluation and 490.93 CPU s for the fresh oracle. [Oracle](../../results/windowbank_2008_20261128/STAGE1.json) |
| 2008 shared-bank power and withheld search | 1 | The shared table and windows can recover a deck within the reader's proposed 16-swap range. | Supply the move and pre-window space decisions on 2 EN and 2 FI sheets, then withhold all key fields on those sheets and two matched controls. | **NOTHING for the withheld search.** Pilot distances 28/0/2/2 with one legal replay. Withheld distances 71/71/70/69. All four plants and both controls scored −1 without a legal replay. Reader gated. [Report](../WINDOWBANK_20261128.md) |

| Date | Step | Solver and family | Known letters and supplied key | Result | Budget |
| --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 2008 | wb2008-v1, Separator16 unit advance, shared 27-site bank | Zero named letter identities. Oracle supplied the move and all space flags. Pilot supplied the move and 279/548/472/407 flags. Withheld supplied neither. | Oracle 8/8, pilot 3/4 within 16 swaps with 1/4 legal, withheld 0/4 qualify with 0/2 legal controls, chained reader 0 attempts. | Per sheet 60 CPU s oracle hot search, 150 s pilot, 450 s withheld and 900 s gated reader. Two workers. [Tracked row](../../results/windowbank_2008_20261128/TRACKED_ROW.json) |
