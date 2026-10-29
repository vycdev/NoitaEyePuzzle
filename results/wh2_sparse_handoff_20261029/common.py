"""Step180 local-only, serial runtime. No target input reads."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import datetime as dt,hashlib,importlib.util,json,math,statistics,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated';L1=Path('/Users/vycdev/code/NoitaEyePuzzle');OLD=ROOT/'results/marathon14_20261029'
START=dt.datetime.fromisoformat('2026-10-29T16:02:02+00:00');MONO=time.monotonic();ANCHOR=dt.datetime.now(dt.timezone.utc);CAP=12600;RESERVE=1200
OPEN=[24,24,24,5,9,5,20,20,20];LENGTHS=[98,102,117,101,136,123,118,119,113];ARMS=['WH8','WH2','TB3'];EDGES=[(0,4),(4,8),(8,16),(16,32),(32,64)]
def save(n,z):(OUT/n).write_text(json.dumps(clean(z),indent=2,allow_nan=False)+'\n')
def read(n):return unclean(json.loads((OUT/n).read_text()))
def rows(p):return [unclean(json.loads(s)) for s in Path(p).open() if s.strip()]
def pin(p):
 p=Path(p).resolve();assert not any(x in str(p) for x in ['/scratch/','EYE_PAIR_TABLE','EYE_INPUT','/data/derived/messages.json'])
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,research=False):
 now=dt.datetime.now(dt.timezone.utc);charged=max((now-START).total_seconds(),time.monotonic()-MONO+(ANCHOR-START).total_seconds());z=dict(stage=stage,utc=now.isoformat(),charged_seconds=charged,remaining_seconds=CAP-charged,basis='UTC elapsed, cross-checked by anchored monotonic; owner-described never-sleeping Mac')
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert charged<CAP-(RESERVE if research else 0),'delivery reserve/time cap';return charged
def load(name,path):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def card():
 C=load('card180',ROOT/'scripts/marathon8b_card_20261029.py');C.OUT=OUT;C.GEN=GEN;return C
def env():
 e=os.environ.copy();e.update(NOITA_DATA_ROOT=str(L1),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'));return e
def node(mode,jobs,tag,seconds=600):
 clock('before worker '+tag,research=True);src=GEN/(tag+'_jobs.json');dst=GEN/(tag+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
 seconds=min(seconds,CAP-RESERVE-clock('worker budget '+tag));assert seconds>0
 with (GEN/(tag+'.log')).open('x') as f:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),mode,str(src),str(dst),str(time.time()+seconds)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=seconds)
 clock('worker checkpoint '+tag);return rows(dst)
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for p in zip(*a) for x in p]
def finite(v):return isinstance(v,(int,float)) and math.isfinite(v)
def clean(v):
 if isinstance(v,float) and not math.isfinite(v):return 'Infinity' if v>0 else '-Infinity' if v<0 else 'NaN'
 if isinstance(v,dict):return {k:clean(x) for k,x in v.items()}
 if isinstance(v,(list,tuple)):return [clean(x) for x in v]
 return v
def dist(xs,target=None):
 # Missing and infinities are reported, never replaced by zero. Binding containment
 # requires every packet finite, retaining fixed cohort ranks4/125 or7/250.
 a=sorted(x for x in xs if finite(x));n=len(a);z=dict(n=n,total=len(xs),missing=sum(x is None for x in xs),positive_infinity=sum(x==math.inf for x in xs),negative_infinity=sum(x==-math.inf for x in xs),inside=False)
 if not n:return z
 lo,hi=math.ceil(.025*n),math.ceil(.975*n);z.update(median=statistics.median(a),central95=[a[lo-1],a[hi-1]],ranks=[lo,hi])
 if target is not None:z.update(target=target,inside=n==len(xs) and a[lo-1]<=target<=a[hi-1],finite_inside=a[lo-1]<=target<=a[hi-1],le=sum(x<=target for x in a),lower_add_one_rank=(1+sum(x<=target for x in a))/(n+1))
 return z

def unclean(v):
 if v=='Infinity':return math.inf
 if v=='-Infinity':return -math.inf
 if isinstance(v,dict):return {k:unclean(x) for k,x in v.items()}
 if isinstance(v,list):return [unclean(x) for x in v]
 return v
