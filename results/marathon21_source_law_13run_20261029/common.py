import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[v]='1'
import datetime as dt, hashlib, importlib.util, json, math, statistics, subprocess, sys, time
from pathlib import Path
from fractions import Fraction
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
LAWS=['AS2', 'ROT4', 'WORD', 'MOVE8', 'DIST12', 'BLOCK8']
ARMS=[a+'_'+r for a in LAWS for r in ['LF4','K0']]
def clean(x):
    if isinstance(x,float) and not math.isfinite(x):return None if math.isnan(x) else ('inf' if x>0 else '-inf')
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [clean(v) for v in x]
    return x
def save(n,x):(OUT/n).write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def pin(p):
    p=Path(p).resolve();assert '/scratch/' not in str(p)
    b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    b=read('START.json');now=dt.datetime.now(dt.timezone.utc)
    start=dt.datetime.fromisoformat(b['start_utc']);anchor=dt.datetime.fromisoformat(b['anchor_utc'])
    used=max((now-start).total_seconds(),time.monotonic()-b['monotonic']+(anchor-start).total_seconds())
    z=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=12600-used)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True);assert used<12600
    return used
def load(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def env():
    e=os.environ.copy();e.update(NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),EDIT_NAMESPACE='271000000')
    return e
def balanced(base,n):
    a=[[],[]]
    while min(map(len,a))<n//2:
        j=0 if base%9<3 else 1
        if len(a[j])<n//2:a[j].append(base)
        base+=1
    return [t for pair in zip(*a) for t in pair]
def rows(p):return [json.loads(s) for s in Path(p).open() if s.strip()]
def dist(xs,eye=None):
    a=sorted(x for x in xs if x is not None and not math.isnan(x));n=len(a)
    if not n:return dict(n=0,missing=len(xs),inside=False)
    lo=max(1,math.ceil(.025*n));hi=math.ceil(.975*n)
    z=dict(n=n,missing=len(xs)-n,median=statistics.median(a),central95=[a[lo-1],a[hi-1]])
    if eye is not None:z.update(eye=eye,inside=a[lo-1]<=eye<=a[hi-1])
    return z
def sign(ds):
    p=sum(d>0 for d in ds);m=sum(d!=0 for d in ds)
    return dict(positive=p,negative=m-p,ties=len(ds)-m,p=sum(math.comb(m,j) for j in range(p,m+1))/2**m)
def holm(ps):
    order=sorted(range(len(ps)),key=lambda i:(ps[i],i));out=[0.]*len(ps);v=0
    for j,i in enumerate(order):v=max(v,min(1,(len(ps)-j)*ps[i]));out[i]=v
    return out
