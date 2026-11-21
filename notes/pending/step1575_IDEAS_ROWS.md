# Step 1575 MOVEPIN83

At 43 cards, five frequent move rows let the solver replay all nine supplied English practice messages in 114.49 seconds, while giving it all the reset names reached the time cap. At 83 cards, the compact solver fit within the memory limit and replayed the messages in 52.51 seconds with all the move rows supplied, while five rows and all reset names each reached the cap.

| Step | Idea | Test | Result |
|---|---|---|---|
| 1575-MOVEPIN43 | Identify whether true reset names or move rows remove the 43-card English time bottleneck | Frozen untied E+P with full text and floor readers. Timed assumptions for names, frequent rows, rare rows and all rows, plus wrong rows and a shuffled-text null. | Tier 1, MOVES-WALL. Five frequent rows, four beyond identity, certified in 114.49 s. Two frequent rows, ten rare rows and all names capped at 600 s. All rows certified in 46.61 s. Both controls were UNSAT. [Report](../MOVEPIN83_20261121.md) |
| 1575-MOVEPIN83 | Check if the 43-card move-row result carries to the compact 83-card formula | Full text and floor readers. All rows first, then five frequent rows and all names on separate 900 s compact searches. | Tier 1, NO-UNLOCK among tested partial arms. All rows certified in 52.51 s at 2.34 GiB. Five rows and all names capped at 3.97 and 4.04 GiB. [Report](../MOVEPIN83_20261121.md) |

| Cards | Crib | Oracle part for first exact nine-message certificate | Budget |
|---:|---:|---|---:|
| 43 | Full 1,027, floor readers | Five most frequent rows, four new; 114.49 s | 600 awake s per arm |
| 83 | Full 1,027, floor readers | All move rows, smallest successful supply tested; 52.51 s | 900 awake s per arm, 5 GiB watchdog |
