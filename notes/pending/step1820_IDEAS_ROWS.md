# Step 1820 · Sealed L1249 reader with sites withheld

The reader recovered readable practice text on one English and one Finnish deck, and both keys reproduced all nine messages. The panel needed three successful reads and proved the shuffle impossible, while a sandbox permission error left exact letter counting for lane 2.

| Step | Tier | Hypothesis and test | Result |
| --- | --- | --- | --- |
| 1820-REPLAY | 1 | Verify the published handoff and replay a regenerated known-key practice deck with the frozen reader. | PASS. Five packet and 15 native-asset pins matched, and 1,027 letters across nine messages replayed forward and backward. [Pins](../../results/sealpanel_1820_20261126/INPUT_PINS.json) · [Round trip](../../results/sealpanel_1820_20261126/ROUND_TRIP.json) |
| 1820-SEALED | 1 | Require at least three qualifying reads of four sealed L1249 plants at 840 supplied letters with sites withheld, and prove the matched shuffle keyless. | FAIL. Two legal nine-message replays, one release exhaustion and one CPU cap. The shuffle was proved keyless. The origin seal matched byte for byte. Exact letter counts and wrong-pin ranks await lane 2 grading because the lane 3 sandbox denied the vault permission lift. [Seal](../../results/freesite7_1817_20261126/STAGE5_SEALED.json) · [Handoff](../../results/sealpanel_1820_20261126/VAULT_HANDOFF.json) · [Tracked row](../../results/sealpanel_1820_20261126/TRACKED_ROW.json) |
