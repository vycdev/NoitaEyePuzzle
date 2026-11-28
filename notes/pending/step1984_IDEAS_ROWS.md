None of the tested guesses let the solver read a K24 practice deck within two minutes of CPU time. Every sampled wrong guess for the eight- and twelve-card membership splits was rejected at the root, so a full root scan is cheap to test.

| Date | Step | Tier | Idea | Outcome | Evidence |
| --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1984 | 1 | Split the Separator16 practice search on reader offsets, card membership, or the space glyph's landing. | All 16 true cubes capped. Of 80 wrong cubes, 48 exhausted, 44 at the root, and 32 capped. The Finnish three-offset cube forced eight of 16 in-cards at the root. | [Report](../CUBESPLIT_20261128.md) |

| Date | Step | Solver | Family version | Cube family | Crib and K | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1984 | cs1984-v1 | Separator16 with the move and support withheld before splitting | A1–A3 reader offsets, B4/B8/B12 membership, C landing, C + A1 | Spaces and ordinary-letter equality pattern at K24 per message | 0/16 true-cube reads on EN1 and FI1. The full enumeration was gated out. Tracked unsupplied rung is K36 with jc1966-v2. | 120 CPU s per cube, 96 cubes, two workers. |
