"""Step1081 step-table bookkeeping; imports never open Eye or answer packets."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/steptable_1081_20261105';G=ROOT/'generated/st1081'
for s in ['tmp','cache','inputs','answers','outputs','books']:(G/s).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import json,hashlib,datetime as dt,time,subprocess,random,itertools,collections,re,math,ast,urllib.request,unicodedata,shutil
START=dt.datetime.fromisoformat('2026-11-05T18:39:20+00:00');PY=sys.executable
L=[98,102,117,101,136,123,118,119,113];ALPH='abcdefghijklmnopqrstuvwxyz '
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);p=p if p.is_absolute()else ROOT/p
 return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),bytes=p.stat().st_size,sha256=sha(p))
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);e=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds=e,workers_max=2,**kw)
 with(R/'CLOCK1081.jsonl').open('a')as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert e<12600,'3.5 hour hard limit';return e
def checkpoint(message):
 paths=[str(p.relative_to(ROOT))for pat in ['scripts/st1081_*','results/steptable_1081_20261105','notes/STEPTABLE_20261105.md','notes/pending/step1081_IDEAS_ROWS.md']for p in ROOT.glob(pat)]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','Step1081 step tables: '+message],check=True)
 for _ in range(15):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','--autostash','origin','main'],check=True)
 raise RuntimeError('Concurrent push retries exhausted')
def pushed(p):
 p=Path(p);raw=subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))]);assert hashlib.sha256(raw).hexdigest()==sha(p)

# Task-owned controllers can checkpoint concurrently; serialize only their Git
# transactions. Other lanes retain their normal independent push/rebase flow.
_checkpoint_unlocked=checkpoint
def checkpoint(message):
 import fcntl
 with(G/'tmp/checkpoint.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  return _checkpoint_unlocked(message)
