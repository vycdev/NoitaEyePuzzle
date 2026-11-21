# Step 1545 · FASTEP29

CaDiCaL search consumed 95.76% of the native 400 EN1 profile, and the rebuild reproduced readable synthetic English and Finnish. The same 400 EN1 certificate arrived 1.49× faster after correcting for the measured load, below the 2× target.

| Date | Step | Tier | Hypothesis and test | Verdict | Budget | Receipt |
| --- | ---: | ---: | --- | --- | --- | --- |
| 2026-11-21 | 1545 | 1 | Profile the frozen native 400 EN1 search and measure a controller-free reference on the same ordered formula. | Search 572.17 s, setup 19.60 s, controller and C1 3.55 s, process and transfer 2.19 s. The raw call cadence matched 200 calls at 469 conflicts/s. Five supplied keys were SAT and the prefix-preserving wrong row was UNSAT. | 600 s native profile and 200 raw matched calls. | [Profile](../../results/fastep29_1545_20261121/PROFILE.json) |
| 2026-11-21 | 1545 | 1 | Compare a trace-preserving compiler rebuild against native E+P on opened synthetic roots. | Same first witnesses on all three roots, 1,278 matched P1 calls, 1,371 matched 400 EN1 calls, and 10/10 brute-force toys. First certificate native/rebuild times were 79.13/80.16 s on P1, 2,892.33/1,230.91 s on 400 EN1 and 3,664.84/1,808.95 s on 1528 EN1. C1 read 1,027/1,027 in all four runs with zero wrong picks. The 400 EN1 load-adjusted 1.49× missed 2×. | L1249, supplied floor readers, 29 cards. Two 600 s caps at 360 known, 2,900 s at 400 known and 3,700 s at 391 known. | [Report](../FASTEP29_20261121.md) |
