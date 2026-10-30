"""Step 717: one worker, named inputs, UTC conservatively charged as awake."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import pathlib,json,hashlib,datetime as dt,subprocess,sys,time,math,collections,itertools,statistics
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
OLD=ROOT/'results/coded_input_deck_20261030'
START=dt.datetime.fromisoformat('2026-10-30T13:10:43+00:00'); CAP=10800; RESERVE=1200
PY='/Users/vycdev/eyeloop/venv/bin/python'
def save(name,x,base=D):
    p=base/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):
    with pathlib.Path(p).open() as f:
        for l in f:
            if l.strip():yield json.loads(l)
def pin(p):
    p=pathlib.Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,delivery=False):
    now=dt.datetime.now(dt.timezone.utc);e=(now-START).total_seconds();q=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=e,remaining_seconds=CAP-e)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    left=CAP-e-(0 if delivery else RESERVE)
    if left<=0:raise TimeoutError(stage)
    return left
def env(old=False):
    e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='705000000' if old else '717000000',NOITA_DATA_ROOT=str(OLD/'generated/public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e
def node(script,*args,old=False,timeout=600):
    return subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/script),*map(str,args)],env=env(old),cwd=ROOT,check=True,timeout=timeout)
def balanced(base,n):
    out=[[],[]]
    while min(map(len,out))<n//2:
        k=int(base%9>=3)
        if len(out[k])<n//2:out[k].append(base)
        base+=1
    return [x for pair in zip(*out) for x in pair]
def seal(name):
    ps=[p for p in D.rglob('*') if p.is_file() and 'generated' not in p.parts and p.name not in ('CLOCK.jsonl',name)]
    save(name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(ps)]))
if __name__=='__main__':
    save('START.json',dict(utc=START.isoformat(),cap_seconds=CAP,delivery_reserve_seconds=RESERVE,worker_limit=1,namespace=717000000,stage_limits_minutes=[30,50,30,30,40],scope='Synthetic only, except the frozen within-body gap table2..12; no Eye key fitting.'))
    clock('stage1_before')
