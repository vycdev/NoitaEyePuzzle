"""Step 338: serial synthetic-only calibration support."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[v]='1'
import datetime as dt, hashlib, json, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'
PYTHON='/Users/vycdev/eyeloop/venv/bin/python'
READERS=['LF4','LF3','K0','TB3']
CANDIDATES=READERS[:3]
RATIOS=[('LF4','LF3'),('LF4','K0'),('LF3','K0')]
def save(n,x):
    (OUT/n).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(n): return json.loads((OUT/n).read_text())
def pin(p):
    p=Path(p); b=p.read_bytes()
    return {'path':str(p.relative_to(ROOT)), 'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc); anchor=read('START.json')
    elapsed=max((now-dt.datetime.fromisoformat(anchor['utc'])).total_seconds(),time.monotonic()-anchor['monotonic']+anchor['elapsed_at_anchor'])
    z={'stage':stage,'utc':now.isoformat(),'charged_seconds':elapsed,'remaining_seconds':12600-elapsed}
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    if elapsed>=12600:raise RuntimeError('3.5-hour hard limit')
    return z
