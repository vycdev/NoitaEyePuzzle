# Step 1958 · Tier 1 handoff

The solver read both practice decks with 12 opening letters per message, and both six-letter searches hit the time cap without a key. All four fresh decks also read at 12 letters, and every control exhausted without a key.

| Idea | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 1958 crib propagation validation | 1 | Known letters connect glyph reset positions to shared read sites when the space move is supplied. | Rebuild bi1954-v1 A1, compare against exhaustive toy search at 0, 2 and 5 opening letters, apply unrelated toy cribs, and replay the four full keys. | **PASS.** Historical A1 hashes and 39/9/69 nodes reproduced. All 72 toy comparisons agree, all 24 wrong cribs are keyless, and all 36 full-key messages replay. [Validation](../../results/bankcrib_1958_20261127/STAGE1.json) |
| 1958 reader-set crib ladder | 1 | A short per-message opening crib can replace a supplied reader bank for Separator16 practice decks. | Frozen EN1/FI1 ladder at 48, 24, 12 and 6 letters, with the space site and move supplied. Test six law/shuffle controls and two wrong cribs at the lowest reading rung. | **12 reads, 6 caps.** Both read 1,027/1,027 up to uncribbed naming at 48, 24 and 12, with exact replay and one plaintext pattern each. Both capped at 6 with zero keys. All eight controls exhausted keyless at 12. [Report](../BANKCRIB_20261127.md) |
| 1958 fresh crib holdout | 1 | The 12-letter result transfers to new opened draws from the step 1941 generator. | Push new seeds before generating two English and two Finnish plants with one matched shuffle each. | **4/4 read.** All four exhausted with a single plaintext pattern and 1,027/1,027 characters after renaming. All four shuffles exhausted keyless. Opened feasibility pass. [Fresh results](../../results/bankcrib_1958_20261127/FRESH.json) |

| UTC date / step | Solver and law | Supplied | Opening letters and distinct cells | Development and fresh results | Budget |
| --- | --- | --- | --- | --- | --- |
| 2026-11-27 / 1958 | bc1958-v1, Separator16 | Space site and move supplied, reader set withheld | 12 letters per message, 108 physical positions and 39 distinct opening-tree cells per deck | Development 2/2 read, both capped at 6, all eight controls keyless. Fresh 4/4 read and 4/4 shuffles keyless. | 600 solver CPU seconds per case, at most two workers. |
