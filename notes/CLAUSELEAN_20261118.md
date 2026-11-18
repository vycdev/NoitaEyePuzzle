# CLAUSELEAN · step 1420

**Readable synthetic English appeared in two main runs.** R2 returned EN_c at 1,025 of 1,027 and guarded R0 returned 1413 en1 exactly. All four 3/8 plants produced certificates below 4 GiB. Each selector cleared 98% on one of four, short of the handoff. Both quarter pools were empty.

## Results

Scores count correct letters out of 1,027. Full replay of both legal keys certifies equivalence across all nine ciphertexts. A selected return needs 1,007 correct letters.

| Case | Known | Elapsed / peak | Pool | First / best | R2 / guarded R0 | Stop |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| EN_a pilot | 385 | 351 s / 2.242 GiB | 50 | 966 / 999 | abstain / abstain | text limit |
| EN_c | 385 | 1800 s / 3.999 GiB | 43 | 1025 / 1026 | 1025 / abstain | time |
| EN_a | 385 | 494 s / 2.289 GiB | 50 | 966 / 999 | abstain / abstain | text limit |
| 1413 en1 | 385 | 1800 s / 3.390 GiB | 9 | 1027 / 1027 | abstain / 1027 | time |
| 1413 fi0 | 385 | 1800 s / 2.931 GiB | 11 | 817 / 1005 | abstain / abstain | time |
| Q25_FI | 253 | 1061 s / 4.045 GiB | 0 | — | abstain / abstain | memory |
| Q25_EN | 253 | 2399 s / 2.152 GiB | 0 | — | abstain / abstain | capped |
| 1400 3/8 null | 385 | 231 s / 2.187 GiB | 0 | — | abstain / abstain | unsat |
| 1410 quarter null | 253 | 1199 s / 1.995 GiB | 0 | — | abstain / abstain | capped |

Both nulls abstained. EN_a passed the pilot’s 3 GiB rule. Q25_FI rejected two models on replay at 271,472 conflicts. Q25_EN reached 445,876 conflicts without a complete proposal. [Pilot](../results/clauselean_1420_20261118/PILOT_EN_a.json) · [Main results](../results/clauselean_1420_20261118/STAGE3.json)

## Memory and exactness

The adaptive layout uses binary prefix transport with direct clauses at forced glyph positions above the 1,450 MiB estimate and at most 40% known. EN_a’s initial clauses fell from 7,071,363 to 3,858,827 (45.4%). EN_c saved its compatibility certificate at 3.42 GiB before compact routing began, then hit the watchdog at 473 seconds. The main EN_c run used compact routing on 47 transitions.

Shares estimate submitted storage at 300 seconds. The searches reached different depths. Learned shares count live clauses, and peak RSS is measured separately.

| Case | Prefix deck | Prefix transport | Suffix routing | Suffix transport | Key and emissions | Replay | Blocking | Learned | Peak GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EN_c | 9.07% → 20.23% | 33.97% → 75.74% | 36.67% → 0.00% | 18.47% → 1.03% | 1.82% → 3.00% | 0.00% → 0.00% | 0.00% → 0.00% | 0.009% → 0.084% | 2.17 → 3.17 |
| EN_a | 12.10% → 16.23% | 51.57% → 31.27% | 22.43% → 33.14% | 11.76% → 16.47% | 2.13% → 2.89% | 0.00% → 0.00% | 0.02% → 0.00% | 0.034% → 0.363% | 2.52 → 2.40 |

Both stock hashes and all 54 planted replays matched. The seven-card toys matched brute force at two and four texts. The 7/16 empty pool matched the stock key and counters. The freeze reached origin before the pilot. [Exactness](../results/clauselean_1420_20261118/STAGE1.json) · [Clause profile](../results/clauselean_1420_20261118/CLAUSE_PROFILE.json) · [Freeze](../results/clauselean_1420_20261118/FREEZE.json)

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | ---: | --- | --- | --- | --- | --- |
| 2026-11-18 | 1420 | Adaptive compact CaDiCaL | L1249, 29 cards, python-sat 1.9.dev17 | 385 or 253 of 1,027 | 1/4 per selector at 3/8 and 0 quarter certificates | 900 s pilot, 1,800 s at 3/8, 2,400 s at quarter, 1,200 s nulls, 4 GiB per child |

The run started at 13:56:06 UTC with 66.38 GiB free. Stage 4 finished at 10,851 awake seconds. All inputs were synthetic. [Bulk manifest](../results/clauselean_1420_20261118/BULK_MANIFEST.json)
