"""Compact task report and handoff, only owned output paths."""
from bx1005_common import *
def main():
 ck=clock('stage7_report_begin');rec=read(R/'RECOUNT1005.json');pilot=read(R/'PILOT1005.json');controls=read(R/'CONTROLS1005.json');sc=read(R/'SPARSE_CONTROLS1005.json');lengths=read(R/'BRIDGE_LENGTHS1005.json');cross=read(R/'CROSS_CONTROLS1005.json')
 assert rec['passed']and pilot['label']=='BRIDGE_SAME_WALL'and not lengths['in_progress']
 rows=pilot['rows'];baseline=read(S1003/'PILOT1003.json')['rows'];pstr=[]
 for g,old in zip(rows,baseline):
  s=g['summary'];pstr.append(f"|{g['plant']}|{s['seconds']:.3f}|{s['forward_rows']:,}|{s['seed_completions']:,}|{s['backward_rows']:,}|{s['hash_candidates']:,}|{s['joins']:,}|{s['reset_connections']:,}|{old['nodes']:,}|{old['seed_completions']:,}|")
 grid=[]
 for b in [17,12,8,4]:
  cells=[]
  for eng in ['bridge','middle1003']:
   vals=[x for x in lengths['rows']if x['b']==b and x['engine']==eng]
   if any('not_run'in x for x in vals):cells.append('NOT RUN: 30-minute stage ceiling')
   else:
    cells.append('; '.join(f"p{x['plant']}: {'exact'if x['exact_text']else'UNKNOWN'}, {x['summary']['seconds']:.3f}s, {x['summary']['hits']} keys"for x in vals))
  grid.append(f"|{b}|{cells[0]}|{cells[1]}|")
 notrun=[r for r in lengths['rows']if 'not_run'in r]
 s0,s1=[x['summary']for x in rows]
 p0depths=[i for i,n in enumerate(s0['backward_position'])if n]
 readable='Readable prose was reproduced only in the historical synthetic 991 gate replay. No Eye value file was read, hashed or fitted, and no Eye text was recovered.'
 text=f'''# Bidirectional canonical bridge, step 1005

{readable}
The development verdict is **BRIDGE_SAME_WALL**.

Start: **{START.isoformat()}**. Report checkpoint: **{ck['utc']}**.
Conservative accounting at recount: **{rec['awake_seconds']/60:.3f}/240 awake
minutes**, **{rec['conservative_machine_seconds']/60:.3f}/300 machine minutes**.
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
The canonical shared-name parts have **{s0['key_labels']} and {s1['key_labels']} names**.

Before pilot timing, **12 complete reduced comparisons** (unconditioned and
copy-conditioned full tuples, **967,680 nominal keys**) agree with 981 and 1003,
with no duplicate complete keys. Four full-size, nine-body A27/A30 supplied-key
plants pass all 18 copies/all 36 opening forks. **3/3 injected faults** are caught:
a dropped keyword, nonbijective naming, and an omitted reset. A forced SQLite
spill retains the same complete answer set. These controls replay
**{controls['physical_witnesses']:,} witnesses / {controls['physical_characters']:,} characters**.
Four supplemental sparse-given comparisons agree between the bridge, the minimally
extended 1003 engine, and filtered exhaustive 981 sets; they add
**{sc['physical_witnesses']:,} witnesses / {sc['physical_characters']:,} characters**.
The separate recount physically re-encrypts every returned witness; A27 A4 uses
the actual pinned 991 separate encrypter, A30 its pinned extension, and CL its
separate physical-card implementation. Same-author separate-code verification
is not independent-human review or operating-system-enforced blinding.
Four post-pilot complete-set comparisons additionally exercise two variable
copy classes crossing the meeting point, including a forced spill. They replay
**{cross['physical_witnesses']:,} witnesses / {cross['physical_characters']:,} characters**
and verify the unchanged filter; they do not upgrade the failed power pilot.

The table has a **64 MiB estimated row-allocation threshold**, a **16 MiB SQLite
page cache**, a **384 MiB RSS ceiling**, and a **2 GiB estimated disk-row charge**.
Above the row threshold it spills under the owned generated folder. Peak RSS
was **{s0['peak_rss_bytes']/1048576:.2f}/{s1['peak_rss_bytes']/1048576:.2f} MiB**.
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
{chr(10).join(pstr)}

Plant 0 stores its 55,011-row opening table, then spends the cap in the local seed
and its first backward steps. Backward positions visited are **{p0depths}**;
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
{chr(10).join(grid)}

Smallest successful supplied b by engine and plant:
**{json.dumps(lengths['smallest_supplied_b'],sort_keys=True)}**.
A null value means no successful measured b; it is not an impossibility bound.
{f'{len(notrun)} engine/b cells were not run because the explicit 30-minute stage ceiling could not accommodate another pair of 300-second calls. This time limit is the precise blocker; unmeasured cells receive no negative credit.'if notrun else'All16diagnostic calls completed within the30-minute stage ceiling.'}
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

The independent serialized-call recount passes **{rec['calls']} numerical calls**,
**{rec['physical_witnesses']:,} physical witnesses / {rec['physical_characters']:,} characters**,
**{rec['sealed_outputs']} sealed output entries**, and all pins. The first compile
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
'''
 (ROOT/'notes/BRIDGE_FREE_NAMING_20261104.md').write_text(text)
 pending=f'''# Step1005 pending lane-1 handoff

The canonical bidirectional bridge is exact on complete controls, but neither known 151-letter wall plant connects: plant 0 cannot leave the seed/backward seam and plant 1's opening table exceeds its frozen disk-row charge. The bridge-length diagnostic remains bounded known-answer development; no ladder, owner gate or Eye run was authorized by the failed pilot.

|Hypothesis|Expected observation and test|Tier1result|Evidence|
|---|---|---|---|
|Canonical meeting-deck states join the opening and copy seed without losing legal puzzle keys.|Prove equality of exhausted 1003 answer sets; compare 12 complete reduced sets and four full-size supplied-key plants, force disk spill and 3 faults.|CALIBRATION PASS; 967,680 nominal keys;3/3 faults; no recovered Eye text.|[Report](../BRIDGE_FREE_NAMING_20261104.md), [proof](../../results/bridge_1005_20261104/BRIDGE_SPEC1005.md)|
|An 8/9 bidirectional bridge opens the 995 true-keyword 1x wall within 300 seconds.|Same two 995 plants, 1003 seed rule, 151 opening letters,18 copy ties, exact canonical hash joins.|UNCLEAR / BRIDGE_SAME_WALL;55,011/27,889,399 forward rows;0/0 meeting rows, joins, reset connections and witnesses; plant 1 disk-row cap 69.776 s.|[Pilot](../../results/bridge_1005_20261104/PILOT1005.json)|
|Supplying the last 17/12/8/4 bridge letters identifies a tractable boundary.|Same plants, split and 300 s ceiling, sparse givens, comparison with1003; whole stage 30 min.|UNCLEAR / known-answer diagnostic; smallest successful b {json.dumps(lengths['smallest_supplied_b'],sort_keys=True)}; unmeasured cells {len(notrun)}. No gate credit or natural-menu inference.|[Diagnostic](../../results/bridge_1005_20261104/BRIDGE_LENGTHS1005.json)|

Recount: {rec['calls']} calls, {rec['physical_witnesses']} physical witnesses / {rec['physical_characters']} characters; all seals and historical pins pass. Shared ledger/map/README/AGENTS untouched. NEXT: Propagate partial canonical-name constraints from the opening table into unfinished copy seeds before another synthetic true-keyword pilot.
'''
 (ROOT/'notes/pending/step1005_IDEAS_ROWS.md').write_text(pending)
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST1005.json',dict(files=manifest,regenerate='See REPRODUCE1005.md; Python3.12, clang++, sqlite3;1005seeds and named pinned historical synthetic inputs only.',bulk_bytes=sum(r['bytes']for r in manifest)))
 write(R/'DEVELOPMENT_REPAIRS1005.json',dict(compile_failure_count=1,reason='Output-string escaping in C++ generator',fixed_before_bridge_calls=True,additional_precontrol_rebuilds=2,all_final_controls_before_pilot=True,no_post_pilot_engine_change=True,stage0_and_stage1_overlapped=True,early_clock_rows='Initial snapshots did not yet add all in-flight overlap; final interval recount supersedes them and adds60s reserve',numerical_calls_recounted=rec['calls']))
 clock('stage7_report_complete')
if __name__=='__main__':main()
