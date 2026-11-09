"""Owned ROOTCORE puzzle audit utilities; all clocks use conservative UTC elapsed."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,pathlib,random,re,shutil,subprocess,time,unicodedata
from functools import lru_cache
ROOT=pathlib.Path(__file__).resolve().parents[1];R=ROOT/'results/rootcore_1214_20261109';G=ROOT/'generated/rc1214'
START=dt.datetime.fromisoformat('2026-11-09T01:57:10+00:00');DEADLINE=START+dt.timedelta(hours=4);PY=sys.executable
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113];ALIGN=[54,57,60,50,52,54,56,58,60]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
COPIES=[(i,54+3*i,j,54+3*j,34)for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)]
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5
TREE=[(i,j,fork(i,j))for i,j in itertools.combinations(range(9),2)]
for k in ('TMPDIR','TMP','TEMP'):os.environ[k]=str(G/'tmp')
os.environ.update(XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def read(p):return json.loads(pathlib.Path(p).read_text())
def write(p,x):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=pathlib.Path(p);p=p if p.is_absolute()else ROOT/p
 return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def remaining():return (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
def clock(stage,**kw):
 x=dict(stage=stage,utc=utc(),charged_seconds=14400-remaining(),remaining_seconds=remaining(),**kw)
 with (R/'CLOCK1214.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert remaining()>0,'HARD_TIME_LIMIT';return x

def disk(stage):
 free=shutil.disk_usage(ROOT).free;clock('disk',where=stage,free_bytes=free);assert free>=5*1024**3,'DISK_FLOOR';return free

def checkpoint(message):
 from rc1214_report import report
 report()
 paths=[str(p.relative_to(ROOT))for p in (ROOT/'scripts').glob('rc1214_*')]+[str(R.relative_to(ROOT)),'notes/ROOTCORE_20261109.md','.gitignore']
 subprocess.run(['git','add','--',*[p for p in paths if (ROOT/p).exists()]],check=True)
 subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','ROOTCORE step1214: '+message],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retries exhausted')
def defs(path,names,ns=None):
 nodes=[n for n in ast.parse(pathlib.Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert len(nodes)==len(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals()if ns is None else ns)
defs(ROOT/'scripts/sk1205_model.py',{'config','rankmap','site','legal','encode','draw','ties_hold','check'})
defs(ROOT/'scripts/sk1205_stage1.py',{'pattern','structural_null'})
