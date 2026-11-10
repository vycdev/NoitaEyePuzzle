"""TCWALL1249 synthetic puzzle experiment; all new storage is repository-local."""
import os,sys,json,time,datetime as dt,hashlib,subprocess,shutil,random,re,collections,math,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/tw1249'; R=ROOT/'results/tcwall_1249_20261110'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime(2026,11,10,11,11,15,tzinfo=dt.timezone.utc)
DEADLINE=START+dt.timedelta(hours=4)
for folder in ('books','tmp','cache','inputs','answers','outputs','frozen'): (G/folder).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),PYTHONPYCACHEPREFIX=str(G/'cache'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=sha(b))
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=G/'tmp'/('atomic_'+sha(str(p).encode())+'.tmp');tmp.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def event(n,x):
 with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,metadata=False):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free;event('CLOCK1249',dict(stage=stage,elapsed=elapsed,free_bytes=free));assert elapsed<14400,'FOUR_HOUR_LIMIT'
 if not metadata:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed
def checkpoint(label,ledger=False):
 clock('checkpoint_'+label,True)
 paths=['.gitignore','scripts/tw1249*','results/tcwall_1249_20261110','notes/TCWALL_20261110.md']
 if ledger:paths+=['notes/IDEAS.md','data/research-map.json','research-map.html']
 if (ROOT/'notes/pending').exists() or subprocess.check_output(['git','ls-files','notes/pending'],text=True).strip():paths+=['notes/pending']
 subprocess.run(['git','add','-A','--',*paths],check=True)
 subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
 subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','TCWALL1249: '+label],check=True)
 for _ in range(15):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_FAILED')
