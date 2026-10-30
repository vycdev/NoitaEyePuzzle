import datetime as dt
import hashlib
import json
import os
import time
from pathlib import Path

for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
O=Path(__file__).resolve().parent
ROOT=O.parents[1]
G=O/'generated'

def save(name,obj):
    with (O/name).open('x') as f:
        json.dump(obj,f,indent=2,allow_nan=False)
        f.write('\n')

def clock(stage):
    s=json.loads((O/'START.json').read_text())
    now=dt.datetime.now(dt.timezone.utc)
    used=max((now-dt.datetime.fromisoformat(s['start_utc'])).total_seconds(),time.monotonic()-s['monotonic_anchor'])
    z=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=s['cap_seconds']-used)
    with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    assert z['remaining_seconds']>0
    return z

def pin(path):
    p=Path(path).resolve()
    assert '/scratch/' not in str(p)
    b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
