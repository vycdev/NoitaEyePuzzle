import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[_v]='1'
import datetime as dt,hashlib,importlib.util,json,math,statistics,subprocess,sys,time
from pathlib import Path
from fractions import Fraction
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated'
ARMS=['LF2','LF3','LF4','LF5','LF6','LF4A','LF4B','LF4TC16','LF4TC1']
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
C=load('canonical304',ROOT/'results/canonical_saved_card_census_20261029/counters.py')
def clean(x):
 if isinstance(x,float) and not math.isfinite(x):return 'inf' if x>0 else '-inf'
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [clean(v) for v in x]
 return x
def save(n,x):(OUT/n).write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 b=read('START.json');now=dt.datetime.now(dt.timezone.utc);start=dt.datetime.fromisoformat(b['start_utc']);anchor=dt.datetime.fromisoformat(b['anchor_utc'])
 used=max((now-start).total_seconds(),time.monotonic()-b['monotonic']+(anchor-start).total_seconds());q=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=14400-used)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(json.dumps(q),flush=True);assert used<14400;return used
def rows(p):return [json.loads(s) for s in Path(p).open() if s.strip()]
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  j=0 if base%9<3 else 1
  if len(a[j])<n//2:a[j].append(base)
  base+=1
 return [t for pair in zip(*a) for t in pair]
def env():
 e=os.environ.copy();e.update(NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),EDIT_NAMESPACE='271000000');return e
def node(jobs,name,seconds=3600):
 src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');assert not dst.exists()
 with (GEN/(name+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst),str(time.time()+seconds)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=seconds)
 return rows(dst)
def dist(xs,eye=None):
 a=sorted(x for x in xs if x is not None and not math.isnan(x));n=len(a)
 if not n:return dict(n=0,missing=len(xs),inside=False)
 lo=max(1,math.ceil(.025*n));hi=math.ceil(.975*n);z=dict(n=n,missing=len(xs)-n,median=statistics.median(a),central95=[a[lo-1],a[hi-1]],ranks=[lo,hi])
 if eye is not None:z.update(eye=eye,inside=a[lo-1]<=eye<=a[hi-1])
 return z
def ci(k,n):
 from scipy.stats import beta
 return dict(hits=k,n=n,rate=k/n,exact95=[0 if not k else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))],upper_one_sided95=1 if k==n else float(beta.ppf(.95,k+1,n-k)))
def sign(ds):
 p=sum(d>0 for d in ds);m=sum(d!=0 for d in ds);num=sum(math.comb(m,j) for j in range(p,m+1));return dict(n=len(ds),positive=p,negative=m-p,ties=len(ds)-m,nonzero=m,numerator=num,denominator=2**m,p=num/2**m,raw_floor=2.**-m)
def holm(ps):
 order=sorted(range(len(ps)),key=lambda i:(ps[i],i));out=[0.]*len(ps);v=0
 for j,i in enumerate(order):v=max(v,min(1,(len(ps)-j)*ps[i]));out[i]=v
 return out
def diffs(ss,a):
 by={(s['id'],s['trial']):s for s in ss};return [Fraction(sum(by['K0',s['trial']]['lag_counts'][:8]),by['K0',s['trial']]['S2'])-Fraction(sum(s['lag_counts'][:8]),s['S2']) for s in ss if s['id']==a]
