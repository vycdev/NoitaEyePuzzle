"""Task-local serial runtime; synthetic and exact named inputs only."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name]='1'
import datetime as dt
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'
OLD=ROOT/'results/marathon22_s2_late_returns_20261030'
SAVED=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030/generated')
START=dt.datetime.fromisoformat('2026-10-30T00:01:05+00:00')
CAP=14400
ANCHOR=time.monotonic()
ANCHOR_UTC=dt.datetime.now(dt.timezone.utc)
FLOORS=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)

def save(name,x):
    (OUT/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')

def read(path):
    return json.loads(Path(path).read_text())

def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]

def stream(path,qs):
    Path(path).write_text(''.join(json.dumps(q,separators=(',',':'),allow_nan=False)+'\n' for q in qs))

def pin(path):
    p=Path(path).resolve()
    assert '/scratch/' not in str(p)
    b=p.read_bytes()
    return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def clock(stage):
    now=dt.datetime.now(dt.timezone.utc)
    used=max((now-START).total_seconds(),time.monotonic()-ANCHOR+(ANCHOR_UTC-START).total_seconds())
    q=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    assert used<CAP,'owner four-hour cap'
    return used

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def env():
    e=os.environ.copy()
    e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',EDIT_NAMESPACE='271000000',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'))
    return e

def run_node(script,args,log,timeout=2400):
    remain=CAP-clock('before '+script)-600
    assert remain>0
    with Path(log).open('w') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/script),*map(str,args)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=min(timeout,remain))

def priority():
    try:
        os.nice(10)
        status='own controller nice +10, inherited by serial children'
    except OSError as e:
        status='own nice denied: '+str(e)
    save('PRIORITY.json',dict(status=status,workers=1,numerical_threads=1,node_flags=['--single-threaded','--v8-pool-size=1']))
