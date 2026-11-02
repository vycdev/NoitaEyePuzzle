"""Step884: local storage, two-worker environment and conservative awake clock."""
import os,sys,json,time,datetime,hashlib,random,collections,itertools,types,subprocess,ctypes as C,math,copy,pathlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=datetime.datetime.fromisoformat('2026-11-02T06:26:06+00:00')
_TASK_START=START
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];CUT=[0,24,24,2,5,5,9,20,20]
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
def localenv():os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
localenv()
def read(p):return json.loads(Path(p).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
canonical=canon
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def elapsed(start=_TASK_START):return(datetime.datetime.now(datetime.timezone.utc)-start).total_seconds()
def clock(stage,**kw):
 r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_s=elapsed(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(r)+'\n')
 print(canon(r),flush=True);assert r['awake_s']<14400;return r
def checkpoint(stage,**kw):write(D/(stage.upper()+'_CHECKPOINT.json'),clock(stage,**kw))
def relocated(name,path):
 m=types.ModuleType(name);m.__file__=str(D/Path(path).name);sys.modules[name]=m;exec(compile(Path(path).read_bytes(),str(path),'exec'),m.__dict__);return m
def lines(p):
 with Path(p).open()as f:
  for l in f:yield json.loads(l)
class UF:
 def __init__(self,n):self.p=list(range(n))
 def find(self,x):
  while self.p[x]!=x:self.p[x]=self.p[self.p[x]];x=self.p[x]
  return x
 def join(self,a,b):
  a,b=self.find(a),self.find(b)
  if a!=b:self.p[b]=a
 def groups(self):
  d=collections.defaultdict(list)
  for a in range(len(self.p)):d[self.find(a)].append(a)
  return list(d.values())
