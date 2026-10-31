# Solver portfolio and binary path encoding — step 765, October31,2026

No readable text appeared. This is a synthetic solver and encoding audit with zero evidence weight, zero key bits removed from the eyes, and no recovery-gate credit or Eye-run authorization. No Eye file was opened, read or hashed, and no language prior was used.

The frozen method label is **NO_METHOD_GAIN**; equivalence is **MUX_EQUIVALENT**; size is **MUX_REDUCES**. BEST is **kissat404**, selected by median first-class CPU on the four specified D1/N9 packets, with non-events scored at120s and a CaDiCaL tie break. Only the first physically accepted class enters a method's fresh-six cell.

The two all-actions/readers controls returned the planted class as follows:

|Backend|Plant detections|Disposition|
|---|---:|---|
|cadical195|2/2|admitted|
|kissat404|2/2|admitted|
|maplechrono|2/2|admitted|
|lingeling|2/2|admitted|
|cpsat|1/2|all-actions/readers detection did not return the plant within90s|

CP-SAT used the pinned CNF wrapper with one worker; this is not its portfolio. Its second detection cap excludes it from method selection and production, rather than manufacturing six zero outcomes. The other four backends used their pinned default single-threaded wrappers. Kissat rebuilds a native instance for each incremental query and has no exposed conflict counter.

The same-harness first-class CPU seconds follow, in packet order D1-0,D1-1,N9-0,N9-1. A cap is censored; paired ratios and native counters beside each packet are in [TABLES.md](../results/solver_portfolio_eye_20261031/TABLES.md). Native conflict units are descriptive and are never compared as CPU units.

|Backend|D1-0|D1-1|N9-0|N9-1|
|---|---:|---:|---:|---:|
|glucose41|28.930|40.732|10.852|23.580|
|cadical195|33.715|34.716|8.098|21.042|
|kissat404|23.272|28.838|7.792|20.098|
|maplechrono|83.091|100.828|35.321|25.406|
|lingeling|cap|cap|68.540|14.204|
|cpsat|excluded|excluded|excluded|excluded|

Pre/post calibration uses753's fixed800,000-step Python recurrence and eight32MiB SHA-256 passes. Censored native calls retain their last conflict snapshot as a lower bound; an unavailable counter is null. Glucose4.1 was rechecked only on the four ladder packets, and753's six240s fresh-packet results remain the reference without rerunning them.

Oracle-dose reaches, in the same two saved EYE packets:

|Backend|two actions|one action|
|---|---:|---:|
|cadical195|2/2|0/2|
|kissat404|2/2|1/2|
|maplechrono|1/2|0/2|
|lingeling|2/2|0/2|
|cpsat|excluded|excluded|

There were 1 accepted non-plant first classes with one action supplied. [ORACLE_RIVALS.json](../results/solver_portfolio_eye_20261031/ORACLE_RIVALS.json) retains each full G, G_r, changed-cell shape and period-two diagnostic.

- 749200000 / kissat404: G=55/137, G_r=53/128, changed=82, period-two=[], root-adjusted period-two=[]; exact changed coordinates are in the linked receipt.

Fresh-six outcomes:

|Method|Started|Legal first classes|Useful first classes|
|---|---:|---:|---:|
|cadical195|6/6|0/6|0/6|
|kissat404|6/6|0/6|0/6|
|maplechrono|6/6|0/6|0/6|
|lingeling|6/6|0/6|0/6|
|cpsat|excluded|—|—|
|M6|6/6|0/6|0/6|

Every retained class re-encrypts through two independently written physical routines. Outputs were sealed before the separate evaluator read planted answers. G maximizes the global token-name alignment; G_r independently maximizes after deleting each body's root cell. The pinned753 definition calls G_r≥98% useful, which does not pass the owner's full plaintext plus proven-equivalence gate. Saved packets are report-only and never pooled into the six.

STATUS records that the wall is not solver-specific within this audit and discovery rests for at least five Sol steps. A finite cap remains UNKNOWN for model exclusion.

M6 replaces only each path-index one-hot representation and its linear selector relation with deterministic address bits and binary mux gates. Action/read/source tables and every packet's key/source law are unchanged. [THEORY.md](../results/solver_portfolio_eye_20261031/THEORY.md) defines every auxiliary and proves a one-to-one projection after eliminating representation auxiliaries. The target2241-value index domain exceeds M1's999 guard; that guard was tested before M6 equivalence, and full-target work is arithmetic only.

Exact catalogue comparison completed 13/16 bounded inputs, with 0 differences. Caps are UNKNOWN and cost no equivalence credit. M6's first classes are protected by physical replay independently of catalogue completion.

M6 reached one of the four ladder first classes: packet753100300 at 61.372 CPU seconds, versus 7.792 under BEST with M1 (7.876 times the CPU). Both D1 packets and the other N9 packet capped at120s. All six M6 density packets capped at240s without a class. The exact pairs and conservative censoring bounds are in [M6_BEST_PAIRS.json](../results/solver_portfolio_eye_20261031/M6_BEST_PAIRS.json).

The set lookup preserved the complete clause stream on eight BENCH packets. It changes the K² tautology membership check to a set-membership predicate and earns no discovery credit. N13's optimized build used 38.4179 CPU seconds and 39.5479 wall seconds, versus753's reported stalled position at clause1,721,238,55,848 literals and3,118,999,104 comparisons.

N13 saved packet749300000 (A3, m3, scale4) build state: BUILD_ONLY. No M1 catalogue bench gated any first-class search.

Emitted size calibration, with original M1 recipe tables at the small sizes:

|N/A/m|M1 clauses|M6 clauses|M1 SAT variables|M6 SAT variables|
|---|---:|---:|---:|---:|
|7/3/1|277,023|200,823|23,381|38,289|
|9/3/2|396,510|282,614|27,488|52,108|
|11/4/2|1,138,618|639,668|58,246|107,814|
|13/4/3|5,054,596|3,897,180|312,189|395,729|

At N83/A27/m16/L1027 the count is **3,758,416,131 clauses** and **481,856,400 SAT variables**, a 23.443× clause reduction from88,108,488,218. The largest remaining term is **binary_mux_gates**: `4 * ceil(log2 N) * mux_nodes(AN) * path_steps`. The full target has 30,146 tracked physical path steps. The compact action-table representation is exactly753's full-size count comparator; search and tiny equivalence retain original M1 recipe tables. No full N83 CNF was emitted.

The comparator has 141,796,619 SAT variables; M6 has 481,856,400. The mux-gate family contains 1,898,353,912 clauses. The frozen size consequence keeps M6 as the base for later encoding work after lead review.

The complete target clause-family split is in [COUNTS_TARGET.json](../results/solver_portfolio_eye_20261031/COUNTS_TARGET.json); [COUNTS_NOTE.md](../results/solver_portfolio_eye_20261031/COUNTS_NOTE.md) states every added/removed term and the finite-constraint metadata scope. The arithmetic is calibrated against actual emitted N7,N9,N11,N13 cells for both encodings and independently rebuilt at validation. A size label is an audit threshold, not evidence of practical target recoverability.

Controls and preservation:35 complete stream hashes establish backend byte identity on the specified EYE control plus the six paired fresh inputs; all ten empty controls returned UNSAT; the forced cap stayed UNKNOWN; a wrong planted class failed both replays. The actual serialized finalizer and renderer traversed all method, size and equivalence labels in one frozen row order, and faulty consumers were rejected for pre-seal answer access, skipped replay, cap/stall miscounting, false exhaustion, conflict-as-CPU gain, root alignment and duplicate pooling. [CONTROL_CHECKLIST.json](../results/solver_portfolio_eye_20261031/CONTROL_CHECKLIST.json) predates Stage1. Final repair counts are read from the sealed real ledger, never fixture defaults.

There are 3 STARTUP_STALL rows: all are the original outer supervisor's false classifications from interpreting Mac absolute-time ticks as nanoseconds. A controlled own-clock probe established the timebase conversion; the native watchdog was repaired before the ladder. Two relaunches were attempted. No interrupted build was scored as a solver zero or charged to a packet cap. The possible restart overlap and a brief three-worker proof/empty-control overlap before Stage1 are disclosed in [RESOURCE_DEVIATION.json](../results/solver_portfolio_eye_20261031/RESOURCE_DEVIATION.json). No unrelated process was inspected. [REPAIRS.json](../results/solver_portfolio_eye_20261031/REPAIRS.json) lists all repairs, including the post-return cap acceptance check.

The backend list, D1/N9 ladder,240s cap,1billion/10× size lines and reuse of753's fresh six are post hoc choices relative to753, frozen for this step. The six are exact pairings, not new independent validation. The fixed powers remain P(≥5/6 at.9)=.885735, P(≥2/6 at.5)=.890625 and P(≥2/6 at.1)=.114265; six cannot separate middle success rates.

Start was 2026-10-31T06:45:07+00:00. Stage0 used 1098.7s, Stage1 858.8s, Stage2 3877.9s, and Stage3 runtime 1767.6s. Design/proof/consumer implementation overlapped Stage0/1; numerical encoding jobs waited for free workers. [STAGE_BUDGET_AUDIT.json](../results/solver_portfolio_eye_20261031/STAGE_BUDGET_AUDIT.json) gives measured stage checks and any time-limit cuts. Delivery retained the25-minute reserve.

Eight specified packets regenerated by seed and hash, all retained classes replayed, and verdict tables rebuilt in an empty directory with canonical JSON comparison and row counts asserted first. Bulk files, caches and executable helpers stay in ignored owned generated storage, pinned by the manifest. No private fixture, Eye input, game, saves, login, download, installation, external research post/contact, settings, power/event logs or steps763/764 results were accessed. Shared ledgers and maps were not edited.

Unbuilt ideas, ranked by cheapness times plausibility:

1. Replace guarded two-variable equality exclusions by direct value implications, then count and prove tiny catalogue equivalence; leave all source and key laws unchanged. Score25=5×5.
2. Arithmetic address circuits and shared address decoding: replace the AN*ceil(log2(AN)) index-link menu with an adder/comparator circuit, then count before search. Score20=5×4.
3. Keep path positions binary as well as path addresses, removing the remaining N-value pairwise domains; prove finite projection on tiny catalogues. Score16=4×4.
4. Combine the already defined compact action legality representation with the binary path circuit on tiny controls to measure action-table versus path propagation. Score9=3×3.

NEXT: Audit guarded finite-domain equalities with linear-size clauses by counts and tiny catalogue equivalence, without a discovery search.
