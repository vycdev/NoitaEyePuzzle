# Noita Eye Messages

**Emission-first W4 refill: 0/4 blank-start plant calls return 98%.** [EMITBRANCH](notes/EMITBRANCH_20261117.md) passes all correctness checks; certified counts [0, 0, 0, 0, 0, 0] at 75%/50%, nulls clean. Four frequent supplied rows permit near-plant certificates: Finnish returns 1,026/1,027 with proven equivalence; English abstains. No fresh handoff or Eye run.

**W4 indexed refill: no full-blank recovery at 75% or 50% known.** [WIDEREFILL](notes/WIDEREFILL_20261117.md) passes all correctness checks, but all six plant/null calls certify zero texts at 600 seconds each. Both nulls are clean. Supplying thirteen true move rows returns English 1,027/1,027 and Finnish 1,026/1,027; these diagnostics earn no fresh-gate or Eye credit.

**Indexed 83-card refill: 0/4 accepted full-blank plant calls at 75% known.** [INDEX83](notes/INDEX83_20261117.md) preserves the exact catalogue and passes its correctness checks, with a 62.54× node-rate gain in the paired 60-second benchmark. Both arms certified zero texts on English, Finnish and the null; neither null call accepted a text. The true-row ladder and source-provenance limitation are recorded in the report. No Eye input or owner-gate credit.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html) · [Receipts](results/emitbranch_1379_20261117/)

|Date / step|Solver / version|Known|Result|Budget per restart|
|---|---|---|---|---|
|2026-11-17 /1379|indexed emission-first; W4, names unknown, 29 cards|75%,766/1027;50%,511/1027|certificates[0, 0, 0, 0, 0, 0];0/4 accepted at98%;nullclean=True|600s;MRV60s;ladder300s|
|2026-11-17 /1377|indexed exact best-first; W4, names unknown, 29 cards|75%, 766/1027; 50%, 511/1027|zero full-blank certificates; 0/4 plant calls accepted; both nulls clean|600s; ladder 300s ceiling|
|2026-11-17 /1375|indexed exact DFS/best-first; names unknown, 83 cards|75%, 766/1027|zero certificates; 0/4 accepted; null clean|600s; ladder 300s|
|2026-11-17 /1371|exact refill + unchanged1298; names unknown,83cards|75%,766/1027|0/4accepted;EN[31, 26],FI[20, 25]/261;nullclean|600s refill;1440s annealer|
|2026-11-17 /1366|unchanged 1298 plus frozen 1360 rule; names unknown, 83 cards|75%, 766/1027|EN 0/2, FI 0/2; null 0/2 accepted|1,440s|
|2026-11-17 /1361|unchanged 1298 long job, 29 cards|50%, 511/1027|Fresh 3/4 pass; both nulls clean|14 worker-hours/case|
|2026-11-17 /1360|unchanged 1298 plus frozen rule, 29 cards|7/16, 449/1027|Fresh 2/4 accepted, undecided; null 0/3 accepted|1,200s|

The [50% practice gate](notes/TCGRADE_20261117.md) and [7/16 portfolio](notes/PORTFOLIO_20261117.md) retain their separate scopes. Their fresh outcomes give no 83-card or actual Eye-input recovery credit.

- [step1363](notes/IDEAS.md): Two-step banks cover all 26 EN_a rows and 23 FI0 rows at 25%, versus 26/26 on both at 3/8. Matched recombination certifies 0/3 tested plants versus 0/3 one-step controls, with EN1 unrun and no fresh handoff or Eye access.
- [step1365](notes/BLANKMAX_20261117.md): The exact refill recovered at least 98 percent of both development texts after blanking nineteen row IDs and all twenty-nine names, but larger blanks did not meet the required random-set success threshold. A completely blank Finnish key produced a valid but inaccurate text, and its unused letters alone admit more than four hundred million equivalent keys for that same text, making duplicate completion avoidance the best next test.
- [step1367](notes/FULLBLANK_20261117.md): Synthetic full-blank fi0 enumeration produced 24,574 distinct legal texts in 120 seconds, all rejected by the unchanged 1360 rule; its best accuracy was 984/1,027. The seven-card text set and unused-row family checks passed, but the full-blank replay missed 1365's specific saved wrong text, triggering the required stop before English or fresh trials.
- [step1369](notes/IDEAS.md): The bank-restricted refill did not reach its required EN1 true-plus-50 oracle solution: 152,767 certified texts in 300 seconds topped out at 994/1,027 correct, so the BANK2 pilot and every later stage were stopped. Ten texts below 98% passed the unchanged readability cutoff at 3/8 framing, but the multiple-accept rule abstained; only the singleton true-row control recovered exact readable synthetic text.

- [step1368](notes/BLANKSEEDS_20261117.md): Short random restarts failed to decode either synthetic practice set, while language-guided search recovered the Finnish pilot exactly. The full development result does not pass the three-of-four rule, so no fresh handoff or Eye run is authorized.

- [step1370](notes/LMBEST_20261117.md): The true text ranks first under both scores on both Stage 0 sets, and best-first returns both oracle texts exactly. Both DFS controls also pass the 98% rule, so the differential gate fails and full-bank recovery remains untested; no Eye input or fresh plant was accessed.

- [step1372](notes/GRADE1362_20261117.md): The fresh BANK2 gate at three-eighths known text failed with one exact Finnish recovery out of four plants, while the null stayed unreadable. We sealed and independently checked the outputs, then prepared and requested the unchanged English PORTFOLIO continuation after its restart and resource-guard smoke passed.

- [step1373](notes/BANKBEST_20261117.md): Neither EN1 nor FI_a produced a certified text at 3/8, and the larger-frontier EN1 diagnostic also abstained. The failed pilot gate stopped main, 25%, null and fresh runs; the pinned FI_a and EN1 banks each lack a used true row, so no clean-null or recovery-gate credit is claimed.

- [step1374](notes/BLANKBEST_20261117.md): The narrower 29-card move rule returned both Finnish development texts exactly at 7/16 known, while neither English plant returned text; the null stayed clean. No fresh gate or Eye run.


- [Step 1376](notes/BANKREPAIR_20261117.md): complete banks recovered no text in three calls; one-letter Finnish repair recovered 1,027/1,027; both nulls were clean.
- [Step 1380](notes/PROBEBANK_20261117.md): the mandatory correctness stop fired because deleting a true row still allowed 498,261 texts, including a readable 976/1,027 alternative; main and null benchmarks were not run.


- [ENGLADDER_20261117](notes/ENGLADDER_20261117.md): Step 1378: a frequency-based priority decoded 2/3 development plants under the narrower 29-card L1249 rule with 449/1027 characters supplied; the null was clean, and no fresh or Eye run occurred.

NEXT: Test space-only and single-row ablations of the successful four-row W4 scaffold on these same open plants, with all names blank and the solver frozen.
