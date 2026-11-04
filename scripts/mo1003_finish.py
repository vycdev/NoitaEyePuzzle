"""Owned closeout, compact receipts, pending handoff; no shared ledger edits."""
from mo1003_common import *
def main():
 clock('stage4_skipped',reason='MIDDLE_SAME_WALL; no qualifying ladder cell or gate plants')
 clock('stage5_skipped',reason='No owner gate; no Eye input read/hash, parent null or search')
 assert read(R/'RECOUNT1003.json')['passed'];pilot=read(R/'PILOT1003.json');assert pilot['label']=='MIDDLE_SAME_WALL'
 old=pilot['comparison_caveat'];correct='V3nodes are complete CP naming proposals; middle nodes are partial local naming/letter states. They are disclosed separately and are not comparable measures of completed search work. Each plant is MIDDLE_OPENS only if its true-keyword census exhausts with the correct witness within300s.'
 if old!=correct:
  write(R/'WORDING_CORRECTION1003.json',dict(original=old,corrected=correct,scientific_fields_changed=False,reason='Clarify that MIDDLE_OPENS is evaluated per plant; the pilot frozen continuation rule required at least one opening census or the stated node condition. Neither plant exhausted.'))
  pilot['comparison_caveat']=correct;write(R/'PILOT1003.json',pilot)
 paths=[ROOT/'AGENTS.md',ROOT/'scripts/n1x995_engine.cpp',ROOT/'scripts/n1x995_physical_cl.py',ROOT/'scripts/a30fn993_physical.py',ROOT/'notes/ISOMORPH_PRESERVATION_THEORY_20261029.md',ROOT/'notes/DIFFERENTIAL_CRIB_SOLVER_20261029.md',S995/'BUILD995.json',S995/'generated/engine']
 paths +=[S981/f'generated/answers/ladder2_{i}.json'for i in range(4)]
 paths +=[S995/f'generated/inputs/anatomy_p{i}.in'for i in range(1,4)]
 write(R/'ADDITIONAL_PINS1003.json',dict(rows=[dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)for p in paths],purpose='Exact supplemental synthetic inputs and mathematical references; no Eye packet or historical Eye answer.'))
 write(R/'DEVELOPMENT_REPAIRS1003.json',dict(items=[
  dict(kind='compile',description='The first C++ build used a name ambiguous with std::fixed. It was renamed fixedq before any middle search ran.'),
  dict(kind='launcher',description='One reference launch preceded its successful compile. Zero output and its input are retained; it is counted as a failed attempt.'),
  dict(kind='control_assertion',description='The first free-naming whole-text control wrongly required the planted unseen-card completion. The physical witness was valid; the assertion was corrected to compare exact plaintext and re-encryption, retaining exact q for supplied-naming controls. All controls reran twice, including after telemetry-only changes, before the pilot.'),
  dict(kind='post_pilot_diagnostic',description='The first extra N5/A2 comparison was outside the historical reference engine chart3A<=N. It returned code2 and zero output; the finite diagnostic was rerun at supported N6/A2. No engine or pilot setting changed.'),
  dict(kind='temporary_path_setup',description='Initial direct shell compile invocations inherited the Mac TMPDIR rather than explicitly selecting the owned generated/tmp path. Compiler temporary-file locations were not audited. Python-controlled builds and all solver/data/cache outputs use owned paths; no system settings or external artifacts were inspected or changed.'),
  dict(kind='accounting',description='Final conservative accounting charges all UTC elapsed time, measured paired-child overlap, and60seconds extra for development/compile overlap. Earlier provisional clocks reported serial elapsed before that allowance was added.'),
  dict(kind='control_scope_clarification',description='The pre-pilot A27/A30 physical controls used full83card decks with three197character bodies. Four supplemental nine-body1027character controls verify the complete opening/copy geometry after the pilot. They use the unchanged frozen engine and do not upgrade its failed pilot.')],frozen_engine_changed_after_pilot=False,all_scientific_streams_preserved=True))
 write(R/'INPUT_SCOPE1003.json',dict(owned=['scripts/mo1003_*','results/middle_out_1003_20261104/','notes/MIDDLE_OUT_FREE_NAMING_20261104.md','notes/pending/step1003_IDEAS_ROWS.md'],historical_allowlist_receipts=['PINS1003.json','ADDITIONAL_PINS1003.json'],other_clone='Read-only995named synthetic files in lane1',eye_input_reads=0,eye_input_hashes=0,private_fixture_access=False,scratch_search=False,forbidden_job_paths_accessed=False,shared_ledger_map_readme_agents_edits=False,packages_downloaded=0,max_numerical_workers=2,other_process_actions=False))
 recount=read(R/'RECOUNT1003.json');controls=read(R/'CONTROLS1003.json');diag=read(R/'COPY_PREDICATE_DIAGNOSTIC1003.json');rows=pilot['rows']
 now=clock('closeout_report_checkpoint')
 stats=[]
 for g in rows:
  raw=[json.loads(s)for s in (G/'outputs'/f"pilot_middle_p{g['plant']}.jsonl").read_text().splitlines()][-1]
  stats.append(f"|{g['plant']}|{g['nodes']:,}|{g['v3_nodes']:,}|{g['baseline_nodes']:,}|{g['seed_completions']:,}|{g['reset_connections']}|{100*g['stage_nodes'][1]/g['nodes']:.6f}%|")
 report=f'''# Middle-out free naming, step 1003

Readable prose was reproduced only by the historical synthetic gate replay.
No Eye input was read or hashed and no Eye text was recovered.
The development verdict is **MIDDLE_SAME_WALL**.

Start: **2026-11-04T06:41:30Z**. Report checkpoint: **{now['utc']}**,
**{now['awake_seconds']/60:.3f}/240 awake minutes** and
**{now['machine_seconds']/60:.3f}/300 conservative machine minutes**, before Git
delivery. Accounting charges all elapsed time, measured two-child overlap and
an extra 60 seconds for development. At most two numerical workers ran; all
owned helpers completed. CLOCK1003.jsonl retains every stage checkpoint.

## Pins and replay

The 30 initial pins cover the 991/993 A4 consumers and tables, 981/992 CL engines,
the separate 991 physical encrypter, 933 framing, structural-null builders and
named 995 synthetic inputs. Supplemental pins cover the mathematical references
and other exact synthetic files. One 991 replacement-gate plant reproduces its
ordered witness and **99,050 exhaustive nodes** exactly. The 995 wall replay
caps without a witness. A supplemental replay using a byte-identical copy of
995's original binary also caps as reported. Wall-capped node totals naturally
vary with execution speed; no equality of those totals is claimed.

## Copy lemma and exact engine

**COPY_RELATIVE_STATE_ONLY**: for entering maps F,H, Delta=F^-1 H evolves as
U_a^-1 Delta U_b; on common letters it is conjugated. The relative output
relabelling stays constant. With freely unspecified entering states, the
isomorph forces zero absolute initial naming bindings. The first local letter
has A choices; later constraints can reduce its domain. Exact prefix products
and the shared reset remain essential. The [proof](../results/middle_out_1003_20261104/STATE_AT_COPY1003.md)
states all quantifiers and naming constraints.

Checks pass on **12 reduced instances / 691,200 transition equations** and four
full-size supplied-key plants: **2,448 paired positions and 4,108 re-encrypted
characters**. Paired positions overlap and are not independent observations.

The exact engine begins with a free local deck at a copied span, propagates
all supplied copy classes, completes the seed, then extends forward and
backward. Reaching the reset converts its naming to initial coordinates and
launches the other bodies. The [specification](../results/middle_out_1003_20261104/ENGINE_SPEC1003.md)
proves completeness, including inverse transitions and unused-name completions.
No corpus or language score enters the search.

Before timing, **12 complete reduced comparisons / 967,680 nominal keys** agree
with 981 on both the unconditioned answer set and its copy-conditioned subset.
Four A27/A30 controls on 83-card decks and three bodies pass; **3/3 faults**
are caught. These final pre-pilot controls verify **628 witnesses / 17,636
characters**. Four supplemental nine-body controls after the pilot also pass,
covering **4,108 characters**, all 36 opening forks and all 18 copy pairs.
They verify the unchanged engine and do not upgrade the failed pilot.
Two additional post-pilot finite checks also agree: a deliberately false reset
copy removes 768/768 legal keys; a true displaced copy retains 16 of 32.
Thus enforcing copies changes the unfiltered 981/991 answer set. Equality is an
explicit framing premise and cannot be inferred solely from an isomorph.

## Two 1x wall pilots

These are 995's CL true-keyword cases 0 and 1, originally 981 development plants.
They are not fresh blinded validation. Each receives **151 opening letters**
and all **18 planted copy equalities**. The frozen seed rule selects body 6,
zero-based start 37, length 34, within the five-way copy. The bridge to its
20-letter opening crib contains **17 unknown letters**. The freeze precedes
both 300-second calls. Outputs are sealed before grading, although the planted
answers were already known from lemma checks.

|Plant|Middle nodes, 300 s|995 V3 proposals, 60 s|995 baseline nodes, 60 s|Seed completions|Reset connections|Nodes between seed and reset|
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(stats)}

Both calls are **UNKNOWN**, with **zero witnesses and zero exhausted subtrees**.
The wall is now in the bridge: neither reaches a shared-reset-connected state.
The dominant decision depths are 32 and 60, and the most frequent bound naming
sizes are 31 and 57. Only the anchor suffix and backward prefix branch; the
other eight bodies never launch.

V3 counts complete CP naming proposals; middle nodes count partial states.
These are different counters, not completed search sizes or speedups. Neither
census exhausts and there is no tenfold raw node reduction, triggering the
binding **MIDDLE_SAME_WALL** stop. This is a solver power failure, not a cipher
exclusion or a result about a stronger simultaneous bridge formulation.

|Alphabet|1x|0.5x|0x|L*|
|---|---|---|---|---|
|A27|Not run: pilot stop|Not run: pilot stop|Not run: pilot stop|Undetermined|
|A30|Not run: pilot stop|Not run: pilot stop|Not run: pilot stop|Undetermined|

Stage 4: **0 fresh gate plants, 0 gate runs**. Stage 5: **0 Eye-parent nulls,
0 Eye runs**. No gate/Eye freeze or budget request is warranted by the failed
prerequisite. No new recovery-gate credit, cipher SIGNAL or Tier 2 promotion.

## Recount and preservation

The separate serialized-packet recount passes **{recount['calls']} numerical calls**,
**{recount['witnesses']:,} physical witnesses / {recount['physical_characters']:,} characters**,
all seals and historical pins. Superseded development calls remain counted.
Two zero-output failed attempts are retained separately. DEVELOPMENT_REPAIRS1003.json
discloses the initial compile/launch issues, an unseen-name control assertion,
the unsupported diagnostic chart, and inherited shell compiler TMPDIR setup.
All final controls passed before the pilot; the frozen engine never changed.

Bulk outputs, binaries and caches are ignored under the owned generated folder,
with a SHA/size manifest and regeneration instructions. All task writes are
owned apart from the disclosed compiler-temp uncertainty. No private fixture,
scratch search, historical Eye answer, game/save/Steam/login, package download,
contact/external research post, settings, other-process intervention or
other-clone write occurred. Shared ledger/map/README/AGENTS were not edited;
the research-map build was not run. The owner's 98% plus certified-equivalence
rule is unchanged. Lane 1 receives only this task's pending handoff. Artifact
budget and Git delivery follow this report checkpoint.

NEXT: Build an exact simultaneous reset-to-copy bridge propagator and test it
on these two 995 true-keyword 1x naming subtrees.
'''
 (ROOT/'notes/MIDDLE_OUT_FREE_NAMING_20261104.md').write_text(report)
 pending='''|Date / Tier|Hypothesis|Test|Verdict / numbers|Limits|
|---|---|---|---|---|
|2026-11-04 / Tier1 / 1003-copy-lemma|Copied passages may determine a useful middle search chart.|Exact relative-state algebra; 12 reduced cases and 4 full-size true-key plants.|UNCLEAR / COPY_RELATIVE_STATE_ONLY: 691,200 transition checks, 2,448 paired positions; zero absolute naming bindings without entering-state constraints.|Common plaintext is a framing premise; isomorph alone does not establish it.|
|2026-11-04 / Tier1 / 1003-middle-out|Starting inside copies may let the 151-letter census exhaust.|Exact complete middle-out engine; 12 complete set comparisons, 4 full-size controls, 3 faults; two 995 true-keyword 300 s pilots.|UNCLEAR / MIDDLE_SAME_WALL: 217,021,440 / 270,154,752 nodes; 427,922 / 18 seed completions; 0 reset connections, 0 witnesses. No ladder, gate or Eye run.|Different counters from 995 V3's 284/258 proposals; capped work is UNKNOWN, not exclusion. [Report](../MIDDLE_OUT_FREE_NAMING_20261104.md).|

Starting inside a copied passage produced many local words but did not connect either planted search back to the common reset. No Eye input was read or hashed, and the failed pilot stopped the ladder, owner gate and Eye run.
'''
 (ROOT/'notes/pending/step1003_IDEAS_ROWS.md').write_text(pending)
 files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()]
 write(R/'GENERATED_MANIFEST1003.json',dict(files=files,total_bytes=sum(p['bytes']for p in files),generated_files=len(files)))
 write(R/'ACCOUNT1003.json',dict(report_utc=now['utc'],awake_seconds=now['awake_seconds'],machine_seconds=now['machine_seconds'],awake_cap_seconds=14400,machine_cap_seconds=18000,max_numerical_workers=2,all_task_children_completed=True,accounting=now['accounting']))
 clock('stage6_report_complete')
if __name__=='__main__':main()
