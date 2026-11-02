"""Step868 task-local clocks, I/O, and limits. No other clone is writable."""
import os,sys,json,time,datetime,hashlib,math,random,collections,itertools,ctypes as C
from pathlib import Path
D=Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
START=datetime.datetime.fromisoformat('2026-11-02T01:21:13+00:00')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113]; OFF=[sum(L[:i]) for i in range(9)]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(*tags):return int.from_bytes(hashlib.sha256(canon([872,*tags]).encode()).digest()[:8],'little')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_s=(now-START).total_seconds(),**kw)
 assert r['awake_s']<10800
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
def tree():
 v=read(ROOT/'results/eye_return_ties_20261030/SITES.json');forks={}
 for x in v['per_site']:
  i,j,t=x['site'];f=t-x['lag'];assert (i,j) not in forks or forks[i,j]==f;forks[i,j]=f
 # Exact prefix equivalence is ultrametric. Complete missing pairs by transitivity.
 m=[[1000 if i==j else forks.get(tuple(sorted((i,j))),0)for j in range(9)]for i in range(9)]
 for k in range(9):
  for i in range(9):
   for j in range(9):m[i][j]=max(m[i][j],min(m[i][k],m[k][j]))
 assert all(m[i][j]==f for (i,j),f in forks.items())
 assert [0]+[max(m[i][j]for i in range(j))for j in range(1,9)]==read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['cuts']
 return [(i,j,m[i][j])for i,j in itertools.combinations(range(9),2)]
TREE=tree();FORK={(i,j):f for i,j,f in TREE}
