"""Record the predeclared scientific stop, manifests and compact handoff."""
from gp1040_common import *
def stop_receipts():
    clock('stage4_plants_only_closeout_start');p=read(R/'PRIORS1040.json');assert p['status']=='PRIOR_NO_GAIN'and not p['stage3_admitted']
    names=[(arm,variant,i)for arm,variant in [('order5','new_plant'),('prior','new_plant'),('prior','old_plant'),('prior','new_null')]for i in range(4)]
    rows=[dict(arm=arm,variant=variant,case=i,status='NOT_RUN_PRIOR_NO_GAIN',true_body_depths=None,true_uniform_depth=None,true_ranks_at_8_12_16_20_24=None,null_end_depth=None,first_loss_anatomy=None)for arm,variant,i in names]
    stop=dict(status='NOT_ADMITTED_PRIOR_NO_GAIN',utc=dt.datetime.now(dt.timezone.utc).isoformat(),reason='The corrected sentence-only heldout test requires >=.15bits/character gain in BOTH alphabets. At least one alphabet fails. Model definitions and parameters unchanged; invalid first sample and fresh corrected sample preserved.',failed_alphabets=[dict(A=r['A'],gain=r['gain_first12_bits'])for r in p['heldout']if not r['passes']],priors=pin(R/'PRIORS1040.json'),source_quality_correction=pin(R/'SOURCE_QUALITY_CORRECTION1040.json'),candidate_calls=16,executed_calls=0,cap_seconds_if_admitted=240,width_if_admitted=8192,depth_if_admitted=32,plants=pin(R/'PLANTS1040.json'),no_eye_read=True)
    write(R/'REPLAY_PROTOCOL1040.json',stop)
    write(R/'REPLAY_OUTPUT_SEAL1040.json',dict(status='NO_CALLS_NO_OUTPUTS',calls=[],protocol=pin(R/'REPLAY_PROTOCOL1040.json'),truth_grading_performed=False))
    write(R/'GRADES1040.json',dict(status='PRIOR_NO_GAIN',grades=rows,scope='No GROW2 call admitted; null depths and true ranks are unmeasured, not zero or failures atdepth0. No JOINS_WERE_WALL/PRIOR_HELPS/DEPTH_PASS/SAME_WALL inference.',readable_recovered_messages=0))
    write(R/'PILOT1040.json',dict(status='NOT_ADMITTED_PRIOR_NO_GAIN',calls=0,books_consumed=[],reserved_pilot_ids=read(R/'RESERVATIONS1040.json')['pilot_ids'],owner_gate_protocol_frozen=False,owner_gate_calls=0,eye_calls=0,reason='Stage1stopped before Stage3; no pilot or owner-gate admission.'))
    write(R/'STOP_ANATOMY1040.json',dict(status='PRIOR_NO_GAIN_BEFORE_SEARCH',per_plant=rows,language_anatomy=[dict(A=r['A'],first12=r['per_first_n'][11],gain=r['gain_first12_bits'],selected=r['selected'],passes=r['passes'])for r in p['heldout']],search_anatomy='Unmeasured: no true prefix ever entered a beam. Competing prefixes, body-group loss events and local true-letter ranks cannot be reported without violating the stop rule.',needed_change='Develop a stronger sentence-opening Finnish word prior on disjoint development books, then evaluate on entirely fresh heldout books before authorizing any GROW2 growth. All used heldout books are now exposed development material.'))
    # Authenticate inherited wrappers at the original stage0 revision; their
    # scientific kernels were pinned before use. This supplementary hash is late.
    head=next(h['head']for h in read(R/'FRESHNESS_INITIAL1040.json')['heads']if h['root']==str(ROOT)and h['ref']=='HEAD');supp=[]
    for name in ['gr1029_helpers.py','gr1029_runner.py','m76_1025_oracle.cpp']:
        path=ROOT/'scripts'/name;raw=subprocess.check_output(['git','show',head+':scripts/'+name]);assert hashlib.sha256(raw).hexdigest()==sha(path)
        supp.append(dict(**pin(path),equals_stage0_revision=head))
    write(R/'SUPPLEMENTARY_PINS1040.json',dict(status='PRESERVED_SINCE_STAGE0',recorded_utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=supp,timing='Supplementary wrapper/oracle hashes recorded at close; equality to the original stage0 commit checked. Main engine, grader, null kernels and score assets were stage0pins. No retrospective claim that these supplementary hashes were recorded earlier.'))
    write(R/'RESOURCE1040.json',dict(start_utc=START.isoformat(),numerical_workers_max=1,workers_max=2,initial_audit='Initial protected-filtered but all-history metadata scan was abandoned by Ctrl-C before any output inventory; replaced with finite1004/1006..1039scan. A short overlap of two owned metadata workers occurred during replacement; no numerical worker overlapped another numerical worker.',conservative_extra_seconds=60,clock_policy='Every elapsed UTC second charged plus60seconds for short metadata/compile/IO overlaps; owner-declared never-sleep Mac; no system/event/power logs.',process_probe='A name-filtered attempt to locate only the owned audit helper failed because process enumeration is unavailable; returned no process list or IDs. Ctrl-C was then sent only through its known exec session. No other process/job access or signals.',all_helpers_finished=True,forbidden_paths_read_or_hashed=False,scientific_stop='Threshold rule, not an external blocker or time cap.'))
def manifest():
    files=[]
    for path in sorted(G.rglob('*')):
        if path.is_file():files.append(dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=sha(path)))
    write(R/'GENERATED_MANIFEST1040.json',dict(files=files,files_count=len(files),bytes_total=sum(x['bytes']for x in files),regeneration=['/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_stage0.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_sources.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_build.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_priors.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_plants.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_verify_priors.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_recount.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_correct_sources.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_priors_v2.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_build_plants_v2.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_verify_priors.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_recount.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_report.py','/Users/vycdev/eyeloop/venv/bin/python scripts/gp1040_finish.py manifest'],reproduction_scope='These commands describe both source versions. The committed v2 filter is the corrected one; exact v1source is preserved in the stage1commit. Snapshot metadata/procedural stop receipts and audits are versioned separately; source seeds/URLs/count hashes in RESERVATIONS/PRIORS/PLANTS. V1is preserved development, never valid sentence-start gate evidence.',environment='Python3.12,numpy,macOSclang++; public Gutenberg sources fetched without login; serial numeric worker; task-local temp/cache.',no_bulk_committed=True,warning='Source/reservation audits are snapshot-dependent. Replay on an existing receipt directory is prohibited; use a new owned directory and new startclock to regenerate. No growth command is in this reproduction because the prior gate fails.'))
def verify_close():
    clock('closeout_verification_start')
    for path in (ROOT/'scripts').glob('gp1040_*.py'):ast.parse(path.read_text())
    for p in read(R/'PINS1040.json')['files']:assert sha(p['path'])==p['sha256']
    for p in read(R/'GENERATED_MANIFEST1040.json')['files']:
        assert (ROOT/p['path']).stat().st_size==p['bytes']and sha(ROOT/p['path'])==p['sha256']
    assert read(R/'RECOUNT1040.json')['growth_calls']==0
    assert read(R/'RECOUNT1040.json')['full_plant_characters_reencrypted']==4108
    assert read(R/'PRIOR_VERIFICATION1040.json')['status']=='PASS'
    assert read(R/'FRESHNESS_DELTA1040.json')['status']=='PASS_NO_FOREIGN_SOURCE_USE'
    assert read(R/'PILOT1040.json')['owner_gate_calls']==0
    write(R/'CHECKS1040.json',dict(status='PASS',python_syntax=True,all_historical_pins_preserved=True,all_generated_manifest_hashes_verified=True,independent_likelihoods=True,independent_nulls=True,full_synthetic_reencryption_characters=4108,growth_calls=0,owner_gate_calls=0,eye_calls=0,shared_ledger_edits=False,research_map_build_run=False,artifact_budget='Run on staged changes before each commit; final result recorded in git output.'))
    clock('stage4_complete',verdict='PRIOR_NO_GAIN')
    now=dt.datetime.now(dt.timezone.utc);write(R/'ACCOUNTING1040.json',dict(start_utc=START.isoformat(),finish_utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),charged_seconds=(now-START).total_seconds()+60,ceiling_machine_minutes=200,hard_awake_hours=4,closeout_reserve_minutes=20,all_workers_finished=True,verdict='PRIOR_NO_GAIN'))
if __name__=='__main__':
    mode=sys.argv[1]if len(sys.argv)>1 else'stop'
    if mode=='stop':stop_receipts()
    elif mode=='manifest':manifest()
    elif mode=='verify':verify_close()
