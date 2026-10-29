import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import datetime as dt,hashlib,json,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;ROOT=O.parents[1];G=O/'generated'
ARMS=['K0','LF4','LF3','TB3','FA16','SR12','TB3-S90'];PERSISTENT=ARMS[:4]
def save(name,obj):
 def default(v):
  if hasattr(v,'tolist'):return v.tolist()
  raise TypeError(type(v).__name__)
 with (O/name).open('x') as f:json.dump(obj,f,indent=2,allow_nan=False,default=default);f.write('\n')
def load(name):return json.loads((O/name).read_text())
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 start=load('START.json');now=dt.datetime.now(dt.timezone.utc);used=max((now-dt.datetime.fromisoformat(start['start_utc'])).total_seconds(),time.monotonic()-start['start_monotonic_estimate'])
 z=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=12600-used)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert used<12600;return z
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=int(base%9>=3)
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def rows(p):
 with Path(p).open() as f:
  for line in f:
   if line.strip():yield json.loads(line)
def env():
 e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='271000000');return e
def draw(name,base,n,negative=False,seconds=3600):
 clock(name+' before draw')
 for q in load('FEATURE_SEAL.json')['files']:assert pin(q['path'])==q
 for q in load('INPUTS.json')['files']:assert pin(q['path'])==q
 ids=ARMS+(['K0-independent'] if negative else []);jobs=[dict(id=a,trial=t) for t in balanced(base,n) for a in ids]
 src=G/(name+'_jobs.json');dst=G/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
 seconds=min(seconds,clock(name+' worker start')['remaining_seconds']-600)
 with (G/(name+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),str(src),str(dst),str(time.time()+seconds)],env=env(),cwd=ROOT,stdout=f,stderr=f,check=True,timeout=seconds)
 save(name.upper()+'_CLOSED.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),packets=pin(dst),jobs=pin(src),runtime_inputs=pin(str(dst)+'.IO.json')))
 clock(name+' closed checkpoint');return dst
