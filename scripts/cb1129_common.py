"""Single-worker batch deck-puzzle research, independently implemented search."""
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/cb1129';R=ROOT/'results/cribbatch2_1129_20261106'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
for p in (G/'tmp',G/'cache',R):p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',PYTHONPYCACHEPREFIX=str(G/'cache'))
import ast,collections,copy,datetime,hashlib,itertools,json,math,random,re,subprocess,sys,time,urllib.request,unicodedata
START=datetime.datetime.fromisoformat('2026-11-06T14:34:24+00:00')
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
SHAPE=[24,24,24,5,9,5,20,20,20]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=sha(p))
def defs(p,names,ns):
 nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,**kw)
 with (R/'CLOCK1129.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert s<12600,'3.5-hour cap';return s
def checkpoint(label,extra=()):
 paths=[str(p.relative_to(ROOT)) for pat in ['scripts/cb1129_*','results/cribbatch2_1129_20261106','notes/CRIBBATCH2_20261106.md'] for p in ROOT.glob(pat)]
 subprocess.run(['git','add','--',*paths,*extra],check=True)
 subprocess.run([sys.executable,'-B','scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 subprocess.run(['git','-c','pack.threads=1','commit','-m','CRIBBATCH2 1129: '+label],check=True)
 for i in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retries exhausted')
def fork(i,j):return max(f for bs,f in [(range(9),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)] if i in bs and j in bs)
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
defs(ROOT/'scripts/kt1110_independent.py',{'model','actions','encrypt','decode','exact'},globals())
def inverse(deck):return [deck.index(g) for g in range(len(deck))]
def sealed1122(name):
 p=ROOT/'results/cribshare_1122_20261106'/name;x=read(p)
 if 'output' in x and 'rows' not in x:
  q=x['output'];assert sha(ROOT/q['path'])==q['sha256'];return read(ROOT/q['path'])
 return x

def pattern(x):
 seen={};return [seen.setdefault(v,len(seen)) for v in x]
