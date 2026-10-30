"""Serial, repository-local utilities for the step737 theory screen."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
import pathlib,json,hashlib,datetime as dt,time,subprocess,itertools,math,collections,sys
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-10-30T15:17:15+00:00')
CAP=14400
RESERVE=1500
def save(name,value,base=D):
    p=base/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(pathlib.Path(p).read_text())
def pin(p):
    p=pathlib.Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def committed(p):
    p=pathlib.Path(p)
    b=subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))],cwd=ROOT)
    assert b==p.read_bytes(),p
    return pin(p)
def clock(stage,delivery=False):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,remaining_seconds=CAP-elapsed)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert elapsed < CAP-(0 if delivery else RESERVE),stage
    return row
def seal(name,extra=()):
    files=[p for p in D.iterdir() if p.suffix=='.py' or p.name in ('THEORY.md','CATALOG.json','PROTOCOL.json','SIGNATURE_PROTOCOL.json')]
    save(name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(set(files)|set(extra))]))
def checkseal(name):
    for p in load(D/name)['files']:assert pin(ROOT/p['path'])==p,p
