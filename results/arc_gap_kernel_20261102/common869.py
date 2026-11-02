"""Task-local runtime. All scientific inputs are named; no raw Eye loader."""
import os,sys,json,time,datetime,hashlib,math,random,collections,itertools,ctypes as C
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
START=datetime.datetime.fromisoformat('2026-11-02T00:31:08+00:00')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];OPP=[sum(n-g for n in L)for g in range(2,13)]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(*tags):return int.from_bytes(hashlib.sha256(canon([869,*tags]).encode()).digest()[:8],'little')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_s=(now-START).total_seconds(),**kw)
 assert r['awake_s']<10800,'three-hour total cap'
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(r)+'\n')
 print(canon(r),flush=True);return r
def checkpoint(stage,**kw):write(D/(stage.upper()+'_CHECKPOINT.json'),clock(stage,**kw))
class UF:
 def __init__(self,n=1027):self.p=list(range(n))
 def root(self,a):
  while self.p[a]!=a:self.p[a]=self.p[self.p[a]];a=self.p[a]
  return a
 def union(self,a,b):
  a,b=self.root(a),self.root(b)
  if a!=b:self.p[max(a,b)]=min(a,b)
 def components(self):
  d=collections.defaultdict(list)
  for a in range(len(self.p)):d[self.root(a)].append(a)
  return list(d.values())
TREE=[tuple(x)for x in read(ROOT/'results/marathon50_20261102/INPUTS.json')['prefix_tree']];FORK={(i,j):f for i,j,f in TREE}
