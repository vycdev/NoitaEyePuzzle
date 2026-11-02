import os,sys,json,time,datetime,hashlib,random,collections,itertools,types,subprocess,ctypes as C,math,copy
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
TASKSTART=datetime.datetime.fromisoformat('2026-11-02T07:14:48.441538+00:00');START=TASKSTART
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];CUT=[0,24,24,2,5,5,9,20,20]
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
for p in [G,G/'tmp',G/'cache']:p.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(Path(p).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def seed(*tags):return int(digest([886,*tags])[:16],16)
def elapsed():return(datetime.datetime.now(datetime.timezone.utc)-TASKSTART).total_seconds()
def checkpoint(stage,**kw):
 r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_s=elapsed(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(r)+'\n')
 write(D/(stage.upper()+'_CHECKPOINT.json'),r);print(canon(r),flush=True);assert r['awake_s']<12600;return r
def logread(path,phase='dependency'):
 with(D/'READS.jsonl').open('a')as f:f.write(canon(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),file=str(path),phase=phase))+'\n')
def relocated(name,path):
 path=Path(path);logread(path);m=types.ModuleType(name);m.__file__=str(D/path.name);sys.modules[name]=m;exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__);return m
def lines(p):
 with Path(p).open()as f:
  for l in f:yield json.loads(l)
class UF:
 def __init__(self,n=1027):self.p=list(range(n))
 def root(self,a):
  while a!=self.p[a]:self.p[a]=self.p[self.p[a]];a=self.p[a]
  return a
 def find(self,a):return self.root(a)
 def union(self,a,b):
  a,b=self.root(a),self.root(b)
  if a!=b:self.p[max(a,b)]=min(a,b)
 join=union
 def components(self):
  d=collections.defaultdict(list)
  for a in range(len(self.p)):d[self.root(a)].append(a)
  return list(d.values())
 groups=components
