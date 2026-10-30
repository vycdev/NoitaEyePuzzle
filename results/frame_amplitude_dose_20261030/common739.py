import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib,json,hashlib,datetime as dt,subprocess,sys,time,math,collections,itertools,statistics
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-10-30T16:09:10+00:00');CAP=14400;RESERVE=1500
LAWS=['FRAME_SUM','FRAME_PRODUCT','SUFFIX_SHUTTER','DESCENT_SHUTTER','CAGE_COMMUTATOR'];CSTAR=json.loads((D/'DIAL.json').read_text())['c_star']
ARMS=[f'{law}_c{c}' for c in (41,CSTAR) for law in LAWS];ORDER=['K0',*[x for a in ARMS for x in (a,a+'_NULL')],'K0_NULL','R_6_1','R_6_3','K0_INDEPENDENT']
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):
 with pathlib.Path(p).open() as f:
  for l in f:
   if l.strip():yield json.loads(l)
def pin(p):
 p=pathlib.Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(s,delivery=False):
 now=dt.datetime.now(dt.timezone.utc);e=(now-START).total_seconds();z=dict(stage=s,utc=now.isoformat(),charged_awake_seconds=e,remaining_seconds=CAP-e)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);assert e<CAP-(0 if delivery else RESERVE);return CAP-e-(0 if delivery else RESERVE)
def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='739000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e
def node(script,*args,timeout=600,capture=False):
 return subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/script),*map(str,args)],env=env(),cwd=ROOT,check=True,timeout=timeout,capture_output=capture,text=capture)
def balanced(base,n):
 out=[[],[]]
 while min(map(len,out))<n//2:
  k=int(base%9>=3)
  if len(out[k])<n//2:out[k].append(base)
  base+=1
 return [x for pair in zip(*out) for x in pair]
def seal(n):
 ps=[p for p in D.iterdir() if p.suffix in ('.py','.cjs') or p.name in ('THEORY.md','PROTOCOL.json','DIAL.json')];save(n,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(ps)]))
def checkseal(n):
 for p in load(D/n)['files']:assert pin(ROOT/p['path'])==p,p

def cp(k,n,alpha=.05):
 from scipy.stats import beta
 return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.] if n else None
def quant(xs,p):
 a=sorted(x for x in xs if x is not None);return a[max(0,min(len(a)-1,math.ceil(len(a)*p)-1))] if a else None
def qs(xs):return {k:quant(xs,p) for k,p in [('min',0),('q025',.025),('q25',.25),('median',.5),('q75',.75),('q975',.975),('max',1)]}
