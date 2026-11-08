"""Owned M1RED puzzle receipts and bounded direct-child execution."""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/m1r1210'; R=ROOT/'results/m1red_1210_20261108'
for p in (G,R,*[G/n for n in ('tmp','cache','inputs','outputs','logs','books','answers')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time,shutil
START=dt.datetime.fromisoformat('2026-11-08T22:32:03+00:00');DEADLINE=START+dt.timedelta(hours=4)
PY='/Users/vycdev/eyeloop/venv/bin/python';ABC='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113]; ALIGN=[54,57,60,50,52,54,56,58,60]
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_suffix(p.suffix+'.tmp')
 with t.open('w')as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.replace(t,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def disk(stage):
 x=dict(utc=utc(),stage=stage,free_bytes=shutil.disk_usage(ROOT).free,minimum_bytes=5*1024**3)
 filename='DISK_JOB1210.json'if os.environ.get('LONGJOB_NAME')=='basepre_job_1210'else'DISK_X1210.json'
 p=R/filename;o=read(p)if p.exists()else dict(rows=[]);o['rows'].append(x);write(p,o)
 return x['free_bytes']>=x['minimum_bytes']
def clock(stage):
 x=dict(utc=utc(),stage=stage,charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),method='UTC elapsed on owner-declared nonsleeping Mac')
 p=R/'CLOCK1210.json';o=read(p)if p.exists()else dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),rows=[]);o['rows'].append(x);write(p,o);print(json.dumps(x),flush=True);assert x['charged_awake_seconds']<14400
def checkpoint(label):
 paths=[str(p.relative_to(ROOT))for p in (ROOT/'scripts').glob('m1r1210*')]+[str(R.relative_to(ROOT)),'notes/M1RED_20261108.md','notes/pending/step1210_IDEAS_ROWS.md'];paths=[p for p in paths if(ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','M1RED step1210: '+label],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=90)
 raise RuntimeError('Push retries exhausted')
if __name__=='__main__':clock(sys.argv[1]);disk(sys.argv[1]);checkpoint(sys.argv[1])
