"""Step252: serial synthetic study; repository-local writes only."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import datetime as dt,hashlib,importlib.util,json,math,statistics,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T18:39:18+00:00');CAP=12600
OPEN=[24,24,24,5,9,5,20,20,20]
PACKETS=ROOT/'results/joint_corner_encoder_20261029/generated/pilot_packets.jsonl'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,z):(OUT/name).write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def rows(p):return [json.loads(l) for l in Path(p).open() if l.strip()]
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p)
 b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=sha(b))
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
 z=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=CAP-used)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert used<CAP,'3.5-hour cap';return z
def dist(xs):
 a=sorted(x for x in xs if x is not None);n=len(a)
 return dict(n=n,missing=len(xs)-n,median=statistics.median(a) if n else None,central95=[a[max(0,math.ceil(.025*n)-1)],a[math.ceil(.975*n)-1]] if n else None)
def inside(z,x):return z['central95'] is not None and z['central95'][0]<=x<=z['central95'][1]
def load(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def env():
 e=os.environ.copy();e.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(ROOT));return e
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
