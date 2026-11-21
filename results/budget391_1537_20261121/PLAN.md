# BUDGET391 · Step 1537

This is a development replay of opened synthetic cases for L1249 with 29 cards and supplied floor readers. Every packet has 391 known letters across nine messages and 1,027 total letters. The primary root is step 1528's fresh EN1, which had no certificates in either union arm. Its sealed root SHA-256 is `31753ea755b12390ee450b5d7d240006dd3f266d183a34f01f497fc34e062c03`. The second-seed test uses step 1528's fresh EN0 and compares with step 1535's seed-1409 EN0 result.

| Stage | Case | CaDiCaL seed | Awake cap |
| --- | --- | ---: | ---: |
| 0 | Provenance, supplied EN1 key, legal wrong move, retained 1535 certificate and opened FI0 pilot | 1409 | 1,800 s total, including 600 s for the pilot |
| 1 | Sealed-panel EN1 miss | 1409 | 4,200 s |
| 2 | Matched EN1 suffix shuffle | 1409 | 1,500 s, or 900 s if needed |
| 3 | Sealed-panel EN0 miss | **1537** | 4,200 s, reduced to fit the time left |

Keep the step 1535 controller and frozen E+P engine, native solver, score tables and C1 byte-identical. The English plants stop at the first of the time cap, 1,200 seconds after the first certificate, or 400 distinct certificates. The pilot and shuffle use their own caps and the same 400-certificate ceiling. Step 1528's archived shuffle is paired with EN0. Generate the EN1 shuffle with the same suffix-shuffle function and fixed seed **1537002**, preserving each prefix and each suffix multiset. Use one child at a time, with a 4 GiB RSS watchdog and a 6 GiB minimum free disk at launch. Reserve 240 seconds for closeout and reduce Stage 3 first. A failed precheck or pilot stops the run.

Replay every certificate and require a C1 selection of at least 1,007 correct letters with exact nine-message re-encryption and zero wrong picks. Report the first SAT model, first certificate, pool size, pool best and C1 grade. The shuffle must yield no C1 selection. Report any legal or readable shuffle candidates.

EN1 at 98% with a silent shuffle gives an opened development count of 3 of 4 under the long cap. That result recommends a newly sealed, fresh bilingual 391-letter gate at 4,200 seconds per root after LONG31. If EN1 falls short, the longer-budget explanation has failed for both English roots at seed 1409 and 391 rests until step 1534 or 1536 provides a remedy. A passing EN1 with an active or unevaluable shuffle does not meet the recommendation rule. The alternate EN0 seed is evaluated separately. An EN0 rescue at 98% would suggest testing a seed portfolio for a later gate. This replay earns no gate credit.
