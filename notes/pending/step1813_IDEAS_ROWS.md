# Step 1813 · Move-pin conflicts

Releasing one wrong move row recovered the entire English practice text with corrected reader sites, and the Finnish regression also passed. With the sites withheld, two of four practice decks passed and the shuffled letters were proved impossible, so the follow-up stayed closed.

| Tier 1 row | Hypothesis and test | Result |
|---|---|---|
| 1813-REPLAY | Verify step 1811 pins, replay two practice certificates, and run a fresh known-key control. | PASS. 63 historical pins, 136 retained files, and 29 tracked files matched. All three controls replayed all nine messages and 1,027 letters each. [Correctness](../../results/freesite5_1813_20261126/STAGE0.json) |
| 1813-CONFLICT | Shrink frequent-row conflicts and repair the 840-letter reads using the corrected site menus. | PASS on two synthetic decks. Four English conflicts each contained wrong row 4. Freeing it recovered 1,027/1,027 in 684.28 CPU s. Finnish needed no extra releases and recovered 1,022/1,027 in 134.12 CPU s. Both exactly re-encrypted all nine. Conflict minimality remained open. [Decisions](../../results/freesite5_1813_20261126/STAGE1.json) |
| 1813-JOINT | Rescore sites with proposed rows and allow two changes to pinned move rows or settled sites. | UNCLEAR for recovery with sites withheld. 2/4 reads on Eye-like L1249 with 840 supplied letters and a 1,500 CPU s ceiling per case. Both misses spent their changes on correct rows. The shuffle was proved keyless. [Tracked row](../../results/freesite5_1813_20261126/TRACKED_ROW.json) |
