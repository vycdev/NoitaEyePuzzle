import os,sys,json,time,datetime,hashlib,random,collections,itertools,types,subprocess,ctypes as C,math,copy
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
START=datetime.datetime.fromisoformat('2026-11-02T04:31:59+00:00')
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];CUT=[0,24,24,2,5,5,9,20,20]
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def read(p):return json.loads(Path(p).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def elapsed():return(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def checkpoint(stage,**kw):
 r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_s=elapsed(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(r)+'\n')
 write(D/(stage.upper()+'_CHECKPOINT.json'),r);print(canon(r),flush=True);assert r['awake_s']<12600;return r

def relocated(name,path):
 m=types.ModuleType(name);m.__file__=str(D/Path(path).name);sys.modules[name]=m;exec(compile(Path(path).read_bytes(),str(path),'exec'),m.__dict__);return m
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
def lines(p):
 with Path(p).open()as f:
  for l in f:yield json.loads(l)
