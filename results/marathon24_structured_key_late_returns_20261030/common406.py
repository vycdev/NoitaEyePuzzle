"""One serial computational worker, synthetic input closure, conservative awake clock."""
import os
for _name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_name]='1'
import sys
sys.dont_write_bytecode=True
import collections, copy, datetime as dt, hashlib, importlib.util, itertools, json, math, statistics, subprocess, time
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated'
START=dt.datetime.fromisoformat(json.loads((OUT/'START.json').read_text())['utc']);CAP=14400
ARMS=['AP10','SA10','PC9','IR9','OR10','ER82'];BASE=['K0']
FLOORS=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)
OPEN=[24,24,24,5,9,5,20,20,20];LENGTHS=[98,102,117,101,136,123,118,119,113]
TARGETS=dict(E8=.227,S2=66,b=110.9041095890411,F_early=4/66,F_late=34/66,log_rate_slope=.010473108393564188,R_early_over_R_flat=.4958886780518659)
def clean(x):
    if isinstance(x,float) and not math.isfinite(x):return None
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    return x
def save(n,x):(OUT/n).write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def rows(p):return [json.loads(s) for s in Path(p).read_text().splitlines() if s]
def stream(p,x):Path(p).write_text(''.join(json.dumps(clean(q),separators=(',',':'),allow_nan=False)+'\n' for q in x))
def pin(p):
    p=Path(p).resolve();assert '/scratch/' not in str(p);b=p.read_bytes()
    return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
    q=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True);assert used<CAP,'four-hour time cap';return used
def load(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def balanced(base,n):
    bins=[[],[]]
    while min(map(len,bins))<n//2:
        j=int(base%9>=3)
        if len(bins[j])<n//2:bins[j].append(base)
        base+=1
    return [t for pair in zip(*bins) for t in pair]
def env():
    e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',EDIT_NAMESPACE='271000000',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'));return e
def node(script,args,log,timeout=1800):
    remaining=CAP-clock('before '+script)-180;assert remaining>0
    with Path(log).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/script),*map(str,args)],cwd=ROOT,env=env(),stdout=f,stderr=f,timeout=min(timeout,remaining),check=True)
def checkpins(name='CORE_SEAL.json'):
    for x in read(name)['pins']:assert pin(x['path'])==x,x['path']
def nearest95(xs):
    xs=sorted(x for x in xs if x is not None);n=len(xs)
    return [xs[max(1,math.ceil(.025*n))-1],xs[max(1,math.ceil(.975*n))-1]] if n else [None,None]
def contains(interval,x):return interval[0] is not None and interval[0]<=x<=interval[1]
