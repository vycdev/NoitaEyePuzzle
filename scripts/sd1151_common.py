"""Owned SRCDEC puzzle research utilities. Import never opens Eye data."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/sd1151'; R=ROOT/'results/srcdec_1151_20261106'
for p in (G,R,G/'tmp',G/'cache',G/'pinned',G/'books',G/'witnesses'):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
(G/('owned_pid_'+str(os.getpid())+'.txt')).write_text(str(os.getpid()))
import ast,collections,copy,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time
START=dt.datetime.fromisoformat('2026-11-06T22:38:33+00:00'); PIN='732551bf4'
PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz '
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
 row=dict(stage=stage,utc=now.isoformat(),awake_upper_bound_seconds=elapsed,method='All elapsed seconds charged on owner-declared nonsleeping Mac',numerical_workers=1,threads=1,**kw)
 with (R/'CLOCK1151.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert elapsed<12600,'original 3.5-hour limit';return elapsed
def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('sd1151_*')]+[str(R.relative_to(ROOT))]
 paths += [p for p in ('notes/SRCDEC_20261106.md','notes/pending/step1151_IDEAS_ROWS.md') if (ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
 subprocess.run([PY,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
 subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
 if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','SRCDEC step1151: '+label],cwd=ROOT,check=True)
 for attempt in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
 raise RuntimeError('12 concurrent push retries exhausted')
def union_geometry(lengths=L,tree=TREE,copies=COPIES,mask=MASK):
 offsets=list(itertools.accumulate([0]+lengths));parent=list(range(sum(lengths)))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(x,y):parent[root(y)]=root(x)
 for i,j,f in tree:
  for t in range(f):join(offsets[i]+t,offsets[j]+t)
 for i,s,j,t,n in copies:
  for k in range(n):join(offsets[i]+s+k,offsets[j]+t+k)
 for t,e in enumerate(mask):
  if e:join(t,offsets[1]+t)
 classes=[[root(offsets[b]+t) for t in range(n)] for b,n in enumerate(lengths)]
 neq={(min(classes[i][f],classes[j][f]),max(classes[i][f],classes[j][f])) for i,j,f in tree}
 neq|={(min(classes[0][t],classes[1][t]),max(classes[0][t],classes[1][t])) for t,e in enumerate(mask) if not e}
 assert all(a!=b for a,b in neq)
 return classes,sorted(neq)
