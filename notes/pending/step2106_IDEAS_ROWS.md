# Step 2106 pending Tier 1 rows

The new proof engine ruled out every move size for the tree-shuffle control and five of nine for W4, so the next sealed gate stayed on hold. The full clock-zero word-reset check confirmed the earlier exclusion, and no new readable text appeared.

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2106 / crib drag | 1 | An inverse-glyph proof engine can certify both capped Separator controls. | Use the same 30-cell cribs, sizes 8–16 and 2,400 CPU seconds per control. Check every proof separately. | **PARTIAL.** Tree-shuffle proved 9/9 in 115.09 CPU s, up from 6/9. W4 proved sizes 8–12 in 2,380.38 CPU s, up from sizes 8–10. W4 size 13 reached solver UNSAT and capped in proof checking. Sizes 14–16 capped in search. Zero of eight true sizes were refuted across 72 calls. P37 stayed gated. [Receipts](../../results/controlproof_2106_20261130/STAGE2.json) |
| 2106 / exact frame | 1 | The fixed word-reset exclusion survives reading the first glyph at clock zero. | Verify step 2101's glyph hashes and check all 1,036 cells with a 1–12-letter word limit. | **HOLDS.** The committed model and a separately checked SAT certificate both exclude the declared reset rule. 43.84 CPU s overall. [Certificate](../../results/controlproof_2106_20261130/STAGE0B.json) |

[Step report](../CONTROLPROOF_20261130.md)
