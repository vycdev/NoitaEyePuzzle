"""Single numerical worker; conservative UTC charged as awake time."""
import os
for _n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_n]='1'
import datetime as dt,hashlib,json,pathlib,time,subprocess
D=pathlib.Path(__file__).resolve().parent.parent
ROOT=D.parents[1]; G=D/'generated'; OLD=D/'reused611/vendor/results/marathon31_delayed_commit_20261030'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-10-30T09:14:57+00:00')
CAP=10800; RESERVE=1500
def save(name,obj):
    p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=pathlib.Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,delivery=False):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
    q=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    left=(CAP if delivery else CAP-RESERVE)-used
    if left<=0:raise TimeoutError(stage)
    return left
def env():
    e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='621000000',NOITA_DATA_ROOT=str(G/'public'))
    return e
def seal(name):
    paths=[p for p in D.iterdir() if p.suffix in ('.py','.cjs') or p.name in ('THEORY.md','MENU.json','PROTOCOL.json','PREDICTIONS.json','INPUTS.json')]
    save(name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(paths)]))
def checkseal(name):
    for q in json.loads((D/name).read_text())['files']:assert pin(ROOT/q['path'])==q,q['path']
def balanced(base,n):
    out=[[],[]]
    while min(map(len,out))<n//2:
        k=int(base%9>=3)
        if len(out[k])<n//2:out[k].append(base)
        base+=1
    return [x for pair in zip(*out) for x in pair]
def node(script,*args,timeout=None):
    assert os.getpriority(os.PRIO_PROCESS,0)>=10,'require inherited below-normal priority'
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/script),*map(str,args)],check=True,cwd=ROOT,env=env(),timeout=timeout)
