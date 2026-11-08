"""MARATHON106 owned puzzle research utilities; imports never read Eye bytes."""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/m106_1204'; R=ROOT/'results/marathon106_1204_20261108'
for p in (G,R,*[G/n for n in ('tmp','cache','books','inputs','answers','outputs','logs')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PIP_CACHE_DIR=str(G/'cache/pip'))
from functools import lru_cache
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time,shutil
START=dt.datetime.fromisoformat('2026-11-08T18:12:46+00:00'); DEADLINE=START+dt.timedelta(hours=4)
PY='/Users/vycdev/eyeloop/venv/bin/python'
BULK=G;OUT=R;PYTHON=PY
ABC='abcdefghijklmnopqrstuvwxyz '; L=[98,102,117,101,136,123,118,119,113]; ALIGN=[54,57,60,50,52,54,56,58,60]
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp')
 with tmp.open('w')as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();x=dict(stage=stage,utc=utc(),awake_upper_seconds=elapsed,method='UTC elapsed on owner-declared never-sleeping Mac')
 with (R/'CLOCK1204.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert elapsed<14400;return elapsed
def checkpoint(label):
 paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('m106_1204_*')]+[str(R.relative_to(ROOT)),'notes/MARATHON106_20261108.md','notes/pending/step1204_IDEAS_ROWS.md'];paths=[p for p in paths if(ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','MARATHON106 step1204: '+label],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('push retries exhausted')
if __name__=='__main__':checkpoint(sys.argv[1])

def worker_policy(stage):
 p=subprocess.run(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],capture_output=True,text=True,check=True)
 message=p.stdout.strip();n=1 if ' running' in message else 2
 with (R/'WORKERS1204.jsonl').open('a') as f:f.write(json.dumps(dict(utc=utc(),stage=stage,status=message,worker_limit=n,used_workers=1,library_threads=1))+'\n')
 return 1
