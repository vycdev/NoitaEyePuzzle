"""Step124: serialized synthetic research, local writes and a conservative clock."""
import os,sys
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
import collections,datetime as dt,hashlib,importlib.util,json,math,statistics,subprocess,time
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated';L1=Path('/Users/vycdev/code/NoitaEyePuzzle')
START=dt.datetime.fromisoformat('2026-10-29T14:00:51+00:00');CAP=12600
OPEN=[24,24,24,5,9,5,20,20,20];LENGTHS=[98,102,117,101,136,123,118,119,113]
IDS=['W1','W3','B4','T1','O1','O3']
def save(name,x): (OUT/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def rows(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p) and not str(p).endswith('/data/derived/messages.json')
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);base=GEN/'clock_anchor.json'
 if not base.exists():base.write_text(json.dumps(dict(utc=now.isoformat(),monotonic=time.monotonic())))
 anchor=json.loads(base.read_text());charged=max((now-START).total_seconds(),time.monotonic()-anchor['monotonic']+(dt.datetime.fromisoformat(anchor['utc'])-START).total_seconds())
 z=dict(stage=stage,utc=now.isoformat(),charged_seconds=charged,remaining_seconds=CAP-charged,basis='max UTC and anchored monotonic; original start charged; never-sleep Mac')
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert charged<CAP,'3.5h measured cap';return charged
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def dist(xs,eye=None):
 a=sorted(x for x in xs if x is not None);n=len(a)
 if not n:return dict(n=0,missing=len(xs),median=None,central95=None)
 lo,hi=math.ceil(.025*n),math.ceil(.975*n);z=dict(n=n,missing=len(xs)-n,median=statistics.median(a),central95=[a[lo-1],a[hi-1]],ranks=[lo,hi])
 if eye is not None:z.update(eye=eye,inside=a[lo-1]<=eye<=a[hi-1],le=sum(x<=eye for x in a))
 return z
def card():
 sys.path.insert(0,str(ROOT/'scripts'));import marathon8b_card_20261029 as C
 C.OUT=OUT;C.GEN=GEN;return C
def verify():
 p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
 for z in p['pins']:assert pin(z['path'])==z,z['path']
 return p
def node(jobs,stage):
 elapsed=clock(stage+' before worker');remain=CAP-elapsed-600;assert remain>0
 src=GEN/(stage+'_jobs.json');dst=GEN/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
 e=dict(os.environ,NOITA_DATA_ROOT=str(L1),TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONPYCACHEPREFIX=str(GEN/'pycache'),PYTHONDONTWRITEBYTECODE='1')
 for x in ['tmp','cache','pycache']:(GEN/x).mkdir(exist_ok=True)
 with (GEN/(stage+'.log')).open('x') as f:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst),str(time.time()+remain)],cwd=ROOT,env=e,stdout=f,stderr=f,check=True,timeout=remain)
 clock(stage+' worker checkpoint');return rows(dst)
