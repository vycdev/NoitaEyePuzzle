## Step 1580 · W4READERS29

All 82 reader layouts were legal under the four-card shuffle rule, and the refuter kept the true layout on all four practice plants, narrowing one to a single candidate. The supplied-layout pilot ran out of time, so the experiment ended after the layout scans without recovering a key or new readable text.

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1580-EXACT | A W4 refuter can reject reader layouts soundly. Compare with brute-force moves and reset names and with complete SAT key enumeration on 5-, 6- and 7-card practice puzzles. | Exact agreement on 42 keys across 12 layout trials and 1,120,665 candidate row pairs. The refuter kept all eight feasible layouts, and three toys had multiple feasible layouts. |
| 1580-W4READERS29 | With full practice text and reader sites withheld, scan all 82 F layouts and test the surviving layouts with the frozen W4 solver if the supplied-layout pilot certifies. | W4F-SLOW, UNCLEAR for key recovery. The EN0 supplied-layout pilot timed out at 900 s and 3.84 GiB. The 328 refuter checks kept 28, 14, 1 and 24 layouts for EN0, EN1, FI0 and FI1. All four true layouts survived. [Report](W4READERS29_20261122.md) |
| 1580-W4-SUFFIX | Run a matched ciphertext shuffle and withhold the final sixteenth of an eligible English plant. | Both runs were skipped under the frozen pilot rule. The matched shuffle and fixed split of 963 known and 64 hidden letters were saved. |

| Law | Cards | Readers and geometry | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| W4 | 29 | Supplied EN0 layout, nine-message Eye geometry | 1,027 | Time cap, zero certificates | 900 awake s, 4 GiB |
| W4 | 29 | F readers withheld, nine-message Eye geometry | 1,027 | All four true layouts retained, one sole survivor. Withheld key searches skipped | 35 awake s per probe. Planned 1,800 awake s per layout and 3,600 CPU s per plant |
| W4 | 29 | F readers withheld, nine-message Eye geometry | 963 | Hidden-letter rung skipped after pilot failure | 1,800 awake s, 5 GiB planned |
