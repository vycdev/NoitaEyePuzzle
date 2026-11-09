"""Owned, bounded step 1230 Noita puzzle experiments."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/s3c1230';R=ROOT/'results/s3cont_1230_20261109'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PIP_CACHE_DIR=str(G/'cache/pip'))
import collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-09T15:35:53+00:00');DEADLINE=START+dt.timedelta(hours=4);CUTOFF=DEADLINE-dt.timedelta(minutes=25)
PY='/Users/vycdev/eyeloop/venv/bin/python';L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz '
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest());q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(q,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(n,x):
 with (G/'logs'/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,launch=False):
 sec=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free;event('CLOCK1230',dict(stage=stage,awake_seconds=sec,free_bytes=free));assert sec<14400,'FOUR_HOUR_CAP';assert free>=(6 if launch else 3)*1024**3,'DISK_FLOOR';return sec
def object_bytes(commit,path):return subprocess.check_output(['git','show',commit+':'+path])
def pushed(n):assert object_bytes('origin/main',str((R/(n+'.json')).relative_to(ROOT)))==(R/(n+'.json')).read_bytes()
def checkpoint(label):
 import fcntl
 with (G/'tmp/checkpoint.lock').open('a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
  return _checkpoint_locked(label)
def _checkpoint_locked(label):
 clock('checkpoint:'+label)
 for p in (G/'logs').glob('*.jsonl'):
  if p.stat().st_size<450000:(R/p.name).write_bytes(p.read_bytes())
 def save(message):
  paths=[str(p.relative_to(ROOT))for p in (ROOT/'scripts').glob('s3c1230_*')]+[str(R.relative_to(ROOT)),'generated/s3c1230/.gitignore']
  paths += [p for p in ['notes/S3CONT_20261109.md','notes/pending/step1230_IDEAS_ROWS.md','notes/REQUEST_DRAFT_1230.md']if(ROOT/p).exists()]
  subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
  if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','S3CONT step1230: '+message],check=True)
 save(label)
 for attempt in range(15):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  save('preserve owned checkpoint edits before rebase')
  pull=subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],timeout=90)
  if pull.returncode:
   conflicts=subprocess.check_output(['git','diff','--name-only','--diff-filter=U'],text=True).splitlines()
   if conflicts==['notes/pending/step1230_IDEAS_ROWS.md']:
    pp=ROOT/conflicts[0]
    if not pp.exists():pp.parent.mkdir(parents=True,exist_ok=True);pp.write_bytes(object_bytes('REBASE_HEAD',conflicts[0]))
    subprocess.run(['git','add','--',conflicts[0]],check=True);subprocess.run(['git','-c','pack.threads=1','rebase','--continue'],env=os.environ|{'GIT_EDITOR':'true'},check=True)
   else:raise RuntimeError('PULL_REBASE_FAILED_WITHOUT_OWN_PENDING_CONFLICT:'+repr(conflicts))
 raise RuntimeError('PUSH_RETRIES_EXHAUSTED')

def hosts():
 old=ROOT/'results/s2chost_1223_20261109';out=[]
 for j in range(1,10):
  names=read(old/f'ROUND1223_{j}.json')['admitted'];out.extend(x for x in read(old/f'ROUND_FREEZE1223_{j}.json')['hosts']if x['name']in names)
 assert len(out)==34;return out
SKPATH=ROOT/'results/coreskel3_1225_20261109/SKELETON1225.json'
def skeleton():return read(SKPATH)
def edges():
 return [(c[0],v)for c in skeleton()['classes']for v in c[1:]]
