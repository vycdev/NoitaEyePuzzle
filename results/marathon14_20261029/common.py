"""Step171 single-worker runtime, exact-path synthetic-only inputs."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import datetime as dt,hashlib,importlib.util,json,math,statistics,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated';L1=Path('/Users/vycdev/code/NoitaEyePuzzle')
START=dt.datetime.fromisoformat('2026-10-29T15:26:51+00:00');CAP=12600
OPEN=[24,24,24,5,9,5,20,20,20];LENGTHS=[98,102,117,101,136,123,118,119,113]
ENCODERS=['ER3','VR','WH2','MIN8']
def save(n,z):(OUT/n).write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def rows(p):return [json.loads(s) for s in Path(p).open() if s.strip()]
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p) and '/data/derived/messages.json' not in str(p) and '/lag_shape_redteam_20261029/' not in str(p)
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);charged=(now-START).total_seconds();z=dict(stage=stage,utc=now.isoformat(),charged_seconds=charged,remaining_seconds=CAP-charged,basis='UTC elapsed charged conservatively on owner-described never-sleep Mac')
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert charged<CAP,'3.5 hour cap';return charged
def load(name,path):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def card():
 C=load('card171',ROOT/'scripts/marathon8b_card_20261029.py');C.OUT=OUT;C.GEN=GEN;return C
def env():
 e=os.environ.copy();e.update(NOITA_DATA_ROOT=str(L1),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'));return e
def node(args,log,seconds=1800):
 with (GEN/log).open('x') as f:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),*map(str,args)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=seconds)
def dist(xs,eye=None):
 a=sorted(x for x in xs if x is not None and math.isfinite(x));n=len(a)
 if not n:return dict(n=0,missing=len(xs),inside=False)
 lo,hi=math.ceil(.025*n),math.ceil(.975*n);z=dict(n=n,missing=len(xs)-n,median=statistics.median(a),central95=[a[lo-1],a[hi-1]],ranks=[lo,hi])
 if eye is not None:z.update(eye=eye,inside=a[lo-1]<=eye<=a[hi-1],le=sum(x<=eye for x in a),lower_add_one_rank=(1+sum(x<=eye for x in a))/(n+1))
 return z
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for p in zip(*a) for x in p]
