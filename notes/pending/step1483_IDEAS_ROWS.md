# Step 1483 · DECKCLAUSE

The compact clause engine replayed the 29-card case exactly and verified supplied keys through 33 cards. Both 31-card practice pilots ran to the time limit without a legal certificate, so the pilot rule stopped the remaining trials.

| Date | Step | Tier | Hypothesis and test | Result | Budget | Receipt |
| --- | --- | ---: | --- | --- | --- | --- |
| 2026-11-19 | 1483 | 1 | Card-label width can scale with deck size while preserving the 29-card formula. Compare the pinned replay and brute-force toys, and run 31- and 33-card supplied-key controls. | CORRECTNESS PASS. 29-card C1 1,027/1,027 and 400 nine-message replays. Clause hashes and counts match. All 24 toys match. Both larger planted keys pass and both wrong legal rows are rejected. | 1,200 s and 400 texts for the 29-card replay. | [Stage 0](../../results/deckclause_1483_20261119/STAGE0.json) |
| 2026-11-19 | 1483 | 1 | Compact clauses may cross the 31-card L1249 wall at 7/16 known and supplied floor readers. Pair en1 and fi0 against 1457 F1/F2. | NOTHING for recovery. 0/2 certificates, 0/2 C1 returns, 0.702/0.716 GiB peak. First model absent/135.28 s. Pilot stop withheld the remaining panel and gate. | 1,200 s and 400 texts per case, two workers, 4 GiB each. | [Stage 1](../../results/deckclause_1483_20261119/STAGE1.json) |
