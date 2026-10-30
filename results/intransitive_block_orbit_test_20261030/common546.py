"""Step 546: owned outputs, single-worker environment, persistent UTC budget."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
import datetime as dt, hashlib, json, pathlib, subprocess, sys
sys.dont_write_bytecode=True
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
OLD=ROOT/'results/marathon30_nondeck_machines_20261030'
START=dt.datetime.fromisoformat('2026-10-30T06:42:43+00:00')
CAP=10800
PY='/Users/vycdev/eyeloop/venv/bin/python'
ARMS=['DICE24','LOCK18','HARP83','DUET83']
BS=[41,55,66,72,76,79]
FAMILY=['BLOCK'+str(b) for b in BS]
def save(name,obj,base=D):
    p=base/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(pathlib.Path(p).read_text())
def pin(p):
    p=pathlib.Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,delivery=False):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
    z=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    if used>CAP-(60 if delivery else 1200):raise TimeoutError(stage)
    return CAP-used
def env():
    e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='523000000')
    return e
def node(script,*args,timeout=300):
    return subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/script),*map(str,args)],check=True,cwd=ROOT,env=env(),timeout=timeout)
def balanced(base,n):
    z=[[],[]]
    while min(map(len,z))<n//2:
        j=0 if base%9<3 else 1
        if len(z[j])<n//2:z[j].append(base)
        base+=1
    return [t for pair in zip(*z) for t in pair]
def checkfreeze():
    for x in read(D/'FREEZE.json')['files']:assert pin(ROOT/x['path'])==x,x['path']
