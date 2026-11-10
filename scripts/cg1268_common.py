"""Step1268 owned storage, one-thread numerical settings and stage checkpoints."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/cg1268'
R = ROOT/'results/tccore_1268_20261110'
for directory in (G, R, *(G/v for v in ('tmp','cache','books','frozen','inputs','answers','outputs','replay'))):
 directory.mkdir(parents=True, exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
 os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONPYCACHEPREFIX=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time
ANCHOR = json.loads((G/'anchor.json').read_text())
START = dt.datetime.fromisoformat(ANCHOR['utc'])
DEADLINE = START + dt.timedelta(hours=3.5)
AWAKE_START_MONO = ANCHOR['monotonic']
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 tmp=G/'tmp'/('atomic_'+sha(str(p).encode())+'.tmp')
 tmp.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n');os.replace(tmp,p)
def dump(name,x): write(R/(name+'.json'),x)
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=sha(b))
def event(name,x):
 with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,metadata=False):
 elapsed=time.monotonic()-AWAKE_START_MONO;free=shutil.disk_usage(ROOT).free
 event('CLOCK1268',dict(stage=stage,elapsed=elapsed,free_bytes=free))
 assert elapsed<12600,'3.5_HOUR_LIMIT'
 if not metadata:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed
def defs(path,names,ns):
 nodes=[n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
def checkpoint(label):
 clock('checkpoint_'+label,True)
 paths=['scripts/cg1268_*.py','results/tccore_1268_20261110','generated/cg1268/.gitignore']
 paths += [p for p in ('notes/TCCORE_20261110.md','notes/pending/step1268_IDEAS_ROWS.md') if (ROOT/p).exists()]
 subprocess.run(['git','add','-A','--',*paths],check=True)
 subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
 subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','TCCORE1268: '+label],check=True)
 for attempt in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_FAILED')
