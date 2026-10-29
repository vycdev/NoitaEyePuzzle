"""Step295: serial synthetic runtime; historical producers are read-only."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import datetime as dt,hashlib,importlib.util,json,math,statistics,subprocess,sys,time
from pathlib import Path
from fractions import Fraction
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated';PRIOR=ROOT/'results/marathon18_late_resync_20261029';SP=ROOT/'results/sparse_delay_chart_20261029'
START=dt.datetime.fromisoformat('2026-10-29T20:14:23+00:00');CAP=14400
ARMS=[]
OPEN=[24,24,24,5,9,5,20,20,20]
MARGINAL_NAMES=['F_early','F_late','log_rate_slope','R_early_over_R_flat']
MARGINAL_EYE=[4/66,34/66,.010473108393564188,.4958886780518659]
THRESHOLDS=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)
def clean(x):
 if isinstance(x,float) and not math.isfinite(x):return '+inf' if x>0 else '-inf'
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [clean(v) for v in x]
 return x
def save(n,x):(OUT/n).write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def rows(p):return [json.loads(s) for s in Path(p).open() if s.strip()]
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();z=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert used<CAP;return used
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def card():
 c=load('card295',ROOT/'scripts/marathon8b_card_20261029.py');c.OUT=OUT;c.GEN=GEN;return c
def dist(xs,eye=None):
 a=sorted(x for x in xs if x is not None and not math.isnan(x));n=len(a)
 if not n:return dict(n=0,missing=len(xs),inside=False)
 lo=max(1,math.ceil(.025*n));hi=math.ceil(.975*n);z=dict(n=n,missing=len(xs)-n,infinite=sum(math.isinf(x) for x in a),median=statistics.median(a),central95=[a[lo-1],a[hi-1]],ranks=[lo,hi])
 if eye is not None:z.update(eye=eye,inside=a[lo-1]<=eye<=a[hi-1])
 return z
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  j=0 if base%9<3 else 1
  if len(a[j])<n//2:a[j].append(base)
  base+=1
 return [t for pair in zip(*a) for t in pair]
def env():
 e=os.environ.copy();e.update(NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),EDIT_NAMESPACE='271000000');return e
def node(jobs,name,seconds=1800):
 src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');assert not dst.exists()
 with (GEN/(name+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst),str(time.time()+seconds)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=seconds)
 return rows(dst)
def exact_interval(d):
 a=sorted(d);n=len(a);r=0
 for k in range(1,n//2+1):
  if 2*sum(math.comb(n,j) for j in range(k))/2**n<=.05:r=k
 assert r
 return dict(n=n,median=float(statistics.median(a)),median_fraction=str(statistics.median(a)),interval=[float(a[r-1]),float(a[n-r])],interval_fractions=[str(a[r-1]),str(a[n-r])],order_ranks=[r,n-r+1],coverage_at_least=1-2*sum(math.comb(n,j) for j in range(r))/2**n,method='distribution-free exact sign/order-statistic median interval, no significance test; conservative with ties')
def sign(d):
 p=sum(x>0 for x in d);m=sum(x!=0 for x in d);num=sum(math.comb(m,j) for j in range(p,m+1));return dict(n=len(d),positive=p,negative=m-p,ties=len(d)-m,nonzero=m,numerator=num,denominator=2**m,p=num/2**m,raw_floor=2.**-m,median_decrease=float(statistics.median(d)))
def diffs(ss,a,b='K0'):
 q={(s['id'],s['trial']):s for s in ss};return [Fraction(sum(q[b,s['trial']]['lag_counts'][:8]),q[b,s['trial']]['S2'])-Fraction(sum(s['lag_counts'][:8]),s['S2']) for s in ss if s['id']==a]
def floorhits(c):return [c['card']['structure'][k]['hits'][0] for k in THRESHOLDS]
