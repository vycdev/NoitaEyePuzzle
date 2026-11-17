# CRIBRECALL — step 1391, November 17, 2026

**The crib line rests at 7/16.** On en1, the propagation-pruned character beam put the true continuation in its top 20 once and the dictionary twice across nine boundaries. The threshold was five. All true continuations survived both propagators. Readable synthetic English was reproduced in the supplied-key control. The recall threshold stopped the unknown-key decoding stage.

**PORTFOLIO failed the fresh 7/16 gate at 2/4.** Both Finnish plants were already sealed at 1,027/1,027 with legal exact re-encryption. All three null restarts stayed unaccepted and unreadable. The continuation spent 45 English restarts and returned 44 endpoints. One startup race spent fresh0_en restart 9 before search. Every listed output and seal matched its path, size and SHA-256. The unchanged acceptance rule, which requires a legal certificate, exact re-encryption and a suffix score of at least −2.46, accepted neither English plant after 30 allotted restarts each. The job wrote durable seals. This run committed their hashes, then the input-only verdict, before opening either English answer. The report-only best projected scores over all verified restarts were **631/1,027 (61.44%)** for fresh0_en and **788/1,027 (76.73%)** for fresh1_en.

**Controls and methods.** The en1 known-key replay reproduced and re-encrypted all nine messages. Seven-card brute force covered 102,966 keys and 14 complete toy continuations. The true toy words survived both proposers, and every rejected word or prefix was inconsistent with the exact enumeration. The toy dictionary was made exhaustive during setup. The timing pilot agreed with the original propagator on 45 paired probes at 0.5, 1 and 2 s. We froze 256 calls per boundary per arm, using 0.5 s for C and the original 10 s for D. C ranks each character with frozen order-5 S and propagates after adding it. D ranks word bigrams with unigram backoff from 12 public works, checked against every development work by registered aliases and pinned files. Both use the 1390 framing, which closes the current word if needed and then reads through the next trailing space.

| Case | True survival C / D | Ranked top 20 C / D | LM only C / D | Shuffled and filtered C / D | True survivor ranks C / D |
|---|---|---|---|---|---|
| en1 | 9/9 / 9/9 | 1/9 / 2/9 | 1/9 / 0/9 | 0/9 / 0/9 | b4: 2 / b4: 8, b7: 12 |
| en0 | 9/9 / 9/9 | 1/9 / 2/9 | 1/9 / 1/9 | 0/9 / 0/9 | b7: 1 / b5: 18, b7: 1 |
| fi0 | 9/9 / 9/9 | 2/9 / 2/9 | 1/9 / 2/9 | 0/9 / 2/9 | b6: 1, b8: 19 / b6: 1, b8: 2 |

Unlisted ranked continuations were absent from the survivor lists. The LM-only control retains the same completed proposals. An independent C beam with the same budget and propagation disabled scored 1/9 on each case. D refuted 1,518 of 1,792 en1 guesses and had no dictionary completion at two en1 boundaries. D reused completed root decisions for the matched shuffle. The primary arms had zero caps. A single call capped in the shuffled Finnish C control. All 27 lists were committed before comparison. **Zero Stage B2 decodes and no fresh gate handoff.**

| Date | Step | Solver | Version | Known | Result | Budget |
|---|---:|---|---|---|---|---|
| 2026-11-17 | 1391 | S character beam and public-work dictionary with propagation | L1249, 29 cards, unknown names, supplied readers | 7/16, 449/1,027 | PORTFOLIO FAIL 2/4. en1 C 1/9, D 2/9. | 256 calls per arm and boundary, 0.5 s C and 10 s D |

Started 2026-11-17 22:23:55 UTC. All trials used synthetic fixtures. Two filename-only discovery commands enumerated `results/` more broadly than allowed. Subsequent reads used named paths. The copy, clocks, corpus pins, ranks and stage receipts are indexed in [the reproduction guide](../results/cribrecall_1391_20261117/REPRODUCE.md).

NEXT: Test frozen 1378 and R2 on fresh 29-card synthetic plants with one extra known character per message to measure whether a small prefix increase improves recovery.
