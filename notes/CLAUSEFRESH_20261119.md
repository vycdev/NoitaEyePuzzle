# CLAUSEFRESH · Step 1453

**The primary frozen C1 union passed two of four opened practice plants.** It returned en1 and fi0 at 1,027/1,027. The clause engine produced a qualifying en1 certificate at 1,024, and TAILENC supplied the exact return. The best fi1 repair reached 1,002, five letters short of the 1,007 threshold. No readable Eye text appeared. [Primary union](../results/clausefresh_1453_20261119/STAGE3.json)

| Opened plant | Clause records / best | TAILENC records / best | Clause-side C1 | Archive best retained / C1 | Primary union C1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| en0 | 0 / — (1451 pilot) | 0 / — | Abstain | — / abstain | Abstain |
| en1 | 400 / 1,024 | 72 / 1,027 | 1,027 | 980 / abstain | 1,027 via R2 |
| fi0 | Deferred to coverage | Deferred to coverage | — | 1,027 / 1,027 | 1,027 via guarded R0 |
| fi1 | 265 / 1,001 | 5 / 1,002 | Abstain | 977 / abstain | Abstain |

The counts include saved repair incumbents. The 72 en1 repair records cover 21 distinct texts, and the five fi1 repair records cover two. Every retained key was legally replayed over all nine messages. The planted keys reproduce the same ciphertext, certifying each residual position. Archived evictions retain scores and digests. The union verified that every unavailable distinct text fell below the decision window. [Search and repair](../results/clausefresh_1453_20261119/STAGE1.json)

| Opened plant | Clause R2 spread / fourgram | Archive R2 spread / fourgram | Union R2 spread / fourgram |
| --- | ---: | ---: | ---: |
| en0 | — | — | — |
| en1 | 2 / −1.978 | 48 / −2.339 | 2 / −1.978 |
| fi0 | — | 205 / −4.224 | 205 / −4.224 |
| fi1 | 77 / −2.648 | 32 / −2.891 | 82 / −2.594 |

R2 permits a spread of 20 and uses the −2.46 fourgram floor. Guarded R0 uses that floor, a strict score margin above .005332, and worst-message floors of −3.606 English and −3.249 Finnish. The primary fi0 guarded R0 return had a 2.473473 margin, −1.911 fourgram and −2.390 worst message. Pooling preserved both single-engine passes. [Decision checks](../results/clausefresh_1453_20261119/STAGE3.json)

At the 600-second observation, en1 had already reached its 400-text cap at 584.48 seconds with 1,018 complete models and at least 667 fixed move cells. fi1 had 58 certificates, 559 models and at least 551 fixed cells. The cell counts include only fully fixed rows. The en0 miss was at search. fi1 missed at repair after search topped out at 1,001. The 25 residual differences on the best fi1 repair are all in message 7. Its whole-message-7 release had an exact planted exterior and hit the 4 GiB watchdog. The 32-letter release had three fixed exterior errors, so its accuracy ceiling was 1,024. [en1 observation](../results/clausefresh_1453_20261119/EN1_600.json) · [fi1 observation](../results/clausefresh_1453_20261119/FI1_600.json) · [fi1 repair audit](../results/clausefresh_1453_20261119/FI1_REPAIR_DIAGNOSIS.json)

Both controls had full allocated budgets and zero certificates. The matched null finished UNSAT in 1,142.66 seconds. The en1 control shuffled each hidden ciphertext suffix with seed 1453, preserving its known prefix, symbol multiset and absence of adjacent doubles. It reached the memory watchdog at 1,752.78 seconds. Neither had a leader for repair. C1 abstained on both and on all four scoring-only scrambled unions, including the empty en0 pool. [Control receipts](../results/clausefresh_1453_20261119/STAGE2.json)

## Oracle and coverage

Supplying 16 planted moves from the first known prefix gave en0 one legal certificate in 29.10 seconds, after six complete models. It matched 960/1,027 and replayed all nine messages. The key used the planted initial deck and matched 22 of 27 planted move rows. The supplied moves let the same encoding reach a legal certificate quickly. The oracle certificate was excluded from the union. [Oracle receipt](../results/clausefresh_1453_20261119/STAGE4_ORACLE.json) · [Key comparison](../results/clausefresh_1453_20261119/ORACLE_KEY_COMPARISON.json)

The optional fi0 run produced four clause certificates and nine repair records. Both reached 1,027. The nine repair records repeat one text. Clause-only C1 selected the exact text via guarded R0. Its R2 spread was 222 with a −1.911 fourgram. With the archive added, the spread was 205 with a −4.224 fourgram and guarded R0 selected the same exact text. The expanded union stayed at 2/4, preserved the single-engine passes and kept every control clean. The 3/4 handoff threshold remained unmet. [Coverage run](../results/clausefresh_1453_20261119/STAGE4.json) · [Expanded union](../results/clausefresh_1453_20261119/STAGE4_FI0_UNION.json)

The run began at 05:52:08 UTC with 97.66 GiB free. The frozen bytes and both 1451 development checks matched. The local 1451 directory held only the derived en0 pilot input, so the opened inputs and answers were copied from the already graded lane 3 archive using their original pins. The first preflight counted the grading export as retained-only and was corrected to verify all its ordinals. The original combined union audit reached its 240-second cap. Its replays completed in separate timed children under the same C1, with the first failure retained. The initial filename listing covered the results tree. Content reads used named practice and receipt paths. Solver work ended after 7,710 measured awake seconds with all children reaped. [Preflight](../results/clausefresh_1453_20261119/STAGE0.json) · [Replay amendment](../results/clausefresh_1453_20261119/UNION_AUDIT_RETRY.json) · [Bulk hashes](../results/clausefresh_1453_20261119/BULK_MANIFEST.json)

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | ---: | --- | --- | --- | --- | --- |
| 2026-11-19 | 1453 | fg1412 + clause and TAILENC under frozen C1 | L1249, names unknown, 29 cards | 3/8 (385 / 1,027) | Primary and expanded unions 2/4 at 98%, clean controls, no handoff | fg1412 14,400 s archive + clause 1,800 s + TAILENC 1,200 s per full case |

NEXT: Test a 4 GiB-bounded whole-message-7 repair on the retained fi1 leader against the 1,007-letter target.
