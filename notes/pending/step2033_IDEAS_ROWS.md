# Step 2033 · Schedule landscape with the move supplied

On four practice sheets, the score rose as schedules moved away from the planted one, and all 1,800 tested schedules had a legal change that lowered both the score and the distance. Starting from random schedules, the annealer recovered zero of four schedules or decks and produced no readable text.

| Test / tier | Hypothesis | Method | Result |
| --- | --- | --- | --- |
| 2033 score and updates / 1 | A full schedule and supplied move can be graded quickly with zero reserved for exact replay. | Check the incremental score against a physical deck/bank oracle on 24 toys and replay the truth on all eight practice sheets. | **PASS.** The oracle and scorer agreed on all 3,223 candidate schedules, including 66 legal ones. The exact fit recovered 8/8 decks at supplied truth. Incremental scoring took 0.82–0.87 ms CPU per evaluation. [Intake](../../results/schedland_2033_20261128/STAGE0.json) |
| 2033 schedule landscape / 1 | Legal schedules near the truth have lower scores and downhill steps. | Freeze a draw of 50 legal schedules per distance and 50 uniform legal schedules on each of four sheets. Exhaust closer legal neighbors when no descent is found. | **Gate L passed 4/4.** Median scores increased through 128. Every bin had 50/50 descents. At truth, random and 12/16 wrong moves scored 402/234 in EN1 and 206/128 in FI1. [Landscape](../../results/schedland_2033_20261128/LANDSCAPE.json) |
| 2033 random-start search / 1 | A frozen local search can follow the score to a legal full replay from a random schedule. | Alternate unrestricted and banded annealing on four holdback plants and three controls. | **G1 failed.** Best plant V values were 2, 2, 4 and 1, still 162–209 decisions from truth. W4, shuffle and wrong-move controls reached 1, 2 and 2. No zero, no read and Stage 3 stayed gated. [Report](../SCHEDLAND_20261128.md) |

| Date | Step | Solver | Supplied | Known letters | Result | Budget |
| --- | --- | --- | --- | ---: | --- | --- |
| 2026-11-28 | 2033 | sl2033-v1 exact-zero replay and simulated annealing | Separator16 move, unit advance, native opening ties and language label | 0 | 0/4 schedules or decks recovered, 0/3 controls scored zero, no reader attempts. | 1,200 CPU s per case, 8,400.009 G1 CPU s, two workers. [Tracked row](../../results/schedland_2033_20261128/TRACKED_ROW.json) |

NEXT: Test a graded full-bank violation score on fixed-density synthetic schedules.
