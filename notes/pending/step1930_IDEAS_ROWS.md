## Step 1930 · Incremental W4 move frontiers

The unchanged frontier reader read 0 of four reopened Finnish practice decks at 480 supplied letters. The cached reader finished the English 600-letter practice deck, and the two readers together read 0 of the four Finnish decks.

| Tier / step | Hypothesis and expected observation | Test | Result |
| --- | --- | --- | --- |
| 1 / 1930 opened | The frontier-first reader transfers to the four Finnish 480 decks missed in step 1902. | Run pinned v1 on each original packet and shuffle. | UNCLEAR · 0/4 reads with v1. [Report](../FRONTIERS_20261127.md) |
| 1 / 1930 opened | Incremental exact frontiers make EN1-600 tractable. | Filter saved move sets after every binding and check full replay. | SIGNAL · The cache gate passed. 1/1 frozen reads. [Report](../FRONTIERS_20261127.md) |

| UTC date | Step | Solver | Known letters and result | Budget |
| --- | --- | --- | --- | --- |
| 2026-11-27 | 1930 · opened | ff1926-v1 and cached ff1930-v2 | Finnish 480 0/4, 4/4 matched controls keyless. English 600 1/1 frozen reads. | 1,500 solver CPU s/case |
