# Prefix release on fresh Finnish W4 decks · Step 1937

**The prefix stage stopped all three frozen-reader misses. The replacement read 0/4 held-out decks at 480 direct letters.** Supplying the 32-cell planted state let the frozen reader finish two of the three development misses. The third still capped in the frontier.

## Frozen reader and planted-state split

Intake began at 15:29:21 UTC. The 13 frozen source digests and both native binaries matched commit `7bd0ba818`. The known FA key replayed all nine messages. Eight Finnish books passed edition, title, raw hash and normalized hash checks against 43,535 origin records and the lane 1 rehearsal records. All eight decks were drawn before solving. A generator wrapper retry preceded the accepted draws. [Intake](../results/prefixfresh_1937_20261127/STAGE0.json) [Source audit](../results/prefixfresh_1937_20261127/SOURCES.json) [Draws](../results/prefixfresh_1937_20261127/DRAWS.json)

| Development deck | ff1930-v2 at 480 direct letters | Solver CPU s | Planted rows missing from Arm A / single-row replay misses |
| --- | --- | ---: | ---: |
| D1 | Read 1,027/1,027 | 7.186 | 9 / 0 |
| D2 | All three prefix menus refuted | 2.663 | 18 / 13 |
| D3 | All three prefix menus refuted | 1.917 | 18 / 10 |
| D4 | All three prefix menus refuted | 2.475 | 9 / 2 |

D1–D4 had 586, 607, 602 and 588 supplied letters after copy ties. The first rung spanned every message and excluded no planted occurrences. D2’s d=6 cutoff excluded two withheld row-6 cells at zero-based coordinates (1, 7) and (8, 107). D4’s full proposal union restored row 17 and still missed row 6 under single-row replay. Each D audit lists the withheld cells and missing rows. [Baseline](../results/prefixfresh_1937_20261127/STAGE1.json)

All three failed decks read 1,027/1,027 given their first-rung planted state in 0.045 solver CPU seconds total. Those prefixes reached the message ends, giving the frontier every move that was exercised. With the state supplied from 32-cell prefixes, D2 and D3 still read exactly. D4 reached 300 CPU seconds in the frontier with row 6 as the initial choice and no finish attempt. The shorter split took 300.033 CPU seconds. [First-rung split](../results/prefixfresh_1937_20261127/STAGE2.json) [32-cell D4](../results/prefixfresh_1937_20261127/POWER_D4.json)

## Replacement prefix

pr1937-v1 admits all letters at withheld cells. A failed route or SAT core can release a row to every W4 move with at most four moved positions. The early-to-late depth schedule was 32, 64, 96 and full length, with at most four releases. The downstream binaries and handoff policy were inherited from ff1930-v2. The replacement matched exhaustive enumeration in 72 scopes across 24 toys and recovered a witness after releasing a missing row in 16 toys. On D it read D1 only. D2 and D3 ran out of releases, and D4 stopped at the frontier after recovering a short prefix. This took 1,374.189 solver CPU seconds. Freeze `a01619b13` reached origin before held-out menu preparation. [Toy checks](../results/prefixfresh_1937_20261127/TOYS.json) [Development](../results/prefixfresh_1937_20261127/STAGE3.json) [Freeze](../results/prefixfresh_1937_20261127/RELEASE_FREEZE.json)

## Held-out panel

All ten decisions were pinned before grading. Each case had a 1,500 CPU-second allowance. The three capped shuffles reached the prefix sublimits. The T2 shuffle was refuted within the released menus. The four shuffles returned no legal key, and the panel had zero full W4 shuffle refutations. [Decisions](../results/prefixfresh_1937_20261127/STAGE4_SEALED.json) [Grades](../results/prefixfresh_1937_20261127/STAGE4.json)

| Plant | Plant outcome | CPU s | Matched shuffle outcome | CPU s |
| --- | --- | ---: | --- | ---: |
| T1 | Frontier handoff conflict | 564.328 | Prefix capped | 723.602 |
| T2 | Restricted menu refuted at release cap | 361.666 | Restricted menu refuted at release cap | 362.279 |
| T3 | Frontier handoff conflict | 596.693 | Prefix capped | 720.324 |
| T4 | Frontier handoff conflict | 443.206 | Prefix capped | 720.353 |

The T1, T3 and T4 handoffs matched 67, 73 and 83 planted reset slots out of 83. T4 fixed two moves that differed from the plant, in rows 3 and 22. FA-480 and FB-480 read 1,025 and 1,019 of 1,027 letters in 250.813 and 776.767 CPU seconds. Both re-encrypted all nine messages, certifying every difference. The panel used 5,520.031 solver CPU seconds. This opened synthetic result supplies no sealed-panel or owner-gate credit. [Handoff audit](../results/prefixfresh_1937_20261127/HELD_HANDOFF.json)

None of S1–S4 returned a key that re-encrypted all nine messages and agreed with every supplied letter. The archived check targeted 600 CPU seconds per case. The watchdog undercounted Mach ticks. S1 exited with an inherited backbone cap exception after a partial prefix and had a corrected last process-tree sample of about 634 CPU seconds. S3 used 609.581 solver CPU seconds. The primary panel's maximum recorded solver time was 776.767 seconds. [Archived replay check](../results/prefixfresh_1937_20261127/S_CHECK.json) [Meter calibration](../results/prefixfresh_1937_20261127/CPU_METER.json)

Menu preparation used 3,925.181 CPU seconds for D and 3,918.378 for T, separate from the reader. Cleanup removed 703.9 MiB of regenerable proposal work and kept 424.5 MiB, including the frozen binary and source pins, deck inputs, seeds, final menus and witnesses for replay. [Retention](../results/prefixfresh_1937_20261127/RETENTION.json)
