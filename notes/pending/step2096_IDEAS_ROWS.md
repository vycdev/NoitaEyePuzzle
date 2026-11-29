# Step 2096 · Tier 1 rows

Growing and shrinking the second move fixed the archived Finnish stall on its exact deck. With 24 scrambled cards, the new solver certified 3 of 8 completed synthetic sheets and P30 was closed.

| ID | Hypothesis / expected observation | Test / numerical result | Tier 1 outcome | Receipt |
| --- | --- | --- | --- | --- |
| 2096-WIDTH | Exact grow and shrink moves can escape an undersized move. | 24 toy checks and 432 verified neighbors. P-FI2 score 359 to 0 in 0.300 CPU s. | PASS (synthetic) | results/jointmove_2096_20261129/ARCHIVED_P_FI2.json |
| 2096-JOINT | Alternate move and deck descent with the second move and size hidden at 24 scrambled cards. | Joint 3/8 completed (1 exact, 3 score zero), fixed random move 0/7 completed (0 exact, 0 score zero), baseline 8/8 with 0 replacements. | BAR MISSED | results/jointmove_2096_20261129/STAGE1.json |
| 2096-P30 | Read at least three sealed sheets with matched controls keyless. | Closed. The joint arm missed the five-read bar. | CLOSED | results/jointmove_2096_20261129/P30.json |
