# Step 1708 · EXACTHIT57

The solver repaired all six wrong used rows in the archived 57-card Finnish practice puzzle and replayed all nine messages exactly. It passed three of four fresh starts and ruled out a repair through six changes for the matched shuffle.

| Idea | Test | Result |
| --- | --- | --- |
| 1708-EXACTHIT57-CHECK | Compare bounded enumeration and bounded SAT with brute force at 7, 9 and 11 cards and replay archived starts. | PASS. Both methods agreed on exact key sets at every bound 0–6 across 16 row subsets and 2,253,959 legal move tuples. Finnish first-choice replay reproduced 488/1,027 and the 43-card English regression freed rows 21 and 24. |
| 1708-EXACTHIT57-PILOT | Diagnose four fresh Finnish practice starts with four, five, six and six corruptions after publication. | PASS. Three exact certificates in 161.60, 250.71 and 413.54 search seconds. The other six-row case capped with a proved lower bound of six. |
| 1708-EXACTHIT57-MAIN | Repair archived 57-card Finnish and test its suffix shuffle and the English start at the same six-row bound. | PASS. Finnish freed rows 3, 4, 9, 12, 17 and 20 and certified all 1,027 characters in 386.70 search seconds. The shuffle and English each proved a lower bound of seven. |
| 1708-EXACTHIT57-83 | Measure a lower bound on wrong rows for the retained 83-card Finnish first choice. | LOWER BOUND 7. The 72-core proof took 199.21 worker seconds. Grading found 15 wrong used rows out of 20. |

[Report](../EXACTHIT57_20261123.md)
