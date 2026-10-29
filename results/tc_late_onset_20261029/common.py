"""Step121 task-local audit, clock and card adapter; synthetic inputs only."""
import os
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[v]='1'
import datetime as dt,hashlib,importlib.util,json,math,statistics,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated';L1=Path('/Users/vycdev/code/NoitaEyePuzzle')
ANCHOR=time.monotonic()
START=dt.datetime.fromisoformat('2026-10-29T14:02:42+00:00')
OPEN=[24,24,24,5,9,5,20,20,20];LENGTHS=[98,102,117,101,136,123,118,119,113]
def save(name,z): (OUT/name).write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def rows(p):return [json.loads(s) for s in Path(p).open() if s.strip()]
def pin(p):
 p=Path(p).resolve();assert not any(s in str(p) for s in ['/scratch/','return_anatomy_20261029','differential_rejoin_20261029','/data/derived/messages.json'])
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);charged=max((now-START).total_seconds(),time.monotonic()-ANCHOR);z=dict(stage=stage,utc=now.isoformat(),charged_seconds=charged,remaining_seconds=12600-charged,awake_basis='UTC elapsed; owner states this Mac never sleeps')
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert charged<12600,'3.5h cap';return charged
def card():
 sys.path.insert(0,str(ROOT/'scripts'));import marathon8b_card_20261029 as C
 C.OUT=OUT;C.GEN=GEN;return C
def env():
 e=os.environ.copy();e.update(NOITA_DATA_ROOT=str(L1),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONPYCACHEPREFIX=str(GEN/'pycache'));return e
def node(script,args,log,seconds):
 with (GEN/log).open('x') as f:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(OUT/script),*map(str,args)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=seconds)
def dist(xs,eye=None):
 a=sorted(x for x in xs if x is not None);n=len(a)
 if not n:return dict(n=0,missing=len(xs))
 lo,hi=math.ceil(.025*n),math.ceil(.975*n);z=dict(n=n,missing=len(xs)-n,median=statistics.median(a),central95=[a[lo-1],a[hi-1]],ranks=[lo,hi])
 if eye is not None:z.update(eye=eye,le=sum(x<=eye for x in a),ge=sum(x>=eye for x in a),rank_mid=sum(x<eye for x in a)/n+.5*sum(x==eye for x in a)/n,inside=a[lo-1]<=eye<=a[hi-1])
 return z
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
