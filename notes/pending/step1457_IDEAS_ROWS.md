# Step 1457 pending Tier 1 rows

Giving the wider solver the same number of frontier states restored both exact 29-card practice answers. At 31 cards neither frontier recovered a qualifying answer, and the matched shuffle produced no readable text.

| Date | Step | Tier | Model and test | Result | Budget | Receipt |
|---|---:|---:|---|---|---|---|
| 2026-11-19 | 1457 | 1 | L1249, names unknown, readers supplied, 29 cards, 7/16. Fixed 3,215-state 64-bit frontier. | REPLAY PASS. en0 and fi0 both 1,027/1,027 under C1 with all nine ciphertexts reproduced. First 150 en0 expansion records match the 32-bit original. | 600 s/case. | [Replay](../../results/deckladder2_1457_20261119/STAGE1.json) |
| 2026-11-19 | 1457 | 1 | L1249, names unknown, readers supplied, 31 cards, 7/16. Fixed frontiers of 3,215 and 6,430 states. | 0/4 passing at both widths. Clean F1 suffix-shuffle null. en0 and fi0 evicted at depths 83 and 34. en1 and fi1 timed out at depths 3 and 12 with zero suffix information. Stop at 31. | 1,200 s/case. | [Ladder](../../results/deckladder2_1457_20261119/LADDER.json) |
| 2026-11-19 | 1457 | 1 | No-search planted-path tie audit at 29, 31, 33, 35 and 37 cards, 7/16 known. | EN/FI binary ties by size were 0/17, 29/20, 50/62, 81/46 and 122/70. Historical 43-card English 90%-known reference had 162 ties. | 100 s/case. | [Audit](../../results/deckladder2_1457_20261119/TIES.json) |
| 2026-11-19 | 1457 | 1 | 43-card historical English 90%-known practice replay, fixed 3,215-state frontier. | Zero certificates and evictions in 12,723 nodes. The old and new searches both peaked at 66 states, so width never bound this case. | 1,200 s. | [Replay](../../results/deckladder2_1457_20261119/CASE_wide43_90_en0.json) |
