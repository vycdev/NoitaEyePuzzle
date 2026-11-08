"""Owned SKELR1205 puzzle research utilities; imports never read Eye data."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/sk1205';R=ROOT/'results/skelr_1205_20261108'
for p in (G,R,*[G/s for s in ('tmp','cache','books','inputs','answers','outputs','logs','pinned')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1',PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time,statistics,shutil,unicodedata
from functools import lru_cache
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-08T18:17:35+00:00');DEADLINE=START+dt.timedelta(hours=4)
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5
TREE=[(i,j,fork(i,j))for i,j in itertools.combinations(range(9),2)]
COPIES=[(i,54+3*i,j,54+3*j,34)for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)]
CLOCK_PATH=R/'CLOCK1205.jsonl'
RULE='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);p=p if p.is_absolute()else ROOT/p
 return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def compact(x):
 if isinstance(x,list):return [compact(v)for v in x]
 if isinstance(x,dict):return {k:compact(v)for k,v in x.items()if k not in {'plaintext','sigma','key','tau','ciphertext','ct','prefix_witness','complete_keys'}}
 return x

def defs(path,names,ns=None):
 ns=globals()if ns is None else ns;nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)

def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);x=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
 with CLOCK_PATH.open('a')as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert now<DEADLINE;return x

def remaining():return(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
def checkpoint(label):
 paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('sk1205_*')]+[str(R.relative_to(ROOT)),'notes/SKELR_20261108.md','notes/IDEAS.md','README.md','notes/REQUEST_DRAFT_1205.md']
 paths += subprocess.check_output(['git','ls-files','-m','-d','notes/pending/*_IDEAS_ROWS.md'],text=True).splitlines()
 paths=[p for p in set(paths)if(ROOT/p).exists()or subprocess.run(['git','ls-files','--error-unmatch',p],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','SKELR1205: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retries exhausted')

def workers(stage):
 p=subprocess.run([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=20)
 status=p.stdout.strip();running=bool(re.search(r'long job:.* running',status,re.I));terminal=any(x in status.lower()for x in('no running','no long','failed','completed','finished','none','idle'));n=1 if running or not terminal else 2
 clock('worker_allowance',stage_checked=stage,status=status,workers=n);return n
if __name__=='__main__':checkpoint(sys.argv[1])
