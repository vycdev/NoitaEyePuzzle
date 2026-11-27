# Reset-supplied W4 split · Step 1916

**No readable text appeared.** FA-480 capped at 299.025 solver CPU seconds with the starting deck and all 104 true changed positions supplied. The frozen circuit did not find a first jointly consistent set of permutations. The planted key replayed all nine messages. The cap leaves the search unresolved. [Decision](../results/resetsite_1916_20261127/rs1916_P_FA-480_DECISION.json) · [Replay grade](../results/resetsite_1916_20261127/rs1916_P_FA-480_GRADE.json)

| Arm | Deck | Result | Solver CPU s | Position recall |
| --- | --- | --- | ---: | --- |
| P | FA-480 | Capped | 299.025 | 27/27 rows, 104/104 sites supplied |
| P | FA-360 | Gate closed | — | — |
| P | FB-360 | Gate closed | — | — |
| P | FA-360, random reset | Gate closed | — | — |
| P | FA-360 shuffle | Gate closed | — | — |
| H, 13 most frequent rows | FA-360 | Gate closed | — | — |
| H, 14 least frequent rows | FA-360 | Gate closed | — | — |
| rs1916-v1 | All plants and both controls | Gate closed before build | — | — |

The native circuit kept its translation of card paths into SAT. Unit clauses pinned the active slot indices and a clause fixed each row's width. One row was identity and the other 26 each had exactly four positions, leaving nine derangements per mutable row before the read constraints. The 60-second pilot consumed 59.002 CPU seconds and found no model. It projected 1.14 million conflicts from constant throughput. The continuation reached 1.86 million conflicts, with no model and no replay-triggered hidden reads. The bottleneck was already present when coupling the permutations to the known and copied reads. The circuit had 14,823 card transports across the shared prefix tree to enforce 510 known-read edges. Construction took 15.227 CPU seconds. [Freeze](../results/resetsite_1916_20261127/rs1916_ORACLE_FREEZE.json) · [Pilot](../results/resetsite_1916_20261127/rs1916_P_FA-480_PILOT.json)

FA-480 ran first under the frozen stop rule. Its cap closed both remaining P plants, both controls, the frequent/rare split, and the position-inference build and run. The oracle sizes were 4 for 26 rows and 0 for the identity row. There are no inferred candidate sizes or measured recall for the proposed solver. [Stage 1](../results/resetsite_1916_20261127/rs1916_STAGE1.json) · [Stage 2](../results/resetsite_1916_20261127/rs1916_STAGE2.json) · [Stage 3](../results/resetsite_1916_20261127/rs1916_STAGE3.json)

Intake matched the step 1913 input hashes and verified a fresh known-key round trip plus the FA-480 and FA-360 planted replays, each spanning 1,027 letters and all nine lengths. Free disk was about 115 GiB. The opened feasibility floor for three of four stays unestablished, with 0/1 reads at 480 and no 360 attempts. The run earns zero owner-gate credit. Research ran from 10:24:41 UTC through the Stage 1 checkpoint 436.1 awake seconds later. The frozen oracle runner and compact receipts are retained. The ignored scratch holds the 34,056-byte deadline bridge, with a rebuild command in the freeze. [Intake](../results/resetsite_1916_20261127/rs1916_STAGE0.json) · [Tracked result](../results/resetsite_1916_20261127/rs1916_TRACKED_ROW.json) · [Closeout](../results/resetsite_1916_20261127/rs1916_RESEARCH_CLOSE.json)

NEXT: Test a fixed-position encoding that compiles known-support card routes directly into row-permutation choices on FA-480.
