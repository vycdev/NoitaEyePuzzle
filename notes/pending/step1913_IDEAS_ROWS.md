# Step 1913 · Reset-first W4

With the starting deck supplied, both 360-letter Finnish practice puzzles still reached the search limit. The 480-letter control reached the same limit, so the unknown-reset search stayed closed.

| Step / tier | Hypothesis and test | Result |
| --- | --- | --- |
| 1913-EXACT / 1 | Encode every legal W4 row, then compare full and partial reset constraints with finite enumeration. | PASS. Eighteen exhaustive toy comparisons matched across 344,697 trials on 6–12 cards, including four keyless cases. [Toy checks](../../results/resetfirst_1913_20261127/rf1913_STAGE1.json) |
| 1913-ORACLE / 1 | Supply the planted reset and search all legal W4 moves on two 360-letter Finnish packets and the 480-letter positive control. | UNCLEAR. Both 360-letter searches and the 480-letter control capped without keys. Both random resets proved keyless. The shuffle capped without a key. 4,789.44 solver CPU s. [Oracle](../../results/resetfirst_1913_20261127/rf1913_STAGE2.json) |
| 1913-TRACKED / 1 | Find the smallest supplied-letter count that reads on three of four decks with clean controls. | GATE CLOSED. No qualifying rung in these opened feasibility trials. [Tracked result](../../results/resetfirst_1913_20261127/rf1913_TRACKED_ROW.json) |
