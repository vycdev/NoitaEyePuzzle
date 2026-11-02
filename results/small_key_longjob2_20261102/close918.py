from common918 import *
checkpoint('closeout_before');t=time.monotonic();gate=read(R/'GATE_FREEZE.json');f31=read(R/'READABILITY_V31_A30_FREEZE.json')
for p,h in gate['files'].items():assert sha(ROOT/p)==h
for p,h in f31['files'].items():assert sha(R/p)==h
assert sha(R/'GATE.md')==gate['gate_sha256'] and sha(R/'READABILITY_V31_A30.md')==f31['rule_sha256']
assert read(R/'RECHECK_V31_A30.json')['label']=='PASS' and read(R/'RESUME_TEST.json')['label']=='RESUME_PASS'
assert read(R/'PILOT_GRADES.json')['label']=='PILOT_PASS' and read(R/'REQUEST_RECEIPT.json')['label']=='JOB_REQUESTED'
manifest=[]
for p in sorted(G.rglob('*')):
 if p.is_file():manifest.append(dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)))
write(R/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),bulk_is_ignored=True,main_gate_inputs_progress='results/small_key_gate/generated; sealed commitments in INPUT_COMMITMENT.json;56 finished chunks retained for job-copy resume'))
# Conservative allowance covers inline diagnosis, this metadata closeout and final receipts.
charge('stage4_diagnostics_closeout',max(15.,time.monotonic()-t))
ledger=[json.loads(x) for x in (R/'MACHINE.jsonl').read_text().splitlines()];machine=sum(x['seconds'] for x in ledger);fin=sum(x['seconds'] for x in ledger if x['stage'].startswith('stage4'));assert machine<=3000 and fin<=900
now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();h=read(R/'HELDOUT_V31_A30.json')
close=dict(label='JOB_REQUESTED (A27) + A30_RULE_FAILS',start_utc=START.isoformat(),checkpoint_utc=now.isoformat(),awake_seconds=elapsed,machine_seconds_conservative=machine,Finnish_machine_seconds_conservative=fin,awake_limit=14400,machine_limit=3000,Finnish_machine_limit=900,forecast_two_worker_hours=read(R/'INPUT_COMMITMENT.json')['forecast_two_worker_hours'],request_written=True,A27_gate_not_completed=True,A27_rule_unchanged=True,A30_label=h['label'],A30_accepted=h['accepted'],A30_natural_rejected=h['natural_rejected'],A30_validation_retained=h['validation_retained'],new_cipher_signal=False,readable_text='Two synthetic supplied-two-symbol pilot plants recovered exactly; one Finnish salad false positive under operational scorer; no Eye or unknown-message text.',raw_eye_reads=0,private_fixture_reads=0,helpers_stopped=True)
write(R/'CLOSE.json',close);checkpoint('research_complete',**{k:v for k,v in close.items() if k not in ['awake_seconds','start_utc','checkpoint_utc']});print(canon(close))
