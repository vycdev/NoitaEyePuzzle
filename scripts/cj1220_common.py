"""COLDECAY owned research utilities. Import never reads Eye packet bytes."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/cj1220';R=ROOT/'results/cribjob2_1220_20261109'
for p in (G,R,*[G/s for s in ('tmp','cache','books','inputs','answers','outputs','logs','pinned')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1',PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time,statistics
from functools import lru_cache
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-09T05:43:19+00:00');DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5
TREE=[(i,j,fork(i,j)) for i,j in itertools.combinations(range(9),2)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f';RULE='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
def read(p):return json.loads(Path(p).read_text())
def compact(x):
 if isinstance(x,list):return [compact(v)for v in x]
 if isinstance(x,dict):
  drop={'plaintext','sigma','key','tau','prefix_witness'}if x.get('status')in('SAT','UNSAT','CAPPED')and isinstance(x.get('output'),dict)else set()
  return {k:compact(v)for k,v in x.items()if k not in drop}
 return x
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if p.is_relative_to(R):x=compact(x)
 p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals())
DESIGNS={'BEATTY17':17,'COSTAS19':19,'STERN17':17,'PROUHET13':13}
defs(ROOT/'scripts/m101_1175_models.py',{'permutation','independent_permutation','fractions'},globals())
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())
ALL=(1<<83)-1
defs(ROOT/'scripts/m101_1175_decoder.py',{'matching'},globals())
import shutil

def clock(stage, **kw):
 now=dt.datetime.now(dt.timezone.utc)
 x=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),free_bytes=shutil.disk_usage(ROOT).free,**kw)
 with (R/'CLOCK1220.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True)
 assert now<DEADLINE
 return x

def guard(stage, cap=0, reserve=1200):
 x=clock(stage,cap_seconds=cap,reserve_seconds=reserve)
 assert x['free_bytes']>=5*1024**3,'DISK_BELOW_5_GIB'
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+reserve,'CLOSEOUT_RESERVE'
 return x

def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('cj1220_*')]
 paths += [str(R.relative_to(ROOT)),'notes/CRIBJOB2_20261109.md','notes/pending/step1220_IDEAS_ROWS.md']
 paths=[p for p in paths if (ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],check=True)
 subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
 subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','CRIBJOB2 step1220: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retry limit')

if __name__=='__main__':checkpoint(sys.argv[1])
