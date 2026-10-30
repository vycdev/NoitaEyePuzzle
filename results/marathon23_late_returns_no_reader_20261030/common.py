"""Step386: single-worker, exact named-input, synthetic-only runtime."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
 os.environ[name]='1'
import datetime as dt
import hashlib, importlib.util, json, math, statistics, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent; ROOT=OUT.parents[1]; GEN=OUT/'generated'
OLD=ROOT/'results/marathon22_s2_late_returns_20261030'
START=dt.datetime.fromisoformat('2026-10-30T00:19:18+00:00'); CAP=14400
CANDIDATES=['AS8','LC8','EQ8','CW8']; BASELINES=['K0','LF4']
FLOORS=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)
OPEN=[24,24,24,5,9,5,20,20,20]
def clean(x):
 if isinstance(x,float) and not math.isfinite(x):return None
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [clean(v) for v in x]
 return x
def save(n,x):(OUT/n).write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def rows(p):return [json.loads(s) for s in Path(p).read_text().splitlines() if s]
def stream(p,qs):Path(p).write_text(''.join(json.dumps(clean(q),separators=(',',':'),allow_nan=False)+'\n' for q in qs))
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();z=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used,method='UTC elapsed conservatively charged as awake on the owner-described nonsleeping Mac')
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert used<CAP;return used
def load(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  j=0 if base%9<3 else 1
  if len(a[j])<n//2:a[j].append(base)
  base+=1
 return [t for pair in zip(*a) for t in pair]
def env():
 e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),EDIT_NAMESPACE='271000000');return e
def node(script,args,log,timeout=1800):
 remain=CAP-clock('before '+script)-600;assert remain>0
 with Path(log).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/script),*map(str,args)],cwd=ROOT,env=env(),stdout=f,stderr=f,timeout=min(timeout,remain),check=True)
def checkpins():
 for z in read('STUDY_SEAL.json')['pins']:assert pin(z['path'])==z,z['path']
def sign(xs):
 p=sum(x>0 for x in xs);m=sum(x!=0 for x in xs);return dict(positive=p,negative=m-p,ties=len(xs)-m,p=sum(math.comb(m,j) for j in range(p,m+1))/2**m)
