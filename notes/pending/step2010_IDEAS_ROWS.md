# Step 2010 · Tier 1 handoff

The 20-second sweep ruled out 67 of 165 wrong move sizes, and all five true sizes survived. Every deck missed the refutation threshold, so the fresh plants and both controls had zero attempts.

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2010 size-blind refutation | 1 | Quickly ruling out wrong move sizes makes the size-blind reader cost about one known-size run. | Try each exact support size 2–35 on five practice decks with 36 pattern cells per message. Replay-check each key. | **NOTHING for the cheap sweep.** 67/165 wrong sizes proved keyless, 98 capped, zero found keys. 0/5 decks reached 28 refutations. One true size reproduced the archived Finnish text and re-encrypted all nine messages. Four true sizes capped. [Report](../SIZEREFUTE_20261128.md) |

| Date | Step | Solver and version | Family version | Known cells and supplied key | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 2010 | `ws1993-v1` with `jc1966-v2` exact-support builder and `sr2010` profile wrapper | Separator, move size withheld across 2–35 | 36 pattern cells per message, 215 distinct opening-tree cells, zero named letters and zero supplied key components | 9/13/20/11/14 of 33 wrong sizes proved keyless on English 11, English 21, Finnish 21, Finnish 11 and English 16. 0/5 qualified. True size 1 key and 4 caps. 0 plants and 0 controls attempted in the fresh panel. | 20 CPU s per size, 2,584.43 CPU s for all 170 trials, at most two workers. 2,400 CPU s per fresh sheet planned, gate closed. [Tracked row](../../results/sizerefute_2010_20261128/TRACKED_ROW.json) |
