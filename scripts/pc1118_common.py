"""Owned PASSCORE puzzle research; importing does not open actual puzzle input."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/pc1118';R=ROOT/'results/passcore_1118_20261106'
for p in [R,G,*[G/name for name in ['tmp','cache','books','inputs','answers','outputs']]]:p.mkdir(parents=True,exist_ok=True)
if not(G/'.gitignore').exists():(G/'.gitignore').write_text('*\n')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,copy,ctypes,datetime,hashlib,itertools,json,math,random,re,subprocess,time,unicodedata,urllib.request
START=datetime.datetime.fromisoformat('2026-11-06T09:32:40+00:00');PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
TABLE_SHA='5d1340fbcfc43f6406136809f4f3dd4edbe33a2b9d649a3ba95ffe1dfb55426a';V3_SHA='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
def read(p):return json.loads(Path(p).read_text())
def write(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);p=p if p.is_absolute()else ROOT/p
 return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),sha256=sha(p),bytes=p.stat().st_size)
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();v=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with(R/'CLOCK1118.jsonl').open('a')as f:f.write(json.dumps(v,sort_keys=True)+'\n')
 print(json.dumps(v),flush=True);assert elapsed<12600,'HARD_TIME_LIMIT';return elapsed

def checkpoint(label):
 paths=[str(p.relative_to(ROOT))for pat in ['scripts/pc1118_*','results/passcore_1118_20261106','notes/PASSCORE_20261106.md','notes/pending/step1118_IDEAS_ROWS.md']for p in ROOT.glob(pat)]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','PASSCORE 1118: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Git delivery exhausted')
def pushed(p):
 data=subprocess.check_output(['git','show','origin/main:'+str(Path(p).relative_to(ROOT))]);assert hashlib.sha256(data).hexdigest()==sha(p)
def pattern(x):
 d={};return [d.setdefault(v,len(d))for v in x]
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8]and j in [4,6,7,8]else 5
TREE=[(i,j,fork(i,j))for i in range(9)for j in range(i+1,9)]
