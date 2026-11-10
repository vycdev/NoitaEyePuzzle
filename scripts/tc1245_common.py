"""Step 1245 local puzzle research bookkeeping and bounded checkpoints."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(os.environ.get('TC1245_ROOT',str(Path(__file__).resolve().parents[1])))
G=ROOT/'generated/tc1245'; R=ROOT/'results/tcact_1245_20261110'
for p in (G,R,*[G/x for x in ('tmp','cache','books','inputs','answers','outputs')]):p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONPYCACHEPREFIX=str(G/'cache/pyc'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time
START=dt.datetime.fromisoformat('2026-11-10T07:33:05+00:00'); DEADLINE=START+dt.timedelta(hours=4)
PY='/Users/vycdev/eyeloop/venv/bin/python'; ABC='abcdefghijklmnopqrstuvwxyz '; L=[98,102,117,101,136,123,118,119,113]
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=G/'tmp'/('atomic_'+sha(str(p).encode())+'.tmp');tmp.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=len(b),sha256=sha(b))
def event(n,x):
 with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,metadata=False):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free;event('CLOCK1245',dict(stage=stage,elapsed=elapsed,free_bytes=free,metadata_only=metadata));assert elapsed<14400,'FOUR_HOUR_LIMIT'
 if not metadata:assert free>=8*1024**3,'DISK_8_GIB_STOP_NEW_BULK'
 return elapsed
def defs(path,names,ns):
 nodes=[n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
def checkpoint(label,ledger=False):
 clock('checkpoint_'+label,metadata=True)
 paths=['.gitignore','scripts/tc1245_*','results/tcact_1245_20261110','notes/TCACT_20261110.md']
 if ledger:
  paths+=['notes/IDEAS.md','data/research-map.json','research-map.html']
  if (ROOT/'notes/pending').exists() or subprocess.check_output(['git','ls-files','notes/pending'],text=True).strip():paths.append('notes/pending')
 subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','TCACT1245: '+label],check=True)
 for _ in range(15):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_FAILED')
