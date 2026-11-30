# Step 2126 · Tier 1 rows

The partial range checker ruled out 7.5% of wrong 15-clock opening guesses on the median practice sheet, below the 90% gate. The search and random controls stayed closed, so the run produced no Eye shortlist or readable text.

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2126 / 1 | The frozen range tier prunes enough partial bank-free openings to make exhaustive space-first search practical. | Extend the range checker to partial spaces and letter equalities, verify it exhaustively on 16 toys, then compare the true path against up to 40 one-edit neighbors at six depths on four fresh practice sheets. | **NOTHING.** At 15 clocks the four sheets refuted 1/40, 2/40, 5/40 and 4/40. Zero sheets met 90%. All 24 true probes capped and their separate key replays passed. Enumeration and Eye stages stayed gated. [Report](../OPENTREE_20261130.md) |

| Date | Step | Solver | Setting | Cells per body | Result | Budget |
| --- | ---: | --- | --- | --- | --- | --- |
| 2026-11-30 | 2126 | ot2126-v1 | Separator16 with size withheld, published fork tree, partial space and equality assignments | 5–30 | 80 refutations and 822 caps in 902 calls. Before glyph checks, word lengths 1–20 allow about 1.43×10³³ space placements at 30 clocks. [Pilot](../../results/opentree_2126_20261130/STAGE1.json) | One cooperative CPU second per check, one worker, 940.04 measured checker CPU seconds. |
