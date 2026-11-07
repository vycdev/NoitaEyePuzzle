"""NAMEPROP puzzle research utilities. Import never reads the Eye packet."""
import os,sys
sys.dont_write_bytecode=True
sys.set_int_max_str_digits(500000)
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/np1174';R=ROOT/'results/nameprop_1174_20261107'
for p in (G,R,*[G/s for s in ('tmp','cache','books','inputs','answers','outputs','logs','pinned')]):p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-07T12:28:54+00:00');DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
OPEN=[24,24,24,5,9,5,20,20,20]
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5
TREE=[(i,j,fork(i,j)) for i,j in itertools.combinations(range(9),2)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals())
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);x=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
 with (R/'CLOCK1174.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert now<DEADLINE;return x

def child(script,args,cap,tag,memory=6*1024**3):
 log=G/'logs'/f'{tag}.log';receipt=G/'logs'/f'{tag}.monitor.json'
 cmd=[PY,str(ROOT/'scripts/np1174_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode','libproc','--receipt',str(receipt),'--',str(ROOT/script),*map(str,args)]
 with log.open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 x=read(receipt)|dict(tag=tag,log=pin(log),receipt=pin(receipt),supervisor_returncode=p.returncode)
 with (R/'CHILDREN1174.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 return x

def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('np1174_*')]+[str(R.relative_to(ROOT)),'notes/NAMEPROP_20261107.md','notes/pending/step1174_IDEAS_ROWS.md'];paths=[p for p in paths if (ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','NAMEPROP step1174: '+label],check=True)
 for _ in range(30):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Delivery failed')
