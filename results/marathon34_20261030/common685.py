"""Step 685 owned utilities. One numerical worker; UTC charged as awake time."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import pathlib,json,hashlib,datetime as dt,subprocess,sys,time,math,collections,itertools,statistics
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
START=dt.datetime.fromisoformat('2026-10-30T11:30:47+00:00'); CAP=14400; RESERVE=1200
PY='/Users/vycdev/eyeloop/venv/bin/python'
ARMS=['PORTAL41','LATIN_SAFE','EDGE_SUM','EDGE_FOLD']
ORDER=['K0',*sum(([a,a+'_NULL'] for a in ARMS),[]),'K0_NULL','R_6_3','K0_INDEPENDENT']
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
def env():
    e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='685000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    return e
def node(script,*args,timeout=600):
    return subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/script),*map(str,args)],env=env(),cwd=ROOT,check=True,timeout=timeout)
def balanced(base,n):
    out=[[],[]]
    while min(map(len,out))<n//2:
        k=int(base%9>=3)
        if len(out[k])<n//2:out[k].append(base)
        base+=1
    return [x for pair in zip(*out) for x in pair]
def seal(name):
    ps=[p for p in D.iterdir() if p.suffix in ('.py','.cjs') or p.name in ('THEORY.md','MENU.json','PROTOCOL.json','INPUTS.json')]
    save(name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(ps)]))
def checkseal(name):
    for p in load(D/name)['files']:assert pin(ROOT/p['path'])==p,p
def cp(k,n,alpha=.05):
    from scipy.stats import beta
    if not n:return [0.,1.]
    return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]
def quant(xs,p):
    a=sorted(x for x in xs if x is not None);return a[max(0,min(len(a)-1,math.ceil(len(a)*p)-1))] if a else None
def qs(xs):return {k:quant(xs,p) for k,p in [('min',0),('q025',.025),('q25',.25),('median',.5),('q75',.75),('q975',.975),('max',1)]}
