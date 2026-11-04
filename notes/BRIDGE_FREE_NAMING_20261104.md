# Bidirectional canonical bridge, step 1005

Readable prose was reproduced only in the historical synthetic 991 gate replay. No Eye value file was read, hashed or fitted, and no Eye text was recovered.
The development verdict is **BRIDGE_SAME_WALL**.

Start: **2026-11-04T07:18:12+00:00**. Report checkpoint: **2026-11-04T07:58:31.371728+00:00**.
Conservative accounting at recount: **39.320/240 awake
minutes**, **62.945/300 machine minutes**.
All elapsed time is charged; numerical overlap is counted again and a 60-second
compiler/controller reserve is added. At most two owned numerical children ran;
the controller blocked on process handles. All helpers completed. CLOCK1005.jsonl
and RECOUNT1005.json retain the stage checkpoints and interval accounting.

## Pins and replay

The explicit pins cover the mo1003 engine/specification and copy lemma, 991 A27
and 993 A30 A4 consumers/tables, the separate physical encrypters, 933 framing,
structural-null sources, 981 reference, and named synthetic wall packets.
The 991 gate replay reproduces its ordered witness and **99,050 exhaustive
nodes** exactly. The original 1003 pilot replays to its **300-second cap**,
with zero witnesses and zero reset connections; timed node counts vary with load.
All historical pins remain unchanged. Only task-owned bx1005 scripts, results,
this report and the pending handoff were written; the lane-1 clone was read-only.

## Join proof, engine and controls

The [specification](../results/bridge_1005_20261104/BRIDGE_SPEC1005.md)
proves exact equality of exhausted answer sets with 1003 under the same copy
predicate. A meeting deck D and partial naming q are canonicalized as D^-1 q;
unbound names remain unbound. The two tables agree on shared bound names and
shared copy-class letters. An exact postfilter checks injectivity of the merged
naming. The transform T=D_forward D_backward^-1 moves the seed chart into reset
coordinates; the complete remaining-body search and unused-name completions
then follow 1003. This statement proves soundness and completeness of the join,
not feasibility of an uncapped census. Equal isomorph patterns remain an explicit
copy framing premise, rather than proof of equal Eye plaintext.

The frozen meeting position is **28**: eight bridge letters forward from the
20-letter opening and nine backward from the copied seed at body 6/start 37/length 34.
This balances letter depths, not measured state counts. Every supplied copy
class is propagated on both sides. Neither wall input has a copy class crossing
both bridge halves: the variable copy-class part of both hash keys has size 0.
The canonical shared-name parts have **14 and 21 names**.

Before pilot timing, **12 complete reduced comparisons** (unconditioned and
copy-conditioned full tuples, **967,680 nominal keys**) agree with 981 and 1003,
with no duplicate complete keys. Four full-size, nine-body A27/A30 supplied-key
plants pass all 18 copies/all 36 opening forks. **3/3 injected faults** are caught:
a dropped keyword, nonbijective naming, and an omitted reset. A forced SQLite
spill retains the same complete answer set. These controls replay
**948 witnesses / 29,596 characters**.
Four supplemental sparse-given comparisons agree between the bridge, the minimally
extended 1003 engine, and filtered exhaustive 981 sets; they add
**160 witnesses / 4,320 characters**.
The separate recount physically re-encrypts every returned witness; A27 A4 uses
the actual pinned 991 separate encrypter, A30 its pinned extension, and CL its
separate physical-card implementation. Same-author separate-code verification
is not independent-human review or operating-system-enforced blinding.
Four post-pilot complete-set comparisons additionally exercise two variable
copy classes crossing the meeting point, including a forced spill. They replay
**208 witnesses / 5,616 characters**
and verify the unchanged filter; they do not upgrade the failed power pilot.

The table has a **64 MiB estimated row-allocation threshold**, a **16 MiB SQLite
page cache**, a **384 MiB RSS ceiling**, and a **2 GiB estimated disk-row charge**.
Above the row threshold it spills under the owned generated folder. Peak RSS
was **7.45/115.66 MiB**.
A capped insertion transaction rolls back: retained SQLite file bytes are not
peak disk charge. The implementation stops at its conservative row charge;
this is distinct from a measured peak on-disk-byte ceiling.

## Two true-keyword 1x power pilots

The known 995 plants and 1003 seed rule are reused for development, with 151
opening letters and 18 copy equalities. The engine, split and resource budgets
were frozen before either call. All outputs were sealed before grading;
answers were already known from historical controls, so no blind-test claim is
made. Both calls have a 300-second time ceiling.

|Plant|Native seconds|Forward rows|Seed completions|Backward meeting rows|Hash candidates|Joins|Reset connections|1003 nodes/300s|1003 seeds|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|0|300.012|55,011|12,583,338|0|0|0|0|217,021,440|427,922|
|1|69.776|27,889,399|0|0|0|0|0|270,154,752|18|

Plant 0 stores its 55,011-row opening table, then spends the cap in the local seed
and its first backward steps. Backward positions visited are **[36, 37]**;
none reaches 28. Plant 1's forward table grows from 2,073,778 states at position 27
to 27,889,399 at 28 and trips its 2 GiB disk-row charge at 69.776 seconds, before
seed enumeration. Both return **zero witnesses**, **zero joins** and **zero
reset connections**, with neither subtree exhausted. This is a bounded solver
power failure and supplies no cipher-family exclusion. Node units and ordering
differ from 1003; no speedup is inferred from their raw totals.

## Bridge-length diagnostic

For each b, the last b bridge letters at body 6/[37-b,37) are supplied as sparse
class-letter givens; the original 151 opening letters remain unchanged. These
are known-answer diagnostic inputs, not recovery or gate credit. The split stays 28.
The 1003 comparison changes only by accepting the same sparse givens. Both use
one-witness stopping with a 300-second per-call ceiling; an emitted key is checked
against the planted text and physically re-encrypted. The whole stage is capped
at 30 minutes, as instructed.

|Supplied bridge letters b|Canonical join|1003 with same givens|
|---:|---|---|
|17|p0: UNKNOWN, 300.001s, 0 keys; p1: UNKNOWN, 300.001s, 0 keys|p0: UNKNOWN, 300.001s, 0 keys; p1: UNKNOWN, 300.001s, 0 keys|
|12|p0: UNKNOWN, 300.001s, 0 keys; p1: UNKNOWN, 300.001s, 0 keys|p0: UNKNOWN, 300.001s, 0 keys; p1: UNKNOWN, 300.000s, 0 keys|
|8|p0: UNKNOWN, 300.008s, 0 keys; p1: UNKNOWN, 85.715s, 0 keys|NOT RUN: 30-minute stage ceiling|
|4|NOT RUN: 30-minute stage ceiling|NOT RUN: 30-minute stage ceiling|

Smallest successful supplied b by engine and plant:
**{"bridge": {"0": null, "1": null}, "middle1003": {"0": null, "1": null}}**.
A null value means no successful measured b; it is not an impossibility bound.
3 engine/b cells were not run because the explicit 30-minute stage ceiling could not accommodate another pair of 300-second calls. This time limit is the precise blocker; unmeasured cells receive no negative credit.
Sparse support at a copied boundary is not evidence that a natural opening menu
supplies those letters, nor a validated reduction of the 188-letter recovery rung.

## Conditional stages and closeout

|Alphabet|1x|0.5x|0x|L*|
|---|---|---|---|---|
|A27|Not run: pilot stop|Not run: pilot stop|Not run: pilot stop|Undetermined|
|A30|Not run: pilot stop|Not run: pilot stop|Not run: pilot stop|Undetermined|

Owner gate: **0 fresh plants, 0 runs**, NOT_RUN_PREREQUISITE_FAILED.
Eye: **0 parent nulls, 0 runs**, NOT_RUN_NO_GATE. No gate/Eye protocol, menu fit or
request was submitted. These stages are skipped by the binding pilot stop,
not a missing implementation. The owner 98% plus proven-equivalence rule is unchanged.
No new cipher SIGNAL, Tier 2 promotion or actual-input recovery claim is made.

The independent serialized-call recount passes **88 numerical calls**,
**1,317 physical witnesses / 40,559 characters**,
**12 sealed output entries**, and all pins. The first compile
failed because of escaped output-string generation; it was repaired before any
bridge numerical call, all final controls and the pilot freeze. BUILD/REPLAY,
CALLS, SPARSE_CONTROLS, seals and recount preserve the development history.
Bulk artifacts remain ignored with hashes/sizes and exact regeneration instructions.

No private fixture, scratch search, historical Eye answer, game/save/Steam/login,
package/global install, external contact/research post, system/power setting,
power/event log, unrelated-process intervention or other-clone write occurred.
Shared IDEAS/README/AGENTS/map files and other pending files were untouched;
no research-map build was run. Artifact budget and Git delivery are recorded
separately. The suppression-counter task remains retired.

NEXT: Propagate the opening table's partial canonical-name constraints into the unfinished copy seed, using a bounded trie or exact domain index, before another true-keyword bridge pilot.
