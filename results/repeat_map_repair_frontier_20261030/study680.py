"""Step 661: serial deterministic repeat-map census and frozen rare-event decision."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import sys,pathlib,json,math,datetime as dt,time,subprocess,hashlib,collections,itertools,random
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';S=ROOT/'results/repeat_map_delay_tension_20261030'
sys.path.insert(0,str(D/'reused611'))
import common599 as C0
import study599 as T
from second599 import verify
from reducers644 import primary,independent,compare
START=dt.datetime.fromisoformat('2026-10-30T11:26:26+00:00');CAP=10800;RESERVE=1500
L=(98,102,117,101,136,123,118,119,113);N=sum(L);OFF=[sum(L[:i]) for i in range(9)]
ORDER=['S0_K0','S0_R_8_1','S0_R_6_1','S0_R_8_0','S0_R_6_3','S3_K0','S3_R_6_3','S3x_K0','S3x_R_6_3']
def save(name,x,d=D):
 p=d/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):
 with pathlib.Path(p).open() as f:
  for l in f:
   if l.strip():yield json.loads(l)
def pin(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return dict(path=str(pathlib.Path(p).relative_to(ROOT)),bytes=pathlib.Path(p).stat().st_size,sha256=h.hexdigest())
def clock(stage,delivery=False):
 now=dt.datetime.now(dt.timezone.utc);e=(now-START).total_seconds();v=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=e,remaining_seconds=CAP-e)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
 print(json.dumps(v),flush=True)
 left=CAP-e-(0 if delivery else RESERVE)
 if left<=0:raise TimeoutError(stage)
 return left

def edges(H):
 E=set()
 for h in H:
  assert 0<=h['i']<h['j']<9
  assert h['end']-h['start']==h['other_end']-h['other_start']==h['length']
  assert 0<=h['start']<h['end']<=L[h['i']] and 0<=h['other_start']<h['other_end']<=L[h['j']]
  for t in range(h['length']):E.add((OFF[h['i']]+h['start']+t,OFF[h['j']]+h['other_start']+t))
 return E

def uf(E,n=N,parts=False):
 p=list(range(n));size=[1]*n
 def root(x):
  while x!=p[x]:p[x]=p[p[x]];x=p[x]
  return x
 for x,y in E:
  a,b=root(x),root(y)
  if a==b:continue
  if size[a]<size[b]:a,b=b,a
  p[b]=a;size[a]+=size[b]
 if parts:
  g=collections.defaultdict(list)
  for i in range(n):g[root(i)].append(i)
  return sorted(map(sorted,g.values()))
 hist=collections.Counter(size[i] for i in range(n) if p[i]==i);R=sum(s*c for s,c in hist.items() if s>1);J=sum(c for s,c in hist.items() if s>1)
 return dict(R=R,J=J,M=R-J,histogram={str(s):c for s,c in sorted(hist.items())})

def bfs(E,n=N,parts=False):
 a=[[] for _ in range(n)]
 for x,y in E:a[x].append(y);a[y].append(x)
 seen=set();groups=[]
 for x in range(n):
  if x in seen:continue
  seen.add(x);todo=collections.deque([x]);group=[]
  while todo:
   y=todo.popleft();group.append(y)
   for z in a[y]:
    if z not in seen:seen.add(z);todo.append(z)
  groups.append(sorted(group))
 if parts:return sorted(groups)
 hist=collections.Counter(map(len,groups));v=[s for s in map(len,groups) if s>1]
 return dict(R=sum(v),J=len(v),M=sum(s-1 for s in v),histogram={str(s):c for s,c in sorted(hist.items())})
def recount(H):
 E=edges(H);a=uf(E);assert a==bfs(E);return a

def env(namespace=680000000):
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE=str(namespace),NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e

def detect(packets):
 q=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'detector680.cjs')],input=json.dumps(packets),capture_output=True,text=True,check=True,env=env(),timeout=300)
 return json.loads(q.stdout)
def quant(xs,p):
 xs=sorted(x for x in xs if x is not None)
 return xs[max(0,min(len(xs)-1,math.ceil(p*len(xs))-1))] if xs else None
def qs(v):return {k:quant(v,p) for k,p in [('min',0),('q025',.025),('q25',.25),('median',.5),('q75',.75),('q975',.975),('max',1)]}
def cp(k,n,alpha=.05):
 from scipy.stats import beta
 return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]

