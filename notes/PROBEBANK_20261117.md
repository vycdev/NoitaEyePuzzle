# PROBEBANK — step 1380, lane 2

**The complete-bank thrashing question remains unmeasured: the mandatory Stage 0 deleted-row UNSAT premise is false.** Its EN1 oracle bank admits **498,261** distinct full-ciphertext texts after true row23 is removed (498,294 with it restored). A separate sparse-deck checker finds a legal alternative in 40 nodes; independent Python legality/bank/prefix and physical all-nine replay verify it. This synthetic counterexample is **976/1,027 (95.03%) correct** and has substantial readable continuations with corrupted stretches. It is below98%, supplies no recovery-gate credit, and was never returned by the frozen decoder. A sound probe cannot make this satisfiable bank UNSAT. Per “FAIL: stop and report”, Stages1/2 and the dependent Stage3 diagnostics were not run; no null verdict, EN_a wrong-commitment depth or fresh handoff exists.

**Other Stage 0 checks pass.** The 7-card exhaustive product contains102,966 keys; brute force, probe-off and probe-on each certify the same15 texts/15 keys. Four known-key controls check36 messages/4,108 characters across all nine lengths. All27 true rows and8,555 true key/trajectory cell values survive the EN1 oracle probe. The source/binary/probe procedure was frozen before checks; no main-bank tuning occurred.

|Probe control|Input → ordinary root → probed rows|Extra name/key values deleted|Rounds|Root action cells fixed|Worker s|
|---|---:|---:|---:|---:|---:|
|7-card|263 → 263 → 263|0 /0|1 fixpoint|7 → 7|0.464|
|EN1 oracle|1327 → 227 → 227|0 /0|1 fixpoint|671 → 671|2.446|
|EN1 minus true23|1326 → 226 → 226|0 /0|1 fixpoint|671 → 671|2.172|

These are control banks only. EN_a3/8, FI03/8, EN_a25%, MAIN_NULL and FI_a3/8 repaired received **no Stage1 probing or Stage2 decoding**. Row removals above all come from unchanged ordinary propagation; singleton probing makes zero additional deletions. Oracle name domains are already29 singletons.

Probe-off replays reproduce the frozen executable’s60s certificate sets and best witness exactly. The instrumented frozen-source copy and probe-off copy agree on complete outputs and expansion hashes at29,313 oracle expansions (`5873614511006402548`) and1,345 MAIN_EN_a expansions (`14788374932173552129`). Time-capped node totals naturally differ; the original executable has no hash hook. The self-contained certificate adapter avoids reading the non-allowlisted old1298 include and matches native witness numbers exactly.

|Short frozen-order replay|Failures|Nodes/s|Certificates / return|
|---|---:|---:|---|
|EN1 oracle, off60s|0|697.85|33 /1,027 correct; S gap0.023840212|
|MAIN_EN_a, off60s|1872|32.03|0 /abstain|
|1376 MAIN_EN_a,1,200s baseline|35495|29.61|0 /abstain|
|Deleted oracle, probed60s|0|750.42|0 /abstain|

The exact toy enumerator exhausts2,081,106/2,081,209 nodes in273.937/284.073s (deleted/restored), with894,933/894,940 physical failures. It enumerates whole rows only on first emitted use; unused rows are completed canonically. The independent sparse checker is validated on the same four known-key controls before replaying the sealed counterexample text. Exact-enumerator text counts are diagnostics, not frozen best-first returns or null tests. Main-call S gaps, best/worst accuracy,1360 verdicts and truth-path diagnostics are unavailable because those calls are forbidden by the failed Stage0 requirement.

Start 2026-11-17T17:03:03+00:00; Stage0 stops at1880.4/2,400 measured awake seconds; close at2227.0/12,600. 37/37 native children reaped, peak native RSS1.75GiB; free disk minimum40.82GiB; ignored bulk2.50GiB. Huge controller summary encoding was interrupted after child reaping and replaced with bounded parsing; an optional compile briefly overlapped those encodings, so strict total compute-process concurrency is not certified. Native solver concurrency never exceeded2. Historical frozen pins remain unchanged; no fresh/Eye/private input, other-clone/job access, shared-ledger edit, install, external post or system change.

Receipts: `results/probebank_1380_20261117/STAGE0.json`, `DELETION_SAT_CERTIFICATE.json`, `EXACT_RECEIPT_*.json`, `CHILD_AUDIT.json`, `BULK_MANIFEST.json`. Bulk and the independently replayable witness remain under `generated/pr1380/`.

NEXT: Replace the impossible EN1 deletion-UNSAT prerequisite with a sound negative-control rule before rerunning PROBEBANK.
