# Step 1534 · SATPORT29

Three different SAT backends found legal texts for two prior 29-card synthetic search misses, with a best of 856 out of 1,027 letters and an empty pool on the third miss. MapleChrono and Glucose kept both known hits exactly, all three shuffles were UNSAT, and C1 made no wrong picks.

| Date | Step | Tier | Hypothesis and test | Verdict | Budget | Receipt |
| --- | ---: | ---: | --- | --- | --- | --- |
| 2026-11-20 | 1534 | 1 | Export the complete frozen L1249 E+P clauses and test whether alternative SAT backends can recover three 29-card floor-reader synthetic misses while retaining two hits and rejecting the matched shuffle. | NOTHING at 98%. Kissat, MapleChrono and Glucose certified legal texts on 391 EN0 and 360 P3, with best scores 856 and 802 overall. All three were empty on 400 EN1. MapleChrono and Glucose kept both hits exactly. Zero wrong C1 picks, three UNSAT shuffles and no 3× speed lead. | 600 s for pilot and hits, 1,200 s for main misses and shuffle, 400 texts and 4 GiB per worker. | [Report](../SATPORT29_20261120.md) |
