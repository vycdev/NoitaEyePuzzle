# Step 1779 · LAYOUTV4W

With the reader sites supplied, v4w recovered readable English and Finnish practice text at 840 known letters, scoring 1,025 and 1,027 out of 1,027. Both keys reproduced all nine messages, and the matched English shuffle returned no key within its full allowance.

| Test | Tier | Hypothesis and test | Result |
| --- | ---: | --- | --- |
| 1779-LAYOUT-TRANSPORT | 1 | Passing the 27 reader sites explicitly preserves the frozen floor solution and supports non-adjacent layouts. Rebuild all 19 archived EN0 starts and run two non-adjacent known-key controls and one true-rows oracle. | CONTROL PASS. Floor selection, row order and weights matched. Both controls round-tripped 1,027 letters. The oracle read 1,027/1,027 in 10.90 CPU s with reset names hidden. [Controls](../../results/layoutv4w_1779_20261125/STAGE0.json) |
| 1779-LAYOUT-OPENED | 1 | With the same nine-prefix allocation and budgets, frozen v4w can recover hidden letters on natural zero-double, non-adjacent decks. | SIGNAL on practice data. Outcome A. EN 1,025 and FI 1,027 of 1,027. Both replayed all nine messages. The selected menus contained 24/25 and 20/20 planted used rows. The shuffle ran 1,501.90 reader CPU s with no key. [Report](../LAYOUTV4W_20261125.md) |
