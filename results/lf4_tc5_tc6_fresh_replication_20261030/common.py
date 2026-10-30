"""Step370 serial synthetic runtime; no historical writes."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import datetime as dt,hashlib,importlib.util,json,math,statistics,subprocess,sys,time
from pathlib import Path
from fractions import Fraction
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-30T00:52:42+00:00');CAP=10800
ARMS=['LF4','K0','TC4','TC5','TC6','TC7'];CANDIDATES=['TC5','TC6','TC7']
OPEN=[24,24,24,5,9,5,20,20,20]
FLOORS=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)
MARGINAL_NAMES=['F_early','F_late','log_rate_slope','R_early_over_R_flat']
def clean(x):
 if isinstance(x,float) and not math.isfinite(x):return None
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [clean(v) for v in x]
 return x
def save(n,x):(OUT/n).write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def rows(p):return [json.loads(s) for s in Path(p).open() if s.strip()]
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();z=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used,method='UTC elapsed conservatively charged as measured awake on owner-described nonsleeping Mac')
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert used<CAP;return used
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  j=0 if base%9<3 else 1
  if len(a[j])<n//2:a[j].append(base)
  base+=1
 return [t for pair in zip(*a) for t in pair]
def env():
 e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),EDIT_NAMESPACE='271000000');return e
def dist(xs,eye=None):
 a=sorted(x for x in xs if x is not None and math.isfinite(x));n=len(a)
 if not n:return dict(n=0,missing=len(xs),median=None,central95=[None,None],inside=False)
 lo=max(1,math.ceil(.025*n));hi=math.ceil(.975*n);z=dict(n=n,missing=len(xs)-n,median=statistics.median(a),central95=[a[lo-1],a[hi-1]],ranks=[lo,hi])
 if eye is not None:z.update(eye=eye,inside=a[lo-1]<=eye<=a[hi-1])
 return z
def sign(d):
 p=sum(x>0 for x in d);m=sum(x!=0 for x in d);num=sum(math.comb(m,j) for j in range(p,m+1));return dict(n=len(d),positive=p,negative=m-p,ties=len(d)-m,nonzero=m,numerator=num,denominator=2**m,p=num/2**m,raw_floor=2.**-m,median_difference=statistics.median(d))
def holm(ps):
 order=sorted(ps,key=ps.get);out={};last=0
 for i,k in enumerate(order):last=max(last,min(1,ps[k]*(len(order)-i)));out[k]=last
 return out
