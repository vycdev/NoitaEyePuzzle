"""Step224 task-local serial audit helpers. Never opens an Eye input."""
import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_v]='1'
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
import time
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'

def save(name,x):
    (OUT/name).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')

def read(name):return json.loads((OUT/name).read_text())

def pin(path):
    p=Path(path).resolve()
    a=read('ACCESS.json')
    allowed={str((ROOT/x).resolve()) for x in a['read_exact']}
    assert p.is_relative_to(OUT) or str(p) in allowed,('undeclared read',str(p))
    b=p.read_bytes()
    return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def clock(stage):
    s=read('START.json');now=dt.datetime.now(dt.timezone.utc)
    elapsed=max((now-dt.datetime.fromisoformat(s['utc'])).total_seconds(),time.monotonic()-s['monotonic_reference']+(dt.datetime.fromisoformat(s['monotonic_reference_utc'])-dt.datetime.fromisoformat(s['utc'])).total_seconds())
    q=dict(stage=stage,utc=now.isoformat(),charged_seconds=elapsed,remaining_seconds=12600-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    assert elapsed<12600,'3.5 hour hard cap'
    return q

def freeze(name,files,**extra):
    q=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(OUT/f) for f in files],**extra)
    save(name,q)
    (OUT/(name+'.sha256')).write_text(pin(OUT/name)['sha256']+'\n')
    return q

def verify(name):
    assert pin(OUT/name)['sha256']==(OUT/(name+'.sha256')).read_text().strip()
    q=read(name)
    for p in q['files']:assert pin(p['path'])==p,p['path']
    return q

if __name__=='__main__':clock(sys.argv[1])
