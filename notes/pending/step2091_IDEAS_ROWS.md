# Step 2091 · Tier 1 rows

We rebuilt the deck pool and replayed all 60 practice pairs. We requested a resumable job that will compare the Eye glyphs with relabelling nulls only if the synthetic power gate passes.

| Step / tier | Hypothesis and expected observation | Test | Outcome |
| --- | --- | --- | --- |
| 2091 / 1 / reproducibility | The remaining literal deck pool and the practice sheets can be reproduced exactly. | Check the seven stream hashes, archived menu, 60 sheet manifests and 328,000 setting scores. | **PASS.** 34,561,994 remaining decks and all practice checks matched. Archived 132/179 checked by receipt and menu replay. [Report](../KEYDECKJOB_20261129.md) |
| 2091 / 1 / full-pool power | Literal planted decks clear a separately calibrated exact bar in all six cells while random resets seldom clear it. | Nine exact null maxima per language, 10 plant witnesses and 10 exact controls per cell. | **REQUESTED.** The resume and stop-before-Eye tests passed. Synthetic power is pending. [Protocol](../../results/keydeckjob_2091_20261129/PROTOCOL.json) |
| 2091 / 1 / Eye comparison | A remaining literal reset gives rare 32-clock coverage. | After the durable power pass, compare the full-pool Eye maximum with up to 200 exact global relabellings. | **GATED.** The scheduler request was written. Step 2091 opened no Eye glyphs and ran no reader. [Request](../../results/keydeckjob_2091_20261129/STAGE2.json) |
