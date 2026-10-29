"""Read-only scientific audit plus task-local delivery pins/manifest refresh. No generation."""
import os,sys
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
import json,hashlib,datetime,time
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated'
sys.pycache_prefix=str(G/'disabled_pycache')
def read(p):return json.loads(Path(p).read_text())
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,q):Path(p).write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
closure=read(O/'ACTUAL_READ_CLOSURE.json')
for x in closure['files']:assert pin(x['path'])==x,('runtime drift',x['path'])
for x in read(O/'PREPARED_PROTOCOL.json')['pins']:assert pin(x['path'])==x,('prepared pin drift',x['path'])
assert read(O/'PREPARATION.json')['status']=='PASS'
assert read(O/'REHEARSAL.json')['status']=='PASS'
assert read(O/'BOOTSTRAP_AUDIT.json')['engineering_only']
assert read(O/'CAPABILITY.json')['full_binding_successes']==2329
assert read(O/'CAPABILITY.json')['exact_effect_size_power_ceiling']<.8
assert not read(O/'CAPABILITY.json')['pass']
assert read(O/'DELIVERY.json')['status']=='INCOMPLETE_CAPABILITY'
assert read(O/'DELIVERY.json')['pilot']['status']=='NOT_RUN'
assert read(O/'DELIVERY.json')['main']['status']=='NOT_RUN'
assert not (O/'FREEZE.json').exists() and not (O/'PILOT.json').exists() and not (O/'MAIN.json').exists()
assert not list(G.rglob('pilot_packets.jsonl')) and not list(G.rglob('main_packets.jsonl'))
assert read(O/'HISTORICAL_REPLAY.json')['TS4_originals']==16
assert read(O/'HISTORICAL_REPLAY.json')['key_shuffled_controls']==4
assert read(O/'HISTORICAL_REPLAY.json')['TB3_actual_121_adapter']==8
assert read(O/'ALL_H_TRACES.json')['checks']==108
files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
write(O/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),regenerate='See REPRODUCE.md. Finalized after worker logs closed; generated/ ignored.'))
for x in read(O/'GENERATED_MANIFEST.json')['files']:assert pin(x['path'])==x
now=datetime.datetime.now(datetime.timezone.utc);start=read(O/'START.json');elapsed=max(now.timestamp()-datetime.datetime.fromisoformat(start['start_utc']).timestamp(),time.monotonic()-start['anchor_monotonic']+datetime.datetime.fromisoformat(start['anchor_utc']).timestamp()-datetime.datetime.fromisoformat(start['start_utc']).timestamp())
clock=dict(stage='delivery receipt audit',utc=now.isoformat(),charged_awake_seconds=elapsed,cap_seconds=start['cap_seconds'],basis='max anchored monotonic / UTC elapsed')
assert elapsed<start['cap_seconds']
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(clock)+'\n')
# These are delivery pins, not a post-hoc formal freeze.
code=[pin(O/name) for name in ['run.py','worker.cjs','encoders.cjs','analysis.py','scatter.py','independent.py','counter155.py','onset.py','shape.py','finalize.py','check_receipts.py','LAW.md','REPRODUCE.md']]
write(O/'FINAL_CHECK.json',dict(status='PASS',utc=now.isoformat(),charged_awake_seconds=elapsed,actual_read_files=len(closure['files']),applicable_historical_pins_matched=len(closure['historically_committed_read_pins_matched']),frozen_runtime_drift=0,formal_freeze=False,fresh_pilot_packets=0,fresh_main_packets=0,engineering_preparation='PASS',binding_capability='FAIL',pilot='NOT_RUN',main='NOT_RUN',uncertainty='NOT_RUN (saved-only engineering bootstrap exercised)',generated_files=len(files),generated_bytes=sum(x['bytes'] for x in files),delivery_code_pins=code))
print(json.dumps(dict(status='PASS',clock=clock,generated_files=len(files),generated_bytes=sum(x['bytes'] for x in files),runtime_pins=len(closure['files']))))
