# Width-five moved-site split · November 23, 2026 UTC

Neither capped English root yielded a key with the true moved sites withheld. EN0 and EN1 exhausted their per-leaf allowances with 19 and 48 of 256 leaves open. Both shuffles were ruled out. The two-set EN0 diagnostic replayed the supplied readable English practice text. Step 1641's FI0 result remains the only unhinted read in this four-root practice panel. [English panel](../results/widthfivecube29_1655_20261123/STAGE3.json) · [FI0 baseline](FULLWIDTHFIVE_20261122.md)

## Exactness and freeze

The solver used 29 cards, 27 fixed floor readers and a common reset for each body. All 1,027 source letters were supplied. The original reset deck and move rows stayed out of the split workers. Their input packets matched the committed step 1641 and 1653 hashes. [Input receipt](../results/widthfivecube29_1655_20261123/INPUTS.json)

On eight tiny width-five puzzles, the split and eager formulas returned the same 72 legal keys as a literal card walk over 47,910 candidates. Every projected key physically replayed in both directions. Separate Glucose instances independently rejected both discarded leaves. The literal row enumeration also agreed with each local matching decision. The initial suite had zero row rejections. A separate closeout fixture used six flags and projected all 455 keys. It independently confirmed all seven row rejections, which propagation also detected. [Stage 1](../results/widthfivecube29_1655_20261123/STAGE1.json) · [Row-check fixture](../results/widthfivecube29_1655_20261123/SUPPLEMENT.json)

EN0 reached its 300-second deadline with the true support for letter 26 supplied. With the true sets for letters 26 and 4 supplied, it replayed nine of nine bodies and 1,027 of 1,027 letters in 236.091 seconds. The freeze assigned eight flags among the top three letters, up to three per letter, ranked by the product of the two propagation trail lengths plus one on each side. Each shuffle used its plant's actual coordinates. Before any limited solve, every leaf passed through the step 1653 opening-domain matching check. Rounds used conflict budgets of 8, 32, 128, 512 and 2,048, with a 12-second cumulative allowance per leaf and the final native call allowed to finish. [Oracle rungs](../results/widthfivecube29_1655_20261123/STAGE2.json) · [Freeze](../results/widthfivecube29_1655_20261123/FREEZE.json)

## Withheld-site result

| Arm | Outcome and inclusive awake time | Leaves | Proof prefixes, propagation + solver | Closed by row check alone | Open |
| --- | --- | ---: | ---: | ---: | ---: |
| EN0 plant | Per-leaf cap · 411.521 s | 256 | 2 + 70 | 0 | 19 |
| EN0 shuffle | Fully ruled out · 49.811 s | 256 | 2 + 1 | 0 | 0 |
| EN1 plant | Per-leaf cap · 890.935 s | 256 | 2 + 72 | 0 | 48 |
| EN1 shuffle | Fully ruled out · 49.440 s | 256 | 4 + 1 | 0 | 0 |

Propagation closed 128 leaves on each plant. The exact solver then closed another 109 on EN0 and 80 on EN1. The row check rejected no full-size leaf. The longest cumulative solve time on one leaf was 28.44 seconds because the final native call could overrun the 12-second target. The whole-arm cap was 2,700 seconds per plant and 450 seconds per shuffle. FI1 was skipped because both English roots had to read before it could run. The unsubmitted proposal projects about 16.5 minutes for EN0 and 39.6 minutes for EN1 from observed closure rates. Surviving leaves can take longer. [Stage 4 decision](../results/widthfivecube29_1655_20261123/STAGE4.json) · [Long-job proposal](../results/widthfivecube29_1655_20261123/LONG_JOB_PROPOSAL.md)

| Date UTC | Step | Solver and version | Known letters | Roots read | Inclusive awake budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-23 | 1655 | cw1655 v1, stock width-five eager formula, CaDiCaL 3.0.0 via python-sat 1.9.dev17 | 1,027/1,027 | 0/2 tested, 1/4 including prior FI0 | 2,700 s plant and 450 s per shuffle |

The run started at 01:44:07 UTC and closed research and cleanup after 2,256.827 awake seconds. Eight serial workers were reaped after 1,945.533 dispatch seconds and 1,890.311 CPU seconds. Peak worker memory was 4.10 GiB. Every launch had at least 125.9 GiB free. Removed all 21 owned scratch files (101,674 bytes). The compact receipts retain the coordinates and surviving leaf assignments for follow-up. Only synthetic practice inputs were used, with zero recovery-gate credit. [Resources](../results/widthfivecube29_1655_20261123/CLOSEOUT.json) · [Retention](../results/widthfivecube29_1655_20261123/RETENTION.json) · [Reproduction](../results/widthfivecube29_1655_20261123/REPRODUCE.md)

NEXT: Run a longer exact search on the 19 surviving EN0 leaves from the frozen split.
