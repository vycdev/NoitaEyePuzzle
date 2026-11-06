"""Owned FAMDIV3 puzzle bookkeeping; no Eye access on import."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/fd3b_1153';R=ROOT/'results/famdiv3b_1153_20261106'
for p in [G,R,G/'tmp',G/'cache',G/'books',G/'inputs',G/'answers',G/'outputs']:p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE','POLARS_MAX_THREADS','RAYON_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,copy,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time,unicodedata,urllib.request
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-06T23:10:50+00:00')
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=sha(p))
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);s=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,measurement='Conservative elapsed time on nonsleeping Mac',numerical_worker_limit=1,threads_per_worker=1,**kw)
 with (R/'CLOCK1153.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert s<10800,'HARD_TIME_LIMIT';return s
def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('fd3b_1153_*')]+[str(R.relative_to(ROOT)),'notes/FAMDIV3B_20261106.md','notes/pending/step1153_IDEAS_ROWS.md'];paths=[p for p in paths if (ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True);subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True);subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
 if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','FAMDIV3B step1153: '+label],cwd=ROOT,check=True)
 for i in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT,timeout=50).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True);time.sleep(2)
 raise RuntimeError('DELIVERY_BLOCKED')
def load_pure(p):
 ns=dict(globals());nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign))]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns);return ns
def defs(p,names,ns):
 nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def frozen(p):assert subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))],cwd=ROOT)==p.read_bytes(),'UNCOMMITTED_FREEZE'
def pattern(xs):
 d={};return [d.setdefault(x,len(d)) for x in xs]
