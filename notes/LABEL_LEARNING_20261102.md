# Label learning — step890, lane1

The result is **LC_SAME**. Readable text appeared only in completed synthetic planted cases. No Eye input was read, hashed or fitted; no unknown readable passage appeared. No family weights or recovery-gate status changed.

Start **2026-11-02T09:36:37Z**, hard end **13:36:37Z**. UTC elapsed is charged in full as measured awake time. At most two single-thread worker children; no sub-agents or CPU worker threads. [CLOCK.jsonl](../results/label_learning_20261102/CLOCK.jsonl) contains stage clocks and checkpoints. Scope/input allowlist is in [PROTOCOL.md](../results/label_learning_20261102/PROTOCOL.md); old 884/888 artifacts are read-only and pinned.

## Arms and soundness

LU3 retains LU2 occurrence paths, Hall filtering and mechanical naming. At each conflict it replays positive initial-label assumptions from the original root, greedily deletes decisions, and checks the retained nogood again before learning it. Earlier certified clauses may be used; branch-local domains are never treated as global facts. It jumps to the second-highest participating decision level, uses saved site phases, and restarts after 128 certified conflicts with a 1.5 geometric multiplier. Tiny enumeration has explicit model blocks; its proofs concern the residual enumeration formula. The ordinary label search has no model blocks.

CDCL uses CaDiCaL195 through python-sat IPASIR-UP, an exactly-one initial-label permutation CNF, and native LU2 root propagation under currently true label literals. Negative SAT assignments are ignored by that propagator, a sound relaxation. Excluded values receive root-certified assumption reasons; CaDiCaL performs its own resolution learning and nonchronological backtracking. LU2 suggests frontier decisions. A separate full-proposal physical check adds prefix-dependency clauses if needed. There is no language model, source-equality input, unknown-action search or encoder state in either solver.

The size forecasts preceded construction, including the documented native-propagator refinement. LU3 holds 83 initial-label domains plus 1,027 letter and 1,027 observation-site domains and copied prefix states. CDCL has L² primary Booleans plus sequential exactly-one auxiliaries. [FORECAST.md](../results/label_learning_20261102/FORECAST.md) explains why a millions-of-variables full state encoding was avoided. Actual per-case CNF counts are in the pilot/curve rows.

## Controls

|Arm|Tiny witness counts|Historical L4–L32 passes|Real-final-label faults caught|
|---|---|---:|---:|
|CDCL|[1, 0, 1, 0, 372, 322, 42, 6]|32/32|6/6|
|LU3|[1, 0, 1, 0, 372, 322, 42, 6]|32/32|6/6|

Both arms retained the exact complete tiny label sets, including unused labels, against separate permutation enumeration. Wrong action row, shifted origin, off-by-one bank site, wrong pinned label, false re-encryption witness and capped SAT were all sent through the real grader and reached FAILED_CONTROL. [CONTROLS.json](../results/label_learning_20261102/CONTROLS.json) records these checks. The launcher repair and final-statistics control rerun are disclosed in [ENGINEERING_LOG.md](../results/label_learning_20261102/ENGINEERING_LOG.md).

## Fixed pilot

240 seconds per arm/case on the eight designated LU2 failures. PASS requiresat least 3 of 4 GIBBS L48 orat least 2 of 4 PLAIN L64 for one arm. More total solves selects the arm, with smaller summed seconds breaking ties; this choice is frozen before fresh plants.

|Arm|GIBBS48|PLAIN64|Total|Sum seconds|Power rule|
|---|---:|---:|---:|---:|---|
|CDCL|0/4|0/4|0/8|1920.156|False|
|LU3|0/4|0/4|0/8|1920.014|False|

Pilot passed=False; frozen arm=None. [PILOT.json](../results/label_learning_20261102/PILOT.json) contains all counts and metrics.

|Case|Arm|888 depth|Current depth|Status/pass|States / root queries|Conflicts|Seconds|
|---|---|---:|---:|---|---:|---:|---:|
|curve_GIBBS1_L48|LU3|146|127|UNKNOWN/False|306|127|240.001|
|curve_GIBBS2_L48|LU3|117|90|UNKNOWN/False|416|166|240.003|
|curve888_GIBBS0_L48|LU3|97|79|UNKNOWN/False|638|278|240.001|
|curve888_GIBBS1_L48|LU3|130|97|UNKNOWN/False|655|282|240.001|
|curve888_PLAIN0_L64|LU3|70|57|UNKNOWN/False|451|148|240.003|
|curve888_PLAIN1_L64|LU3|84|63|UNKNOWN/False|310|105|240.001|
|curve888_PLAIN2_L64|LU3|59|49|UNKNOWN/False|297|109|240.002|
|curve888_PLAIN3_L64|LU3|79|65|UNKNOWN/False|238|93|240.002|
|curve_GIBBS1_L48|CDCL|146|134|UNKNOWN/False|4372|2181|240.019|
|curve_GIBBS2_L48|CDCL|117|117|UNKNOWN/False|3165|1571|240.018|
|curve888_GIBBS0_L48|CDCL|97|97|UNKNOWN/False|4486|2236|240.018|
|curve888_GIBBS1_L48|CDCL|130|114|UNKNOWN/False|4379|2184|240.025|
|curve888_PLAIN0_L64|CDCL|70|51|UNKNOWN/False|3863|1925|240.016|
|curve888_PLAIN1_L64|CDCL|84|75|UNKNOWN/False|3413|1702|240.019|
|curve888_PLAIN2_L64|CDCL|59|58|UNKNOWN/False|3847|1916|240.023|
|curve888_PLAIN3_L64|CDCL|79|73|UNKNOWN/False|3507|1745|240.018|

For LU3, the table reports search nodes and failed propagations. For CDCL, it reports root propagation queries and external conflicts; native SAT counters remain in the serialized output.

The step888 comparator caps were 300 s for the two original GIBBS pilot cases and 600 s for the six fresh failures; current cases all have 240 s. Depth comparisons are diagnostic, not equal-budget speed comparisons.


## Learning cost and size

Counts below aggregate the pilot only. LU3 reports certified decision nogoods; CDCL reports unique externally certified conflict/reason clauses, including the inferred literal in reason sizes. CaDiCaL internal resolution-clause counts/sizes are not exposed by python-sat; its native conflict/decision/restart statistics are retained. The native conflict counter can be much smaller than the external conflicts; both counts and the number of root propagation queries are serialized, so neither is presented as a count of all explored LU2 states. CDCL backjump figures are observed level reductions including restarts. These are different instruments, not directly equal measures.

|Arm|Certified external clauses|Literals|Mean clause size|Level reductions|Mean reduction|Max reduction|Restarts|Replay seconds|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|LU3|1300|6174|4.749|1300|1.468|10|4|1709.400|
|CDCL|58740|966285|16.450|15546|1.145|241|7|not timed|

The largest recorded worker RSS was 59,752,448 bytes (57.0 MiB). Full clause-size/backjump histograms, memory and CNF ranges are in [METRICS.json](../results/label_learning_20261102/METRICS.json). Root replay time is included in LU3’s fixed case cap. All partial prefixes, whether deep or plausible, earn zero solve credit.

## Fresh curve

Main curve not run: pilot power rule failed. This is the fixed power-rule stop, not a cipher-family exclusion.

## WALK refutation

Not run. The pilot/main eligibility rule or remaining-time rule closed this report-only stage; see REFUTE_SKIPPED.json where present.

## Recount, interpretation and post hoc choices

A separately written face-location decoder rebuilt every serialized success, pilot counts, arm selection, fresh-rung counts and final label without importing the production grader or label function. It re-encrypted every complete SAT witness and all tiny witnesses with the separate physical implementation, including representatives at every successful source/L rung among L4–L32 anchors. There is no witness to re-encrypt at the failed hard rungs. [RECOUNT.json](../results/label_learning_20261102/RECOUNT.json) records all keys and rebuilt rows.

Nothing here runs the owner recovery gate, which needs **actions, labels, bank and origin unknown** on fresh plants, sealed outputs and matched nulls, with 98% plus proven equivalence. Here all 27 actions, read bank and origin are supplied. Readable planted text is a capability control, not cipher SIGNAL. Capped search is UNKNOWN for family exclusion. Source plans carry inherited Eye-derived equality sites, disclosed in the allowlist; no raw Eye or private fixture was opened. Synthetic answers were used for creation and grading, and this is not claimed as operating-system-enforced answer blinding.

The **ladder, caps and both arm designs are post hoc** to 888’s diagnosis cases. Native external propagation was chosen during construction before current controls/pilot outcomes. The statistical-output patch did not change search rules and both complete control suites were rerun before the pilot. FREEZE.json pins the selected arm before new plants. No new threshold or favorable subset was selected after fresh outcomes.

All task/temp/cache writes remain repository-local. No private fixture read/search/hash, game/save/login, download/install, contact, external research post, other-process intervention, system/power/event-log access or persistent setting change occurred. Historical 884/888 files and frozen solver hashes are checked at closeout. Bulk is ignored with SHA256/size manifest; [REPRODUCE.md](../results/label_learning_20261102/REPRODUCE.md) gives dependencies and commands. Lane1 folds pending IDEAS handoffs, updates its five-sentence summary, rebuilds/tests the map, checks staged artifact budget, commits and pushes. AGENTS.md does not grow.

After rebase, lane1 folded the step889, step891 and step892 pending ledger handoffs verbatim. This was administrative integration, with no experiment rerun or interpretation of those studies.

NEXT: Implement persistent dependency reasons for LU2 domain cuts to remove root-replay cost, then verify the exact tiny label catalogues.
