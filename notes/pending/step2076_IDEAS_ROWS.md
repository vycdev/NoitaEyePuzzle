# Step 2076 Tier 1 rows

Restart repair read four of eight practice sheets with the move and size withheld, up from two in step 2070 and below the six needed for P20. The re-scout missed the right move on two sheets and scored it below a different move on two more.

| Date | Step | Hypothesis | Expected observation | Test | Result |
| --- | ---: | --- | --- | --- | --- |
| 2026-11-29 | 2076 | With the exact move, restarting from the supplied eight-wrong deck can restore the correct deck as reliably as repairing the drifted deck. | At least three of four supplied-deck starts yield qualifying reads. | Run full br2061 arm K on both starts for four step 2070 misses with the exact move. | PASS for the diagnostic. Both starts restored 4/4 exact decks and read 3/4. Drifted starts took 63.395 CPU s and supplied starts took 62.409 CPU s. [Report](../RESTARTREPAIR_20261129.md) |
| 2026-11-29 | 2076 | Full restart repair followed by a re-scout can recover both the move and deck from eight unmarked errors. | At least six of eight pilot sheets qualify, then three of four fresh sheets qualify with controls passing. | Freeze rr2076-v1 with a 1,500 CPU s case cap and seal all eight pilot outputs before grading. | NOTHING for the gate. Four reads in 10,957.567 CPU s. Re-scout omitted two exact moves and presented two more that the score did not select. P20 closed before generation. [Report](../RESTARTREPAIR_20261129.md) |
