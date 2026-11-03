# TIED_ONE clock-only opening solver — step 975, lane 2

Research is complete; final results and scope are recorded below. No Eye packet has been read, hashed or fitted. Start: **2026-11-03T11:59:28Z**; the nonsleeping Mac's UTC elapsed time is charged as awake. The limits are four awake hours, 180 summed machine minutes and no new ladder cell after three awake hours. The active joint_long_964 slot requires one numerical worker; every stage boundary records its read-only status.

The pinned step 970 model uses 83 cards and the alphabet `abcdefghijklmnopqrstuvwxyz `, resetting the deck for each body. Emit at the reader index equal to the current letter plus the previous up to three letters each incremented by one, modulo 27; rotate left one; from clock 3 onward apply the same TIED_ONE action. X is the first 14 sorted readers, Y the first 13 sorted nonreaders; each side's action consists of three adjacent-rank swaps at a cyclic offset. All card labels, the independent circular reader bank and its cyclic origin are unknown. The deck state therefore depends only on the clock.

There are `83/27 * C(55,26)` reader subsets, 27 origins and 182 action parameter pairs. The exact physical-key count is **53,786,383,548,402,665,160**, or **65.5438747921 bits**. The initial labels add 83! possibilities, giving 479.4431754625 bits before observational equivalences. Exhaustive physical-key enumeration is impractical. The native solver binds this key lazily with the pinned 970 exact cyclic-bank dynamic program, reciprocal action domains and finite family domains. It shares a card's trajectory at each clock across every body, propagates ciphertext-card identities against reader-index domains, enforces exact modular window equations on latent letter classes, and selects reader indices by smallest remaining domain. A matching completes unobserved card labels only at a leaf; every body is then re-encrypted from a fresh physical deck.

Stage 0 pins ACTION_FAMILIES, RUNG_DEFINITIONS, FRAMING, BOOKS, pilot and opening inputs and the historical solver sources in `PINS.json`. Step 973 was not published at discovery; no 973 path was read. Only synthetic geometry and step 970 synthetic packets are inputs at this point.

Stage 1 passed. Twenty complete reduced-deck cases exhaust all **8,678,400** key/text tuples and agree with the native clock-reader DFS, including modified-ciphertext cases. These scaled laws use two readers and one swap per side; they check clock/window/label semantics rather than claim a six-swap full-size search. Initial-development full-size native unknown-key whole-text controls recover **2/2 exact texts**, in **20.7213 and 0.588776 seconds**; final-executable timings are given below. Two supplied-key latent runs agree with the unchanged 970 frontend code under owned imports; two reader-only and two action-only whole-text controls also recover all 1,027 characters. Changed glyph, legal I_ARC action outside TIED_ONE, and a physically encoded broken passage are each rejected as UNSAT. `CONTROLS.json` records the exact roles; supplied components do not count as unknown-plaintext recovery.

Stage 2 uses the four historical TIED_ONE opening plants (two 1x, two 2x) at 60, 300 and 900 seconds, plus their four wrong cribs at 60 seconds. The formal solver is frozen before these calls. The cap rule, original input commitments and solver hash are in `CAP_PROTOCOL.json`. Every result is sealed before the evaluator reads pilot answer values. Later stages remain conditional on these results.

All durable task outputs are confined to task-owned `tone975_*`, this note, `results/tied_one_975_20261103/` and `notes/pending/step975_IDEAS_ROWS.md`. Historical files and all shared ledgers are preserved. Python is invoked explicitly as `/Users/vycdev/eyeloop/venv/bin/python`; the login shell does not expose the prompt's promised `python` alias. No package installation is needed.

Engineering scheduler corrections are preserved without gate credit in `ENGINEERING_V1.json` and `ENGINEERING_V2.json`. V1 could spend the global cap on one origin; V2 visited origins but an expired per-origin deadline prevented another round. The final solver resets that deadline between rounds and uses iterative slices of 0.5, 2, 8, 32, ... seconds, retaining only unresolved origins. Its regression reaches the full 20.0022-second cap and starts 34 origin branches. Both corrected full-size controls and all three injected-fault controls pass again. The first task-owned controller was stopped during replacement; unrelated processes and the long job were untouched.


<!-- FINAL975 -->

Final V3 whole-text native controls: 0.396214s/1027of1027characters, 0.584444s/1027of1027characters. These replace the initial development timings for the final executable.

The final cap pilot is sealed and independently recounted. Engineering V1/V2 cells are retained without cap, ladder or gate credit. The final scheduler is the V3 executable in `SOLVER_FREEZE.json`; `SCHEDULER_REGRESSION.json` verifies global-cap exhaustion and origin revisits.

| Cap (seconds) | Rung | ≥98% recovered | Legal keys | Seconds |
|---:|---:|---:|---:|---|
| 60 | 1x | 0/2 | 0/2 | 60.001, 60.001 |
| 60 | 2x | 2/2 | 2/2 | 3.058, 3.422 |
| 300 | 1x | 0/2 | 0/2 | 300.003, 300.001 |
| 300 | 2x | 2/2 | 2/2 | 3.120, 3.431 |
| 900 | 1x | 0/2 | 0/2 | 900.001, 900.001 |
| 900 | 2x | 2/2 | 2/2 | 2.292, 3.281 |

Wrong cribs: **0/4 keys**. Frozen ladder cap: **60 seconds**. Power label: **POWER_PRESENT**. Capped searches remain UNKNOWN for family exclusion.

| Other family, unchanged 970 frontend | 2x status | Build seconds | Verdict at frozen cap |
|---|---|---:|---|
| CYCLE_STENCIL | UNKNOWN | 34.743 | STILL_WALLED |
| BIT_SWITCH | UNKNOWN | 33.727 | STILL_WALLED |
| ROUND_ROBIN | UNKNOWN | 33.189 | STILL_WALLED |

The side-family receipts use the same input, frontend, seed and 60-second enclosing budget as the final frozen allocation. They were generated during the preceding engineering controller and are reused unchanged; no additional tuning or recovery credit is inferred. STILL_WALLED describes this allocation, not an exclusion or a result at a larger cap.


Fresh ladder not started: The power prerequisite passed, but the three-hour cutoff forbids new cells after the unexplained UTC interval. No fresh ladder plants were generated. All five fresh rungs (4x,2x,1x,0.5x,0x+ties) are NOT_RUN, with zero plants generated; L* is unmeasured. REQUEST_DRAFT_975.json prices the remaining ladder at80 machine minutes plus5 minutes for generation/recount/closeout; it is not submitted.

Timing limit: Stage2 producer checkpoint13:00:05.644Z; next returned tool observation15:42:58Z, an unexplained9772.356-second interval. Its cause is UNKNOWN; no power/event/process logs were inspected. The entire interval is conservatively charged as awake. It passed the10800-second new-cell cutoff and is the precise blocker for Stage3, rather than missing data or implementation.


Owner gate and Eye decision: **NOT_RUN_PREREQUISITE_UNMEASURED; NOT_RUN_ZERO_READS_HASHES_FITS**. Fresh-ladder1x/0x qualification is unmeasured; owner gate and Eye run are therefore forbidden by the task sequence. No gate cases or Eye freeze were generated.

Independent recount: **80 sealed outputs, 43 witnesses, 44161 characters**, **0 fresh generating packets** (none were created). RECOUNT_PASS. It uses a separate card-position push replay, independent stencil enumeration and fixed-component, crib, passage and fork checks. Every published recovery numerator and equivalence claim is recomputed. The disclosed first-engineering-run seal issue does not affect any formal solver or gate result.

Checkpoint 2026-11-03T15:46:26.657788+00:00: **226.978 awake minutes; 56.765 summed machine minutes**. Machine charges include serial solver/controller wall times and conservative build/administration reserves; this is not an OS CPU-time measurement. One numerical worker throughout; no long job was submitted or modified. No new ladder cell starts after three awake hours.

No unknown readable text appeared. The only readable recoveries are synthetic source texts. No Eye packet was read, hashed or fitted.

Runtime containment qualification: initial shell compiler commands inherited the ambient macOS TMPDIR; compiler-internal temporary containment was not verified. All durable task outputs and Python runtime temporary/cache files are repository-local. No compiler temporary artifacts were retained or inspected outside the repository. No private fixture, historical Eye answer, game/save/login, external contact/post, global installation, system/power change or event-log access occurred. Only this task's own first controller was stopped. Shared ledgers, research maps, 973/974/964 paths and historical source/receipt bytes were not edited.

Reproduction: use Python3.12 with Z3 and clang++17. From a clean ignored output area with the pinned970 generated inputs present, run `tone975_build.py`, compile `tone975_solver.cpp` with `TMPDIR=$PWD/results/tied_one_975_20261103/generated/tmp`, then run `tone975_controls.py`, `tone975_pilot.py`, conditionally `tone975_ladder.py`, and `tone975_recount.py`. The reduced audit is `tone975_tiny.cpp`. Existing seals are never overwritten: use an isolated clean checkout or a separately owned output directory. Public source URLs, seeds, all bulk output hashes and source hashes are preserved in the compact receipts and SHA_MANIFEST.
