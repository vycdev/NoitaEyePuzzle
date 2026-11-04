"""Compact closeout, independent preservation, ignored bulk manifest and handoff."""
from fl1024_common import *
def main():
 clock('stage5_close_before');price=read(R/'PRICE1024.json');ctrl=read(R/'CONTROLS1024.json');rec=read(R/'RECOUNT1024.json');pilot=read(R/'PILOT1024.json');easier=read(R/'EASIER1024.json')['rows'];an=read(R/'ANATOMY1024.json');rank=read(R/'RANK_REPLAY1024.json');assert not price['proceed'],'passing branch requires actual gate/Eye closeout'
 preserved=[]
 for z in read(R/'PINS1024.json')['files']:
  p=Path(z['path']);p=p if p.is_absolute()else ROOT/p;assert sha(p)==z['sha256'],str(p);preserved.append(dict(path=z['path'],sha256=z['sha256']))
 write(R/'PRESERVATION1024.json',dict(passed=True,files=preserved,earlier_assets_unchanged=True,eye_packet_hash_only=True,eye_packet_parsed=False,only_owned_paths_written=True))
 write(R/'GATE_RESULT1024.json',dict(status='NOT_RUN_NO_QUALIFYING_VARIANT',passed=False,positives=0,positive_passes=0,negative_calls=0,negative_empty=0,caps=0,unrun_calls=252,unrun_unknown=True,reason='S recovered no hard truth by600;L failed frozen full-census control;LS notadmitted; no frozen C or freshplants'))
 write(R/'EYE_RESULT1024.json',dict(status='NOT_RUN_GATE_NOT_AUTHORIZED',null_calls=0,eye_calls=0,null_keys=0,eye_keys=0,null_caps=0,eye_caps=0,remaining_null_calls=1632,remaining_eye_calls=408,packet_read_for_conditioning=False,readable=False))
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(G/'GENERATED_MANIFEST1024_DETAILS.json',files)
 # Details also get a compact committed TSV (one row per file, no bulk text).
 tsv=R/'GENERATED_MANIFEST1024_00.tsv';tsv.write_text('sha256\tbytes\tpath\n'+''.join(f"{z['sha256']}\t{z['bytes']}\t{z['path']}\n"for z in files))
 write(R/'GENERATED_MANIFEST1024.json',dict(files=len(files),bytes=sum(z['bytes']for z in files),manifest_sha256=sha(tsv),manifest=tsv.name,seed_namespace='1024xxxxxx;exactPRNGseed1024100000',dependencies='Python3.12,numpy,Appleclang++17mode; no installs',regenerate_native='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/fl1024_regenerate.py',reproduction='Initial one-shot run: stage0,sources,build,controls,pilot (active original controller followed by easier once; final reproduction driver runs easier directly); failed-price branch: anatomy,rank_replay,certificate_controls,request,recount,close. Every script has fl1024_ prefix. Earlier exposed inputs are read at exact paths pinned in PINS1024/CALLS; copies and every native input/output are listed here. Repeating a puzzle search is not a fresh gate.',ignored=True))
 mins=elapsed()/60;write(R/'ACCOUNTING1024.json',dict(start_utc=START.isoformat(),end_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),conservative_machine_minutes=mins,awake_minutes=mins,limit_machine_minutes=210,limit_awake_minutes=240,closeout_reserve_minutes=20,numerical_workers=1,native_call_wall_seconds=sum(z['wall_seconds']for z in records(G/'CALLS1024.jsonl')),helper_processes_remaining=0))
 hardlines=[]
 for v in ['L','S','LS']:
  for bid in ['PG52999','PG78723']:
   r=next((r for r in pilot['rows']if r['variant']==v and r['book']==bid),None)
   hardlines.append(f"|{v}|{bid}|"+(f"{r['first_truth_seconds']:.3f}|{r['nodes_to_truth']}|recovered|"if r and r['truth']else f"not reached|{r['nodes']:,}|capped at {r['seconds']:.3f}s|"if r else'not run|not run|dropped control / LS not admitted|'))
 anatomy=[]
 for r in an['rows']:
  anatomy.append(f"|{r['variant']}|{r['book']}|{r['bindings']}|{r['nonfirst']}|{r['sum_rank_minus_one']}|{r['max_rank']}|")
 request=read(R/'REQUEST_DRAFT_1024.json')
 text=f'''# Finnish language ordering and suffix reachability — step 1024

Readable text appeared only in synthetic controls and truth-supplied diagnostics. No Eye text was decoded or read for conditioning.

Start **{START.isoformat()}**, lane 3. Closeout checkpoint **{mins:.3f} conservative machine/awake minutes**; ACCOUNTING1024 gives the exact charge. All elapsed UTC seconds, including orchestration, model loading and Git, are charged. One serial numerical worker; 210 machine minutes including 20 reserved for closeout and the four-hour awake ceiling. The helpers are finished. Owned paths are scripts/fl1024_*, results/finnish_language_relation_1024_20261104/, this report and notes/pending/step1024_IDEAS_ROWS.md. No shared ledger, README, AGENTS or map edit.

## Pins, freshness and source-label correction

PINS1024 authenticates the 1022 J source/binary and PRUNE1022, GATE1017/GATE1022, 1019 P1 source, both immutable MODELS1013 order-5 models, physical replay, 1011 checker and 959 null builder. The 933 packet SHA is 92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f; it was hashed without parsing. RESERVATIONS1024 audits **12,166 committed metadata files** across three clones, including used_ids and 1021/1023 pins. No fresh gate book was selected or planted because development did not qualify.

The task wording calls PG78723 Finnish, but its pinned PROFILE78723 input is A27 and the 1016/1017 receipts classify it as English. It is tested unchanged with the pinned A27 English model; PG52999 uses the pinned A30 Finnish model. PG78723 is not one of the four 1017 Finnish gate truths (PG53397, PG52687, PG52989, PG38133). The three easier truths are the prior1022Jsuccesses PG53397, PG52687 and PG38133; PG52989 is an additional diagnostic. ADMINISTRATIVE1024 records this task-wording correction before those calls, and the separate once-only helper needed because the active hard controller had already loaded an unnecessary easier-stage guard. No hard call or failed control was repeated.

## Variants and control result

**S passes; L is dropped; LS is not admitted.** All variants start from J. L uses the P1 1:4 ANNEAL-then-LDS order, preserving the original MRV branch variable and candidate set; model scores order letters and forced continuations. It does not silently substitute 1019 P2 H_SEED. S propagates origin-site sets through remaining suffixes as an overapproximation; an empty set proves impossibility. Probe work exhaustion and saturation admit MAYBE. SOUNDNESS1024.md proves both completeness and the suffix relaxation. The unchanged original consumer alone emits full keys.

S matches **12/12 complete reduced sets**, the independent physical oracle and BASE/J, **4/4 English truths**, and **20/20 Finnish negatives**, all exhaustive. Reset and unconditional unsound-prune faults change the finite answer set and are caught. Reversed-language-order fault5 preserves all 12 S answer sets; it is passive for S, whose search has no language ordering, and is not evidence validating L's model order. No failed variant is repaired after exposure.

L matches all 12 complete reduced sets and emits the expected English EN0 key at **0.384540 seconds / one exact node**, then its full census caps at **10.0148 native seconds**, 185,344 nodes. The self-imposed control freeze required a complete census even for the four full-size English truth controls; this is stronger than the task's explicit complete-set requirement on the reduced cases and is a limitation of this run. The cap is retained as a failed control, without a retry, larger cap, regrade or solver repair. It does not demonstrate lost answers or slow first-truth recovery. The other full-size L controls and its fault suite were not reached. LS cannot be admitted under the explicit both-variants-pass rule. Only pre-exposure compiler fixes moved a declaration and cast a byte origin to int.

## Hard-positive pilot

Development only; no gate credit. Full729/900 keyword domains are retained, including PG78723's difficult (25,7) rather than supplying it. Every output was sealed before comparing the exposed answer. Capped time-to-truth is censored, never replaced by cap time.

|Variant|Truth|Time to truth|Final naming nodes|Status|
|---|---|---:|---:|---|
'''+ '\n'.join(hardlines)+f'''

The easier development cohort recovers **{sum(r['truth']for r in easier)}/4** exact truths; its results are in EASIER1024. The required prior-successful indices0/1/3 recover **{sum(easier[i]['truth']for i in[0,1,3])}/3**. **No C is frozen.** S recovers neither hard truth within600seconds. The pilot condition is false, so the PRUNE1024 freeze, fresh GATE1024/EYE_RUN1024 freeze and fresh plants are not started. This is the requested qualification stop, not an external implementation blocker. Conditional gate/Eye helpers are present but unexecuted and have no validation credit. The planned gate replaces the old first-plant estimator with positives first and two-failure/60-minute stopping; it was never run.

## Truth-path rank anatomy

Both hard truths are physically replayed, then traced with the exact planted keyword and naming supplied solely for diagnosis. Native L and S traces reach the complete planted text; they are not recovery successes. A separate Python implementation recomputes every L MRV choice, conditional fifth-order score and rank from the model bytes and matches the native trace.

|Order|Truth|Bindings|Non-first bindings|Sum(rank−1)|Maximum rank|
|---|---|---:|---:|---:|---:|
'''+ '\n'.join(anatomy)+f'''

ANATOMY1024 and RANK_REPLAY1024 give depths57–60, frontier positions, true/best scores, gaps and the free-form versus later bindings. They distinguish conditional local ranking from a global plaintext rank; they do not imply a model-based impossibility. Any truth needing more non-first choices than an active LDS band cannot yet be visited, even if a legal naming exists. The L pilot is unrun, so there is no claim that its600second budget would or would not reach those bands. The four random conditioned fork letters are not natural-language continuations, and their ranking is explicitly separated.

## Gate, Eye boundary and request draft

Gate **NOT_RUN_NO_QUALIFYING_VARIANT**: positives0/4, negatives0/248, caps0, all252calls UNKNOWN/unrun. Owner rule remains >=3/4 at98% with every residual certified by the pinned1011checker and every key independently re-encrypting all9bodies; every negative must exhaust empty. The unchanged checker passes exact and available leading-equivalence controls in CERTIFICATE_CONTROLS1024. No retries or gate regrading occurred.

Eye-parent nulls **0/1632**, Eye forms **0/408**, keys0, caps0. No null was constructed and no parent packet was parsed. All408A30effective forms remain untested on the eyes. The gate condition forbids Stage4, so there is no readable Eye result, family exclusion, cipher SIGNAL or Tier2promotion.

REQUEST_DRAFT_1024 is unsubmitted. It proposes a fresh Finnish gate with positive cap1800seconds and the frozen S consumer, costing **{request['conservative_projected_gate_seconds']/60:.3f} minutes plus separately reserved preparation**, computed as4×1800+248×{request['negative_mean_wall_seconds']:.6f}measured negative wallseconds. A600second miss does not predict recovery by1800. The draft lists the complete1632null/408Eye remainder, fixed959seeds1024900004..1024900007 and mandatory nulls-first boundary. It claims no successful long-job calibration.

## Recount, preservation and reproduction

Separate RECOUNT1024 verifies **{rec['total_native_calls']} native calls**, **{rec['fullsize_witnesses_physically_replayed']} full-size witness replays**, **{rec['characters_reencrypted']} characters**, and **{rec['reduced_witnesses_physically_replayed']} reduced witness replays**. Fault outputs receive no recovery credit; truth-supplied diagnostics are counted separately. All twelve independent complete oracles are recomputed without search. PRESERVATION1024 verifies every earlier pinned byte. Bulk binaries, exact inputs/outputs, metadata audit, answers and diagnostics stay ignored with SHA/size rows in GENERATED_MANIFEST1024_00.tsv. No package was installed. Python was not on this shell's PATH, so all successful commands used /Users/vycdev/eyeloop/venv/bin/python explicitly.

No private fixture or historical Eye answer, game/save/login, contact/external research post, another clone write, jl964/long-job access, unrelated process intervention, settings, power or event logs occurred. Git pushes are the requested repository publication. Artifact-budget checks run on staged own files; lane1 owns ledger folding and map generation.

NEXT: Run a new frozen L control/pilot separating full-size truth recovery from reduced complete-set validation, then test the hard relation plants.
'''
 (ROOT/'notes/FINNISH_LANGUAGE_RELATION_20261104.md').write_text(text)
 pending=ROOT/'notes/pending/step1024_IDEAS_ROWS.md';pending.parent.mkdir(parents=True,exist_ok=True);pending.write_text('''S preserved complete reduced answers, English truths and Finnish empty negatives, but both hard exposed truths still capped at600seconds. L found the first English truth quickly but failed the stricter frozen complete-census control, so no fresh gate or Eye/null run was authorized.

|Tier|Hypothesis|Test|Result|Numerical receipt|
|---|---|---|---|---|
|1|A sound suffix origin-reachability relaxation makes Finnish relation-form recovery practical|12complete finite sets;4English truths;20Finnish negatives;2hard exposed600second calls|UNCLEAR|S passes controls,0/2hard truths;no frozenC;[report](../FINNISH_LANGUAGE_RELATION_20261104.md)|
|1|Pinned P1 language order accelerates complete relation naming|12finite sets and English EN0 complete-census control|UNCLEAR|12/12complete sets;EN0truth .384540s then10.0148s censuscap;L dropped unchanged;LS notadmitted| 

NEXT: Run a new frozen L control/pilot separating full-size truth recovery from reduced complete-set validation, then test the hard relation plants.
''')
 clock('stage5_close_checkpoint',machine_minutes=elapsed()/60,readable_eye=False)
if __name__=='__main__':main()
