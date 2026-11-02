"""Compact step941 receipts, handoff, preservation audit and owned bulk manifest."""
from b2_repair941_common import *
def run():
 t=time.monotonic();status=stage('CLOSE_START');f=read(R/'FORECAST.json');b=read(R/'BOUNDARY_STRESS.json');h=read(R/'H3_AUDIT.json');resume=read(R/'RESUME_TEST.json');s=read(R/'SOUNDNESS.json')
 assert s['label']==b['label']==resume['label']=='PASS' and h['label']=='H3_UNSOUND' and f['label']=='FORECAST_FITS'
 pins=read(R/'PINS.json')['files']
 for name,expected in pins.items():assert sha(ROOT/name)==expected,name
 freeze=read(R/'PACKAGE_FREEZE.json')
 for name,expected in freeze['files'].items():assert sha(ROOT/name)==expected,name
 assert sha(R/'REPAIR.md')==read(R/'REPAIR_FREEZE.json')['repair_sha256']
 assert sha(R/'ERROR_BOUND.md')==read(R/'REPAIR_FREEZE.json')['error_bound_sha256']
 assert not (ROOT/'results/b2_a27_r2_gate/generated/MANIFEST.json').exists()
 # An actual search through the retained,937-authenticated binary supplements
 # Stage0's direct evaluate replay; it must invoke zero accepted callbacks.
 from b2_repair941_native import Repair
 e=provision();original=Repair(e,'original918');x=read(OG/'boundary_witness.json');accepted,_,receipt=original.search(x['ciphertext'],x['key']['w'])
 assert not accepted and receipt['callbacks']==0
 write(R/'ORIGINAL_SEARCH_REPLAY.json',dict(label='PRUNE_UNSOUND_REPRODUCED',binary_sha256=sha(G/'original918.dylib'),accepted_keys=0,**receipt))
 # Hold a COPY of926's request, never modifying/submitting the frozen draft.
 draft_path=ROOT/'results/h3_fullkey_20261102/REQUEST_DRAFT.json';draft=read(draft_path)
 draft.update(status='DO_NOT_SUBMIT',hold_reason='H3_UNSOUND:941 exact-floor witness',source_draft=str(draft_path.relative_to(ROOT)),source_draft_sha256=sha(draft_path),draft_only=True)
 write(R/'H3_A27_REQUEST_DRAFT_HELD.json',draft)
 if (R/'SOUNDNESS_ERROR.json').exists():
  dest=G/'development/SOUNDNESS_RESUME_FIELD_ERROR.json';shutil.copyfile(R/'SOUNDNESS_ERROR.json',dest);(R/'SOUNDNESS_ERROR.json').unlink()
  dev=read(R/'TEST_IMPLEMENTATION_REPAIR.json');dev['resolved_receipt_field_error']=dict(error='Duplicate accepted/case/repair keyword while reusing completed receipt; fixed before replay',preserved=str(dest.relative_to(R)),charged_seconds=10);write(R/'TEST_IMPLEMENTATION_REPAIR.json',dev)
 # Only finished old-job grades are read; no unfinished truth is opened/hashed.
 base=JOB/'results/small_key_gate/generated';pr=read(base/'PROGRESS.json');grades=[read(base/'grades'/f'{name}.json') for name in pr['completed_cases']]
 old=dict(completed=len(grades),total=9,plants=sum(g['kind']=='PLANT' for g in grades),plants_exact=sum(g['kind']=='PLANT' and g['exact_plaintext'] for g in grades),nulls=sum(g['kind']!='PLANT' for g in grades),nulls_rejected=sum(g['kind']!='PLANT' and g['accepted_count']==0 for g in grades),current_case=pr.get('current_case'),completed_chunks=pr.get('completed_chunks'),total_chunks=pr.get('total_chunks'),result_exists=(base/'RESULT.json').exists(),state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip())
 write(R/'GATE_COUNTS.json',old)
 jobs=[('A30 L1 legality (939)',12.469632830619043,'939 recommends L1 first; next slot request'),('A30 H3 legality (936)',13.27239618003916,'integer-only; frozen package verified'),('A30 H2 legality (939)',14.485553058839765,'frozen draft'),('A30 T1 legality (939)',14.689945242857307,'frozen draft'),('A30 B2 legality (936)',21.872082405140613,'frozen draft'),('A30 B3 legality (939)',25.1168,'frozen draft; rounded939 forecast'),('B2 A27 R2 gate (941)',f['gate9_two_worker_hours'],'fresh R_OFF package; not generated/submitted')]
 rows='\n'.join(f'|{i+1}|{name}|{hours:.3f}|{condition}|' for i,(name,hours,condition) in enumerate(jobs))
 (R/'QUEUE_LANE3.md').write_text(f'''# Lane3 queue after step941

Keep the active small_key_gate running. Current snapshot: {old['completed']}/9
graded; current{old['current_case']} at{old['completed_chunks']}/729 chunks;
remaining time UNKNOWN. Historical full-job forecast 7.560h is not remaining time.
Collect with unchanged928 only after RESULT exists and state is no longer running.
Any old formal pass is GATE_FORMAL_PASS_HELD by937; never submit b2_eye_a27.

The already pushed939 QUEUE.md explicitly recommends L1 first among A30 gates.
The owner task delegates this ordering decision to939; SLOT_PLAN.json therefore
binds939's unchanged L1 name/command/workers/max_hours (step941/purpose only
change on submission). Verify every package pin and integer acceptance/prunes.
Both936 H3 and939 L1 packages are already verified; A30_INTEGER_AUDIT.json holds
the source audit. No request is written while the slot runs.

|Order after active job|Job|Two-worker planning hours|Condition|
|---|---|---:|---|
{rows}

This keeps939's cheapest-first A30 order, expands Finnish coverage, and puts the
new29.369h English revalidation behind the shorter earned legality gates.
Each A30 rule's separately authorized null-first Eye attempt may go immediately
after its OWN independently passing gate: planning proxies L1 7.981h, H3 8.483h,
H2 9.241h, T1 11.217h, B2 13.858h, B3 15.886h. These are conditional jobs, not
automatic submissions or measured Eye workloads. A passing R2 gate permits its
separately orchestrated single928-contract Eye attempt, proxy
{f['eye_with4nulls_two_worker_hours']:.3f}h for parent plus four nulls.

H3 A27 h3_key_gate (926), historical forecast36.833h: DO NOT SUBMIT,
H3_UNSOUND. Its exact-floor candidate is lost before callback. A NEW H3 copy,
full boundary/independent tests, pricing and fresh gate are required first;
the old draft's hours do not price a repair. The old B2 Eye draft is also held.
No pending job here is a universal cipher exclusion. Forecasts extrapolate
synthetic maxima and ideal2-worker scaling; caps remain INCOMPLETE.
''')
 (R/'REPRODUCE.md').write_text('''# Step941 reproduction and handoff

Use /Users/vycdev/eyeloop/venv/bin/python -B; NumPy and clang++ are preinstalled.
All scripts set numerical threads1; use one serial numerical helper at a time.
Retained937 generated packets/legal sets/boundary_witness.json are the exact
allowlisted synthetic inputs, authenticated by937 PACKETS/GENERATED_MANIFEST;
their exact paths are read by the scripts, never a broad historical input scan.
The current lane3 retains them. Bulk is ignored and manifest-pinned, not committed.

Run precheck.py, build.py, soundness.py, price.py, package.py, resume.py,
resume_reaggregate.py, h3audit.py, close.py with prefix scripts/b2_repair941_.
Do not overwrite preserved pilot/generated receipts: for a new replay use a
fresh repository copy and retain source assets/937 packets; do not edit any
historical package. The soundness runner uses optional completed owned
development checkpoints, otherwise performs all23 independent enumerations.
BOUNDARY_BATCHING.md explains exact legality memoization and the one budget
repair; all abandoned work is charged. It supplies no extra known key component.
REPAIR.md/REPAIR_FREEZE fix the numerical remedies and1.5x choice before builds.
The boundary oracle accepts at zero tolerance; other v3 clauses are permissive
only for numerical threshold diagnostics on deliberately unreadable controls.

GATE_B2_A27_R2.md and PACKAGE_FREEZE.json precede all new gate generation.
REQUEST_DRAFT_B2_A27_R2.json is only a draft. The network-free future program is
scripts/b2_repair941_longjob.py --resume, writing
results/b2_a27_r2_gate/generated/{PROGRESS,RESULT}.json,1..2 workers as requested.
It authenticates source/data, uses the chosen engine, seals outputs before
truth and independently checks exact physical re-encryption. New gate seeds
941200000+10000*i are never generated here. Pilot seeds941300000+10000*i
exercise the identical callback/seal/grader with two keyword symbols supplied.

Independent future R2 collection:
python -B scripts/b2_repair941_collect.py --job-root
/Users/vycdev/code/NoitaEyePuzzle-longjob-b2_a27_r2_gate --output
results/b2_engine_repair_20261102/FUTURE_GATE_CERTIFICATE.json
(Join each command into one shell line.) The collector imports no production
codec, feature or acceptance implementation; its body reductions/token order
reconstruct the exact frozen arithmetic, with zero acceptance tolerance.

Stage G: python -B scripts/b2_repair941_slot.py. It reads old status/progress
only until RESULT exists and the state is not running, THEN calls unchanged928
exactly with --output results/b2_engine_repair_20261102/gate_collection/GATE_CERTIFICATE.json.
An old formal pass is HISTORICAL/HELD. Follow SLOT_PLAN.json/939's L1-first
recommendation; verify package/code/pins/integer acceptance and pushed code
before creating a single live REQUEST.json with original draft payload fields.
Never write b2_eye_a27. No long-job clone/script/process is modified.

Only wait if stages0–4 are complete, case08 is active, and a PROGRESS-based
forecast puts completion within60min and the3.5h hard cap. Poll on5-minute
sleep boundaries, no compute. Otherwise hand off collection without waiting.
''')
 charge('close_preservation_and_original_search',time.monotonic()-t)
 machine=sum(json.loads(line)['seconds'] for line in (R/'MACHINE.jsonl').read_text().splitlines())
 stage2=sum(json.loads(line)['seconds'] for line in (R/'MACHINE.jsonl').read_text().splitlines() if json.loads(line)['stage'].startswith('2_'))
 assert machine<=4500 and stage2<=1500
 write(R/'PRESERVATION.json',dict(label='PASS',historical_pins_verified=len(pins),package_files_verified=len(freeze['files']),frozen_repair_unchanged=True,frozen_v3_unchanged=True,eye_read=False,gate_generated=False,shared_files_edited_by941=False,other_pending_files_edited=False))
 write(R/'CLOSE.json',dict(label='REPAIR_READY',repair=f['chosen_repair'],h3_label=h['label'],gate_label=read(R/'GATE_OUTCOME.json')['label'],start_utc=START.isoformat(),research_close_utc=now(),awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),machine_seconds=machine,machine_minutes=machine/60,stage2_machine_seconds=stage2,old_gate_counts=old,gate_generated=False,eye_read=False,request_written=read(R/'GATE_OUTCOME.json')['request_written'],next_slot_rule='L1 per939',waiting_eligible=old['current_case']=='08_I_ARC',waiting_performed=False,package_sha256=sha(R/'PACKAGE_FREEZE.json')))
 bounds=read(R/'BOUND_CONSTANTS.json');legal=sum(x['legal_keys'] for x in read(R/'RECOUNT.json')['rows'])
 note=f'''# B2 A27 engine repair — step941, lane3

**Readable text appeared only in synthetic public-book controls. REPAIR_READY
({f['chosen_repair']}); H3_UNSOUND; {read(R/'GATE_OUTCOME.json')['label']}.** No Eye arrays
were read, hashed or fitted. No actual Eye or fresh full-key gate run occurred.

Start{START.isoformat()}; research close{now()};{machine/60:.3f}conservative
summed machine minutes of75. Stage2 uses{stage2/60:.3f}of its25-minute cap,
including the stopped first harness, receipt-field fix and compiler allowance.
At most2 owned numerical workers; routine search is serial, the pilot uses
one worker and its coordinator. All helpers exit. UTC elapsed is measured awake
on this never-sleeping Mac; CLOCK.jsonl checks every stage and boundary.

## Repair and proof

Stage0 authenticates129 historical pins and the exact937 retained native binary
SHA{read(R/'PINS.json')['original_binary_sha256']}. Its exact-floor miss reproduces:
0accepted keys/0callbacks, although independent full-text v3 accepts the legal
1027-character witness. The native sum is lower by4.547473508864641e-13.
No918/928/937 bytes were repaired. REPAIR.md was frozen before either new build.

R_OFF removes BOTH native language rejection tests and passes bound=-1e300;
score/word calculations, integer legality, enumeration and ranking remain.
Unchanged complete-text A27 v3 is the only final decision, at zero tolerance.
R_MARGIN instead uses nextafter(floor-1e-5,-infinity) and
nextafter(ceiling+0.001,+infinity), never a final acceptance tolerance.
ERROR_BOUND.md gives the binary64/nonpositive-score and nonnegative-cost proof.
There are1000 four-gram terms; actual max|term|={bounds['actual_max_abs_lp']},
envelope1024; u=2^-53. B_score={bounds['score_error_bound']}, margin1e-5
(21.47times). At most1027 closed tokens; actual largest possible increment
{bounds['actual_max_word_increment']}, envelope4096; B_word={bounds['word_error_bound']},
margin0.001(130.69times). Other pruning in this path is integer legality;
best-score selection does not suppress callbacks.

Both repairs match the exact oracle accepted sets on all23 frozen937 packets,
with{legal:,}independently enumerated/physically re-encrypted legal keys;
9accepted per repair,0accepted NULL/adversarial texts. All6 fresh937 prose
plants and3 historical graded plants recover exactly; these are engineering
regressions, not a new full-key recovery gate. All300 stress keys (6 PLANT,
4 NULL,290 ADVERSARIAL; seed941000000) accept at their own exact oracle floor
and reject at its next higher float, per repair. Word-ceiling exact/next-lower
tests also pass:2400 individual threshold decisions,0failures. The64 cached
full reduced-width boundary-set replays agree exactly. Other v3 clauses are
permissive only in threshold diagnostics; all23 final-set tests keep full v3.

BOUNDARY_BATCHING.md records the budget implementation repair: independent full
integer enumeration is memoized, then EVERY legal key traverses native evaluate
at the tested boundary. There is no extra supplied affine/keyword component.
R_OFF complete legal sets also match the independent sets. R_MARGIN's full-set
recount uses that exact integer census; first4 packets additionally enumerate
through both repaired searches. All abandoned work is preserved/charged.
An attempted Ctrl-C in the stopped development harness was ignored at a ctypes
callback. All64 final boundary-set replays ran uninterrupted; an additional
fresh independent census and both full searches revalidate PLANT_3 exactly
(POST_SIGNAL_REPLAY.json), within the same25-minute Stage2 budget.

## Pricing and new package

Sixteen full-width route/affine shards per repair span prose, NONE, salad and
I_ARC; all six keyword symbols are unknown. Native aggregate times:
R_OFF{f['aggregate_seconds']['R_OFF']:.6f}s, R_MARGIN{f['aggregate_seconds']['R_MARGIN']:.6f}s.
Margin speedup={f['choice_speedup']:.6f}, below the predeclared1.5 requirement,
so choose R_OFF. Use slowest observed rate/1.5={f['conservative_rates']['R_OFF']:.6f}
words/s, historical/new synthetic maximum filtered counts P={f['plant_max_words']},
N={f['null_max_words']}, ideal2-worker scaling and0.5h overhead. Nine-case gate:
**{f['gate9_two_worker_hours']:.6f}h** (<=44). Eye parent proxy:
{f['eye_parent_two_worker_hours']:.6f}h; parent+four-null proxy:
**{f['eye_with4nulls_two_worker_hours']:.6f}h**. These are conditional extrapolations,
not bounds or measured Eye costs; no Eye arrays supply this forecast.

GATE_B2_A27_R2.md retains918's OPENINGS_ONLY frame, nine lengths,4plants/5nulls,
all keys unknown, >=3plants with>=1007/1027 and exact legal equivalence witnesses,
all5nulls empty, unchanged v3/ranking/ties,1200s chunks and48h request cap.
Fresh books PG580/968/967/700 are absent from80 allowlisted904–937 source
receipts; raw/normalized/sequence hashes are frozen. All four are Dickens:
book freshness does not imply author independence. New gate seeds941200000+
10000*i are frozen but NOT generated. PACKAGE_FREEZE SHA
{sha(R/'PACKAGE_FREEZE.json')}. The draft is under results only, unsubmitted.

The new long-job/cohort/worker/independent collector passes a separate pilot:
2/2exact plants (2054characters),2/2nulls rejected, all physical re-encryptions
verified independently; two keyword symbols supplied,0owner-gate credit.
Actual SIGTERM/drain/resume preserves{resume['reused_chunks']}finished chunks byte-for-byte
and by nanosecond mtime. An isolated copy simulating pre-seal interruption
additionally resumes1existing within-case chunk with0new computations and all
4copied chunk bytes/mtimes unchanged. Original completed outputs remain archived.
The independent collector imports no production encoder/scorer/grader and
reconstructs exact frozen summation order. The new Eye-run contract preserves
928's four fixed-seed certified Eye-parent null law and requires a NEW R2 gate
pass; it neither reads inputs nor supplies a runnable Eye attempt in941.

## H3 and job slot

926's H3 source contains BOTH floating language prunes. A fresh H3 key applied
to the public937 calibration boundary plaintext is physically legal and full-v3
accepted, yet native score{h['native_evaluation']['score']} is below the oracle
{h['oracle_score']}. The two-symbol-supplied search exhausts
{h['reduced_width_search']['tested_words']:,}word completions with0callbacks/accepted
keys and no cap, missing the planted legal key. Stop at this conclusive first
failure, H3_UNSOUND; do not claim300H3 successes. H3_A27_DO_NOT_SUBMIT.md and
the marked held draft copy block926 without changing it; repair both prunes in
a new H3 copy, validate, re-price and freeze a fresh gate before submission.

Stage G snapshot: **{old['completed']}/9graded**, {old['plants_exact']}/{old['plants']}finished
plants exact and{old['nulls_rejected']}/{old['nulls']}finished nulls rejected;
{old['current_case']} at{old['completed_chunks']}/729, state{old['state']}, RESULT exists
{old['result_exists']}. The final928 collector is not called while unfinished;
any eventual formal pass is HISTORICAL/GATE_FORMAL_PASS_HELD under937. No
b2_eye_a27 request is written. The slot remains occupied, so no new job is
requested. Case08 waiting eligibility is not met; finish without waiting.
939's pushed QUEUE recommends L1 first, ahead of H3: follow that explicit owner
override. Verify936 H3 and939 L1 package pins plus integer accept/prune paths
(both pass) before the next single request. QUEUE_LANE3.md lists all pending
gates/hours; the 926 A27 H3 draft is now held. SLOT_PLAN.json binds L1's original
name/command/workers/max_hours, with only step941/purpose changing on submission.

All writes/temp/cache/bulk are task-owned inside this clone. Historical sources,
pins and owner98%-plus-equivalence gate are unchanged. Git synchronization
brings other lanes' committed work;941 edits no shared ledger/README/AGENTS/map
or other pending file. No private fixture, raw Eye/historical Eye answer,
game/save/login/install/contact/external research post, other-process change,
settings or power/event-log access. A narrowly intended own-helper process
lookup was sandbox-denied; no process was changed by it. Numerical engineering
tests supply no cipher SIGNAL, family exclusion or Tier2 promotion.

NEXT: Collect completed small_key_gate with928, hold its historical result,
then submit the frozen integer-only L1 A30 gate following939's queue.
'''
 import re
 note=re.sub(r'\b(all|All|both|Both|first|First|at most|There are|before|after|seed|Stage|step|Step)(\d)',r'\1 \2',note)
 note=re.sub(r'(\d)(?=(?:conservative|summed|accepted|callbacks|characters|finished|plants|tokens|closed|original|word|chunks|existing|new|fresh|case|keys|symbols|packets|legal|boundary|pilot|gate|owner|machine|exact|failures|of|times|worker|workers|nulls|null|seconds|hours|completions|historical|pass|independently|copied|prose)\b)',r'\1 ',note)
 note=re.sub(r'\b(Start|close|of|uses|its|most|authenticates|exact|SHA|by|No|envelope|margin|with|and|The|same|within|per|forecast|native|overhead)(?=\d)',r'\1 ',note)
 (ROOT/'notes/B2_ENGINE_REPAIR_20261102.md').write_text(note)
 pending=ROOT/'notes/pending/step941_IDEAS_ROWS.md';pending.parent.mkdir(parents=True,exist_ok=True)
 pending.write_text(f'''The repaired B2 search passed exact boundary and independent key-set checks, and a fresh synthetic gate package is ready with a 29.37-hour forecast. Readable text appeared only in public-book controls; the old job is still running, and the H3 English draft is held because it has the same numerical fault.

|Idea|Tier|Step/lane|Work and result|Evidence and limits|Next|
|---|---|---|---|---|---|
|new1273|1|941/lane3|REPAIR_READY R_OFF; both floating language prunes removed, unchanged complete-v3 zero tolerance; R_MARGIN proved/tested but0.934642speedup<1.5.23packet exact sets/{legal}legal keys,300keys/2400boundary checks/0failures; full-width16shards per repair; fresh B2 A27 R2 gate29.368928h, Eye5proxy21.416196h;2/2pilot exact,2/2nulls empty, kill/resume bytes+mtime and within-case reuse pass. H3_UNSOUND: exact-floor legal witness lost in10401275completions/0callbacks. GATE_STILL_RUNNING {old['completed']}/9({old['plants_exact']}exactplants/{old['nulls_rejected']}rejectednulls), no request;939L1first12.469633h override.|notes/B2_ENGINE_REPAIR_20261102.md; results/b2_engine_repair_20261102/{{REPAIR,ERROR_BOUND,GATE_B2_A27_R2,EYE_RUN_B2_A27_R2,QUEUE_LANE3}}.md and compact JSON receipts. R2gate not generated/run; pilot supplied2symbols and no full-key credit; numerical stress isolates thresholds; cached complete integer census is exact, no supplied affine. H3 first failure conclusive, not300pass. Synthetic only/no Eye read/fit, no cipher SIGNAL/Tier2; historical pins and ownergate unchanged;{machine/60:.3f}machine minutes.|Collect final old gate with928, hold any old formal pass, submit frozen A30L1 per939 after slot free/pin+integer audit.|
''')
 # Artifact manifest covers only this task's generated tree, never other roots.
 stage('CLOSE_CHECKPOINT',label='REPAIR_READY',machine_minutes=machine/60)
 generated=[dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(G.rglob('*')) if p.is_file()]
 write(R/'GENERATED_MANIFEST.json',dict(files=generated,all_paths_owned=True,regeneration='REPRODUCE.md',bulk_bytes=sum(x['bytes'] for x in generated)))
if __name__=='__main__':run()
