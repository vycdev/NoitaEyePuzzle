"""Task-owned synthetic card puzzle bookkeeping, no historical runtime imports."""
import os, sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/sc1255'; R=ROOT/'results/swapcegar_1255_20261110'
for p in (G,R,*[G/x for x in ('tmp','cache','books','pins','inputs','answers','outputs')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONPYCACHEPREFIX=str(G/'cache/pyc'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time
START=dt.datetime.fromisoformat('2026-11-10T12:41:25+00:00'); DEADLINE=START+dt.timedelta(hours=3.5)
PY='/Users/vycdev/eyeloop/venv/bin/python'; ABC='abcdefghijklmnopqrstuvwxyz '; L=[98,102,117,101,136,123,118,119,113]
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=G/'tmp'/('atomic_'+sha(str(p).encode())+'.tmp');t.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n');os.replace(t,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=sha(b))
def event(n,x):
 with (R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free;event('CLOCK1255',dict(stage=stage,awake_seconds=elapsed,free_bytes=free));assert elapsed<12600,'THREE_HALF_HOUR_CAP';assert free>=6*1024**3,'DISK_FLOOR';return elapsed
def defs(path,names,ns):
 nodes=[x for x in ast.parse((ROOT/path).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name in names];assert {x.name for x in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
def checkpoint(label):
 clock('checkpoint_'+label)
 paths=['scripts/sc1255_*','results/swapcegar_1255_20261110']
 for p in ('notes/SWAPCEGAR_20261110.md','notes/pending/step1255_IDEAS_ROWS.md'):
  if (ROOT/p).exists():paths.append(p)
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','SWAPCEGAR1255: '+label],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_FAILED')
