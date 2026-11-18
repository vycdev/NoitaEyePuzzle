# BANKEXACT · step 1415

**Bridge banks gave no practical advantage in the paired EN_c pilot.** The banked and unrestricted searches reached the same planted depth in 600 seconds and produced zero certificates. The frozen stop rule left the quarter-known comparison untested. Readable English appeared in the supplied-move control, which recovered all 1,027 characters and re-encrypted all nine messages. [Pilot](../results/bankexact_1415_20261118/STAGE2.json) · [Control](../results/bankexact_1415_20261118/SINGLETON.json)

## Paired EN_c pilot

Both searches used 385 known characters, unknown initial names and supplied readers. The banked arm constrained each letter to Bridge rows, with the full legal list for flagged row 14. Planted depth counts expanded states compatible with the whole planted key. Queue rank is one-based at the cap.

| Arm | Nodes | Nodes/s | Planted depth reached | Queued depth / rank | Certificates | R2 / guarded R0 |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| Bridge and open row 14 | 25,996 | 43.33 | 7 | 8 / 35 | 0 | Abstain / abstain |
| Unrestricted | 25,980 | 43.30 | 7 | 8 / 39 | 0 | Abstain / abstain |

Bridge removed 3,899 of 87,257 move rows before applying the known prefixes. Both arms retained the same 56,421 rows after initial propagation, with matching counts for every letter and identical masks for all 812 forward key cells. Open row 14 accounted for 44,184 of those rows. All 25,979 unrestricted branch records match the banked prefix byte for byte, and both arms pruned zero queue states. Each arm fixed at most 94 key cells and two complete move rows along the planted path. [Audit](../results/bankexact_1415_20261118/AUDIT.json)

The pilot required a banked certificate or at least four extra planted branch levels. The gain was zero. Quarter-known English and Finnish in both arms, EN_a and the matched quarter-known null stayed unrun. The 600-second result leaves quarter-known recovery undetermined. [Freeze](../results/bankexact_1415_20261118/FREEZE.json) · [Stop receipt](../results/bankexact_1415_20261118/STAGE3.json)

## Verification and closeout

The stock rebuild matched the 1412-pinned binary byte for byte and reproduced all 5,000 revealed branch records. Enabling full per-letter domains reproduced the same 5,000 records. All four plants independently re-encrypted 36 messages and 4,108 characters. Four seven-card checks matched brute force over 40,320 tested key tuples, including the excluded planted move. Singleton domains on EN_c yielded one exact certificate, returned by both graders. Forcing the wrong legal move on row 14 was unsatisfiable. [Stage 0](../results/bankexact_1415_20261118/STAGE0.json) · [Stage 1](../results/bankexact_1415_20261118/STAGE1.json)

The build and settings reached origin at `f7d69b2fc` before any full-size decode. A missing Python import interrupted grading after the pilot children exited. The corrected grader replayed the hash-pinned outputs with the frozen rules and zero new solver calls. The two pilots averaged 1.77 active CPU cores together. The task started at 12:00:25 UTC with 74.77 GiB free, and every child launched above 74.38 GiB. All 16 children, including 11 decoder calls, were reaped. All inputs were synthetic practice, with zero recovery-gate credit. [Runtime correction](../results/bankexact_1415_20261118/GRADING_RUNTIME_FIX.json) · [Closeout](../results/bankexact_1415_20261118/STAGE4.json)

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | ---: | --- | --- | --- | --- | --- |
| 2026-11-18 | 1415 | Fast exact decoder, Bridge and open row 14 | L1249, 29 cards, names unknown, readers supplied | 385/1,027 | Both arms reached planted depth 7 with zero certificates. Quarter-known runs stopped at pilot. | 600 s per arm, two workers |

NEXT: Test splits chosen by legal move support counts in a paired 600-second EN_c pilot.
