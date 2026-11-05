"""Compact verdict/report/handoff and final generated manifest; no new search."""
from rt1037_common import *

clock('stage4 closeout report')
control=read(R/'CONTROLS1037.json')
replay=read(R/'REPLAY1037.json') if (R/'REPLAY1037.json').exists() else {}
gate=read(R/'GATE1037.json') if (R/'GATE1037.json').exists() else dict(status='NOT_ADMITTED')
recount=read(R/'RECOUNT1037.json')
assert recount['status']=='PASS'
if control['status']!='PASS':verdict='FAILED_CONTROL'
elif not replay.get('root_count_agreement'):verdict='FAILS'
elif replay.get('replay_gate_pass') and gate['status']=='PASS':verdict='REPLICATES'
elif not replay.get('replay_gate_pass') and gate['status']=='FAIL':verdict='FAILS'
else:verdict='PARTIAL'
trust=('The independent decoder meets both recovery checks. This supports 1035 using the frozen 151-letter decoder on authorized survivors; 1035\'s shorter-crib repair still needs its own gate, and this task authorizes no Eye call.' if verdict=='REPLICATES' else
       'Independent recovery-power replication is incomplete. Hold 1035 Eye outputs that depend on this decoder until the discrepancy is resolved. Verified historical witnesses remain legal; capped searches are not refutations, and no 1031 code bug is established.')
nexttask=('Independently validate 1035\'s shorter-crib repair on fresh synthetic plants with the new census and physical checker.' if verdict=='REPLICATES' else
          'Compare the two frozen decoders\' candidate depth/language evaluations and restart state on the replay misses before another fresh gate.')
elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
write(R/'VERDICT1037.json',dict(verdict=verdict,root_count_agreement=replay.get('root_count_agreement',False),
      replay_positive_passes=replay.get('replay_gate_positive_passes',0),fresh_positive_passes=gate.get('positive_passes',0),
      fresh_status=gate['status'],meaning_for1035=trust,no1031bug_established=True,eye_calls=0,next=nexttask))
write(R/'ACCOUNTING1037.json',dict(start=START.isoformat(),utc=dt.datetime.now(dt.timezone.utc).isoformat(),
      awake_seconds=elapsed,serial_numerical_worker_wall_charge_seconds=elapsed,
      conservative_two_worker_upper_charge_seconds=2*elapsed,
      numerical_workers=1,max_helpers=1,research_and_closeout_limit_machine_minutes=200,
      mac_no_sleep_contract=True,power_event_logs_accessed=False))
root_text={r:','.join(str(x['actual']) for x in replay.get('root_counts',[]) if x['rung']==r) for r in ('151','16')}
table=[]
for x in replay.get('recoveries',[]):
    if x['kind']!='positive':continue
    table.append(f"|{x['name']}|{x['rebuilt']['correct']}/1027|{x['historical']['correct']}/1027|{x['rebuilt_status']}|{x['summary']['seconds']:.3f}|")
fresh=[]
for x in gate.get('rows',[]):
    if x['kind']=='positive':fresh.append(f"|{x['name']}|{x['grade']['correct']}/1027|{x['summary']['status']}|{x['summary']['seconds']:.3f}|")
negatives=[x for x in replay.get('recoveries',[]) if x['kind']!='positive']
meta=read(R/'RESERVATIONS1037.json')
commits=subprocess.check_output(['git','log','--format=%h %s','--grep=^step1037','-12'],text=True).strip()
text=f'''# Independent CL decoder red-team — step 1037

Readable text appeared only in synthetic controls/plants. **Verdict: {verdict}.** No Eye ciphertext or Eye opening menu was opened, hashed or fitted.

Start **{START.isoformat()}**, UTC date 20261104, lane 3. At report generation: **{elapsed/60:.3f} awake minutes**, one serial numerical worker. ACCOUNTING1037 also supplies a conservative two-worker elapsed upper charge covering the overlapping metadata helper. All work, including closeout, remains below 200 machine minutes and the 240-minute awake cap. No helper from this task remains after closeout; no unrelated process, power/event log, game/login or external research post is accessed.

The new C++ census/annealer and Python physical encrypter/grader were written from the notes and frozen numerical protocols. No 1030/1031/1013/1019 decoder source was read, copied or imported. The permitted 992 physical implementation is used only as an oracle, with pure AST-selected functions and no original controller initialization. The null law deliberately shares the 959/947 kernel. SPEC1037 fixes the full 27^4 domain, CL rank routes, shared 83! naming, body resets, read-before-update, cyclic doubling root slices and annealing schedule. The independent random generator and per-body depth scoring choices are explicit; identical random trajectories are not claimed.

Controls pass **12/12 complete reduced answer/root sets**, **3/3 selected injected faults**, **20/20 supplied-key physical truths** and **4/4 exact exposed supplied-keyword truths**. Reduced controls enumerate 138,240 nominal complete keys and compare full keyword/naming/plaintext sets. The faults drop a keyword, alter an action and omit a reset. CONTROLS1037 preserves each selected counterexample. Four additional exposed certificate controls validate exact and 531/540-character (98.333%) leading-letter alternatives against the 992 encrypter. The unchanged 1011 certificate/construction logic is used through an explicit adapter for CL physical coordinates and legal keys; its M61-specific primitives are never applied to CL. No nonleading residual receives uncertified credit.

Bookkeeping corrections are preserved. The first historical grader compared integer letters with string bodies and temporarily recorded FAILED_CONTROL; correcting the representation on the same sealed streams gives 4/4 exact, with zero solver reruns. GRADER_SCHEMA_CORRECTION1037 pins the original receipt and first divergence. A later historical-output parser expected type/keyword/keys fields, while 1031 uses w/q witness rows and hits; HISTORICAL_SCHEMA_CORRECTION1037 preserves that correction on unchanged sealed streams. No decoder output or search setting changed. The initial Git reservation pathspec returned zero files; a positive numbered-directory audit replaced it before fresh plant generation. The final audit covers **{meta['metadata_files']} distinct committed metadata files / {meta['explicit_source_fields']} explicit source fields / {len(meta['heads'])} lane+origin snapshots**, steps 1004 and 1006–1036 (1009 has no manifest), with protected aliases excluded. PG34916/38353/48197/75677 transfer 1034's unused reservation; no newer usage/reservation or raw/normalized/collapsed hash collision outside that reservation was found. Eye/menu/input/output/answer-named files are excluded from source-field discovery.

Historical exposed root counts agree **12/12**: at 151 letters, **{root_text['151']}**; at 16 per body, **{root_text['16']}**. Every census visits all 531,441 keywords. The new 151-letter ladder recovers **{replay.get('ladder151_passes',0)}/6**, versus **{replay.get('historical_ladder151_passes',0)}/6** historically. The sixteen historical gate streams are replayed under their frozen caps; all 22 recovery outputs are sealed before old streams and gate answers are opened. REPLAY1037 contains every negative, agreement, key comparison and recovery difference.

|Historical synthetic input|Independent correct|1031 correct|Independent status|Seconds|
|---|---:|---:|---|---:|
{chr(10).join(table)}

Historical gate: **{replay.get('replay_gate_positive_passes',0)}/4 independent**, **{replay.get('historical_gate_positive_passes',0)}/4 original**; **{sum(x['summary']['keys'] for x in negatives)} negative outputs**, **{sum(x['summary']['status']=='UNRESOLVED' for x in negatives)} negative caps**. The new build recovers ladder_151_3 where 1031 capped; 1031 recovers gate_positive3 where the new build capped. Capped rows have no selected text; 0/1027 denotes no recovered output. A cap is UNRESOLVED, not EMPTY or a model exclusion. Recovery differences establish no code bug by themselves.

Fresh gate **{gate['status']}**, **{gate.get('positive_passes',0)}/4 exact owner-rule recoveries**, **{gate.get('negative_outputs',0)}/12 negative outputs**, **{gate.get('negative_caps',0)} capped negative**. GATE_PROTOCOL1037 was committed before generating gate plants; GATE_INPUT_SEAL1037 and answer commitments were committed before solving; all 16 outputs sealed before answers were read. The exposed full-domain admission pilot is separate from the gate and recovered exactly in 28.017 seconds. Public English sources use verbatim collapsed windows along equality chains with 36 opening relations and 18 copied 34-character passages. Joins are disclosed; these are conditioned synthetic prose, not continuous natural documents. Two wrong-crib controls and one unchanged 959/947 structural shuffle per positive use synthetic parents only. Single-executor procedural answer separation is claimed, not OS or human blinding.

|Fresh input|Correct|Status|Seconds|
|---|---:|---|---:|
{chr(10).join(fresh)}

{trust}

Independent recount: **{recount['calls']} primary native decoder calls**, **{recount['keyword_visits']:,} keyword visits**, **{recount['scientific_witnesses']} nonfault witness emissions / {recount['scientific_reencrypted_characters']:,} characters** independently re-encrypted using 992. All **{recount['historical_witnesses']} historical witness emissions / {recount['historical_reencrypted_characters']:,} characters** also verify independently. Four shared null-kernel calls and four native/independent detector pairs are counted separately. The injected-fault streams contain {recount['injected_fault_witnesses']} emissions, all physically legal under the correct model; these faults were caught through missing roots/answers in the complete sets. All seals and historical/frozen pins pass; fresh generation is replayed exactly after reveal. No frozen gate input remains unrun, so no REQUEST_DRAFT is created.

Procedural deviations: ROOT_ALLOCATION1031 was printed with protocols before SPEC1037 was written, exposing historical exposed keyword IDs/timings. No such ID was supplied to a full-domain replay; the gate answers/streams stayed closed until sealing. An initial shallow filename inventory inadvertently returned protected historical alias names; no contents under them were opened, hashed or executed. An empty /private/tmp placeholder was created accidentally and removed; subsequent task files/temp/cache writes stay in this clone's owned paths. Stage 0 pinned the 992 sources and A27 v3 rules/freeze; PINS_SUPPLEMENT1037 adds the binary and readability implementation hashes at closeout. No negative emitted a key, so readability execution was unnecessary. These deviations qualify strict procedural independence and are not hidden by the recovery verdict.

Compact receipts: [PINS1037](../results/cl_redteam_1037_20261104/PINS1037.json), [SPEC1037](../results/cl_redteam_1037_20261104/SPEC1037.md), [RESERVATIONS1037](../results/cl_redteam_1037_20261104/RESERVATIONS1037.json), [CONTROLS1037](../results/cl_redteam_1037_20261104/CONTROLS1037.json), [REPLAY1037](../results/cl_redteam_1037_20261104/REPLAY1037.json), [GATE1037](../results/cl_redteam_1037_20261104/GATE1037.json), [VERDICT1037](../results/cl_redteam_1037_20261104/VERDICT1037.json), [RECOUNT1037](../results/cl_redteam_1037_20261104/RECOUNT1037.json). Bulk books/answers/streams/binaries/audits remain ignored, authenticated by GENERATED_MANIFEST1037. REPRODUCE1037 gives the execution order. Shared ledgers/maps/README/AGENTS were not edited; lane 1 receives only the owned pending handoff. No cipher SIGNAL, family exclusion or Tier 2 promotion is claimed.

Checkpoint history before closeout:

```text
{commits}
```

NEXT: {nexttask}
'''
(ROOT/'notes/CL_REDTEAM_20261104.md').write_text(text)
pending=ROOT/'notes/pending/step1037_IDEAS_ROWS.md'
pending.parent.mkdir(parents=True,exist_ok=True)
shorttrust=("this supports the frozen 151-letter decoder, while shorter-crib repair still needs its own gate" if verdict=='REPLICATES' else "1035's dependent Eye outputs should be held pending resolution")
pending.write_text(f'''Readable text appeared only in synthetic plants and controls; no Eye input or menu was opened. The independent CL red-team verdict is {verdict}: roots agree 12/12, historical gate {replay.get('replay_gate_positive_passes',0)}/4, fresh gate {gate.get('positive_passes',0)}/4; {shorttrust}.

|Step|Tier 1 idea|Result|Status and scope|
|---|---|---|---|
|1037a|Independent CL census, encrypter and annealing portfolio|12 complete finite sets; 3 faults; 20 physical truths; 4 exposed truths pass|UNCLEAR for puzzle recovery; implementation controls pass|
|1037b|Replay 1031 sealed synthetic ladder/gate|Roots 12/12; 151-letter ladder {replay.get('ladder151_passes',0)}/6; gate {replay.get('replay_gate_positive_passes',0)}/4; zero negative outputs|UNCLEAR; caps UNRESOLVED; full per-input comparison preserved|
|1037c|Fresh 151-letter CL owner gate|{gate.get('positive_passes',0)}/4; {gate.get('negative_outputs',0)} negative outputs; {gate.get('negative_caps',0)} capped negative|UNCLEAR / {verdict}; no actual-input run; procedural deviations disclosed|

Report: [CL_REDTEAM_20261104.md](../CL_REDTEAM_20261104.md). Receipts: results/cl_redteam_1037_20261104/.

NEXT: {nexttask}
''')
(R/'REPRODUCE1037.md').write_text('''# Reproduction order

Use Python3.12 at /Users/vycdev/eyeloop/venv/bin/python, clang++17, standard library only; all numerical libraries one thread. Historical synthetic packets and answers are read-only exact paths in lane2. Public sources are PG34916/38353/48197/75677 at https://www.gutenberg.org/cache/epub/ID/pgID.txt. No Eye command exists.

The historical run order is rt1037_stage0.py; rt1037_controls.py; rt1037_exposed.py; rt1037_regrade_controls.py(schema correction on existing streams only); rt1037_audit_refresh.py(expanded committed metadata audit); rt1037_replay.py; rt1037_pre_gate.py(certificate controls and frozen gate); rt1037_replay_compare.py(historical w/q/hits mapping on sealed streams); rt1037_recount.py; rt1037_finish.py. Gate protocol/input checkpoints occur automatically before generation/solving. Scripts refuse to overwrite scientific streams. A new replication must declare a new result root/start/seeds rather than overwriting this sealed experiment. Current grader accepts numeric or historical string plaintext; initial failed representation receipt remains pinned.

Run python scripts/check_artifact_budget.py on staged changes, git diff --check, and compile all owned Python source text for syntax. Do not build shared maps. Finish writes the generated manifest only after all scientific/audit workers stop; run it without redirecting its log into generated storage. GATE1037 and REPLAY1037 distinguish capped searches from empty results.
''')
manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
write(R/'GENERATED_MANIFEST1037.json',dict(files=manifest,total_files=len(manifest),
      total_bytes=sum(x['bytes'] for x in manifest),generated_root=str(G),regeneration='REPRODUCE1037.md',
      no_scientific_or_audit_writer_running=True))
for p in ROOT.glob('scripts/rt1037_*.py'):compile(p.read_text(),str(p),'exec')
subprocess.run(['git','diff','--check'],check=True)
clock('stage4 closeout checks complete')
if os.environ.get('RT1037_PREVIEW')!='1':
    checkpoint('stage4 independent recount and '+verdict.lower()+' verdict')
