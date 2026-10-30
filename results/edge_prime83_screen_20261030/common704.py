"""Step704 one-thread utilities; UTC charged as awake on owner's nonsleeping Mac."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib,json,hashlib,datetime as dt,time,sys,subprocess,math,collections,itertools,statistics
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';M=G/'mirror'
PY='/Users/vycdev/eyeloop/venv/bin/python';FROZEN_START='2026-10-30T12:36:05+00:00';START=dt.datetime.fromisoformat(os.environ.get('REGEN704_START',FROZEN_START));CAP=10800;RESERVE=1200
ARMS=('EDGE_SUM','EDGE_FOLD','K0');ORDER=tuple(z for a in ARMS for z in (a,a+'_NULL'))
LENGTHS=(98,102,117,101,136,123,118,119,113);OPEN=(24,24,24,5,9,5,20,20,20)
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
FLOORS=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25)
BINS=((0,4),(4,8),(8,16),(16,32),(32,64));TARGET=dict(R=363,J=111,M=252)
def save(name,x,base=D):
 p=base/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):return [json.loads(s) for s in pathlib.Path(p).read_text().splitlines() if s.strip()]
def jsonlines(p,xs):
 with pathlib.Path(p).open('w') as f:
  for x in xs:f.write(json.dumps(x,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=pathlib.Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,delivery=False):
 now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();q=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=CAP-used)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(json.dumps(q),flush=True)
 left=CAP-used-(0 if delivery else RESERVE)
 if left<=0:raise TimeoutError(stage)
 return left

def balanced(base,n):
 v=[[],[]]
 while min(map(len,v))<n//2:
  k=int(base%9>=3)
  if len(v[k])<n//2:v[k].append(base)
  base+=1
 return [x for pair in zip(*v) for x in pair]
def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='704000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 return e
def node(script,*args,timeout=600):return subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/script),*map(str,args)],cwd=ROOT,env=env(),check=True,timeout=timeout)
def quant(xs,p):
 v=sorted(x for x in xs if x is not None);return v[max(0,min(len(v)-1,math.ceil(p*len(v))-1))] if v else None
def cp(k,n,alpha=.05):
 from scipy.stats import beta
 return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.] if n else [0.,1.]
def seal(name):save(name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(D.iterdir()) if p.suffix in ('.py','.cjs') or p.name=='THEORY.md' or (p.suffix=='.json' and p.name!=name)]))
def checkseal(name):
 for p in load(D/name)['files']:assert pin(ROOT/p['path'])==p,p
