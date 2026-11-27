# Step 1894 · Legal W4 move alternatives

The program found zero legal replacements in 438 single-row checks with the other proposed moves held. The FA reader capped at 480 supplied letters, and an evaluator later verified that the existing menus could reproduce the entire Finnish text.

| Date / tier / step | Hypothesis and test | Result |
| --- | --- | --- |
| 2026-11-27 / Tier 1 / 1894 | Widen the 19 W4 start menus on rows with at most four originally supplied adjacent uses, and test the pinned reader on FA at 480. Compare the 1890 oracle mask and keep copied letters as constraints. | NOTHING for single-row widening. 209 frozen and 229 oracle exact counts were zero. FA pilot returned no key in 1,494.03 reader CPU s. FB 480, both 360s, EN1 600 and the matched FA shuffle were gated. [Report](../ALTMENU_20261127.md) |
| 2026-11-27 / Tier 1 / 1894 diagnosis | Check whether the original rankings already contain a jointly legal set of moves. Grade by nine-message replay with the planted answer available only to the evaluator. | The original menu union contains a 1,027/1,027 key. Replacing rows 3, 6, 9 and 17 together also reproduced all nine messages with the other selected rows held. Outcome (b) for the menu union supplied to the reader. Zero recovery credit. [Witness](../../results/altmenu_1894_20261127/am1894_MENU_WITNESS.json) |

| UTC date | Step | Solver and menu | Allocation | Known letters and result | Budget |
| --- | --- | --- | --- | --- | --- |
| 2026-11-27 | 1894 · OPENED | 1791 W4, `wr1784@5abe84da8`, supplied floor sites, 1876 copy ties, 19 starts, single-row alternatives on weak rows | 1887 frozen, 1890 oracle diagnosis | FA 480 original / 577 effective, no key at cap, no added moves. Later readers gated. | 1,500 proposal and 1,500 reader CPU s per deck, 12,000 total, two workers. 3,215.45 CPU s measured through closeout. [Tracked row](../../results/altmenu_1894_20261127/am1894_TRACKED_ROW.json) |
