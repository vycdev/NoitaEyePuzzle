<!-- BEGIN_COPYPILOT_1876 -->
## Step 1876 · COPYPILOT

Copy ties fixed one wrong W4 proposal row on one of three decks, and tied and untied FI0 recovered the same readable Finnish text with 1,023 of 1,027 letters correct.
The shuffle returned no key, and ciphertext-only allocation added an average of 62.33 more copies at 600 supplied letters and 94.62 more at 480 than random allocation, with zero wrong copies.

| Tier / step | Hypothesis and expected observation | Test | Result |
| --- | --- | --- | --- |
| 1 / 1876 | Correct window copies repair W4 proposals and increase exact-reader recovery. | Same three 1873 practice decks with 600 original letters and 47–68 added copies, the full 1791 pipeline, and a window-preserving shuffle. | NOTHING for the pilot bar. Wrong rows 17→17, 5→4, 6→6. Both arms recovered the same 1/3 legal exact-reencrypting keys and 0/3 planted keys. Shuffle keyless at the cap. [Report](../COPYPILOT_20261126.md) |
| 1 / 1876 allocation | Detected window geometry can direct prefix placement to add more correct copies. | Frozen greedy allocation at 600 and 480 against 20 step 1873 allocations per deck. | PASS for synthetic supply. 126/117/103 correct additions at both quotas. Mean gains +62.33 and +94.62, paired ranges +43 to +101 and +64 to +120. The 480-letter reader stayed gated. [Allocation grades](../../results/copypilot_1876_20261126/cp1876_STAGE2.json) |
| 1 / 1876 tracked | 2026-11-26 · 1791 W4 with `wr1784@5abe84da8` and supplied floor sites. | 600 untied and 660/668/647 tied. 19 starts per arm. | Each arm 1/3 certified keys and 0/3 planted keys. 2,400 tied and 1,446 untied reader CPU s per deck, 16,889.10 total CPU s. [Tracked row](../../results/copypilot_1876_20261126/cp1876_TRACKED_ROW.json) |

<!-- END_COPYPILOT_1876 -->
