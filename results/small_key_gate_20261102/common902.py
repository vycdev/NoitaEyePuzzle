"""Step902 owned paths and conservative single-worker time accounting."""
import os,sys,time,json,hashlib,datetime,random,math,collections,re,ctypes as C,types
from pathlib import Path
R=Path(__file__).resolve().parent; ROOT=R.parents[1]; G=R/'generated'
START=datetime.datetime.fromisoformat('2026-11-02T12:39:24+00:00')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
import numpy as np
L=[98,102,117,101,136,123,118,119,113]; OFF=[sum(L[:i]) for i in range(9)]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
FORK={(i,j):f for i,j,f in TREE}
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();assert s<14400,'4h awake cap'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,monotonic=time.monotonic(),**kw)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True);return row

def charge(stage,seconds,**kw):
 p=R/'MACHINE.jsonl';used=sum(readrow['seconds'] for readrow in map(json.loads,p.read_text().splitlines())) if p.exists() else 0
 assert used+seconds<=3600,'60min aggregate machine cap'
 with p.open('a') as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=used+seconds,**kw))+'\n')
 return used+seconds

def load(name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(Path(path).read_bytes(),str(path),'exec'),m.__dict__);return m

def alphabet(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' '
def normalize(text,A):return ' '.join(re.sub('[^'+alphabet(A)[:-1]+']+',' ',text.lower()).split())
def sequence(text,A):return np.fromiter(map({c:i for i,c in enumerate(alphabet(A))}.get,text),np.int32)
def lm(seq_list,A):
 counts=[]
 for n in range(1,5):
  total=np.zeros(A**n,np.int64)
  for s in seq_list:
   ix=np.zeros(len(s)-n+1,np.int64)
   for j in range(n):ix=ix*A+s[j:j+len(ix)]
   total+=np.bincount(ix,minlength=A**n)
  counts.append(total.reshape((A,)*n))
 p=(counts[0]+.1)/(counts[0].sum()+.1*A)
 for n in range(2,5):p=(counts[n-1]+10*np.expand_dims(p,0))/(counts[n-1].sum(axis=-1,keepdims=True)+10)
 return np.ascontiguousarray(np.log(p).ravel())
def split(xs):return [list(xs[o:o+n]) for o,n in zip(OFF,L)]
class UF:
 def __init__(self,n=1027):self.p=list(range(n))
 def root(self,a):
  while a!=self.p[a]:self.p[a]=self.p[self.p[a]];a=self.p[a]
  return a
 def union(self,a,b):
  a,b=self.root(a),self.root(b)
  if a!=b:self.p[max(a,b)]=min(a,b)
 def components(self):
  d=collections.defaultdict(list)
  for a in range(len(self.p)):d[self.root(a)].append(a)
  return list(d.values())
