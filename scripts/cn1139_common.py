"""Single-thread opening-crib puzzle research; imports never open Eye data."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LANE2=ROOT.with_name('NoitaEyePuzzle-lane2')
G=ROOT/'generated/cn1139';R=ROOT/'results/cribname2_1139_20261106'
for p in [G/'tmp',G/'cache',R]:p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,copy,datetime,hashlib,itertools,json,math,random,re,shutil,subprocess,time,unicodedata,urllib.request
START=datetime.datetime.fromisoformat('2026-11-06T18:00:08+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
SHAPES={151:[24,24,24,5,9,5,20,20,20],52:[2,2,2,5,9,5,9,9,9]}
FAMILIES=['LACED_SHUTTLE','CROSSING_WEFT','MATRIX_EJECT','COUNTERMATRIX','CREVASSE_LADDER','FIRN_FOLD','LOCK_CASCADE','BYPASS_SLUICE']
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),sha256=sha(p),bytes=p.stat().st_size)
def defs(p,names,ns):
 nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,**kw)
 with (R/'CLOCK1139.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert s<12600,'HARD_TIME_LIMIT';return s

def checkpoint(label,extra=()):
 paths=[str(p.relative_to(ROOT)) for pat in ['scripts/cn1139_*','results/cribname2_1139_20261106','notes/CRIBNAME2_20261106.md'] for p in ROOT.glob(pat)]
 subprocess.run(['git','add','--',*paths,*extra],check=True)
 subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 subprocess.run(['git','-c','pack.threads=1','commit','-m','CRIBNAME2 1139: '+label],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retries exhausted')
def pushed(p):
 p=Path(p);data=subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))]);assert hashlib.sha256(data).hexdigest()==sha(p),'SEAL_NOT_PUSHED'
defs(ROOT/'scripts/mc1109_models.py',{'fork','lcp','pattern','model','encrypt','synthetic'},globals())
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
COPIES=[(i,[54,57,60][i],j,[54,57,60][j],34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def inverse(deck):return [deck.index(g) for g in range(len(deck))]
def literal_decrypt(m,packet,inv):
 if sorted(inv)!=list(range(m['n'])):return None
 result=[]
 for row in packet:
  d=inverse(inv);out=[]
  for g in row:
   a=d.index(g)
   if a>=m['A']:return None
   out.append(a);d=[d[s] for s in m['actions'][a%2]]
  result.append(out)
 return result
