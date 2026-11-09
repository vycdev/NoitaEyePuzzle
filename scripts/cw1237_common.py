"""CRIBSWAP task-local utilities; no input access at import."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/cw1237';R=ROOT/'results/cribswap_1237_20261109'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TEMP=str(G/'tmp'),TMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,shutil,subprocess,time
from functools import lru_cache
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-09T23:03:57+00:00');DEADLINE=START+dt.timedelta(hours=4);TAIL_END=DEADLINE-dt.timedelta(minutes=20)
RULE='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69';ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113];ALIGN=[54,57,60,50,52,54,56,58,60]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5
TREE=[(i,j,fork(i,j))for i in range(9)for j in range(i+1,9)]
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n');q.replace(p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),bytes=p.stat().st_size,sha256=sha(p.read_bytes()))
def event(n,x):
 R.mkdir(parents=True,exist_ok=True)
 with(R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage):
 e=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();event('CLOCK1237',dict(stage=stage,charged_awake_seconds=e,method='UTC elapsed charged on owner-declared nonsleeping Mac'));assert e<14400,'HARD_DEADLINE';return e
def disk(stage,launch=True):
 f=shutil.disk_usage(ROOT).free;event('DISK1237',dict(stage=stage,free_bytes=f));assert f>=(6 if launch else 3)*1024**3,'DISK_FLOOR';return f
def setup():
 for p in ('tmp','cache/clang','books','inputs','answers','outputs','logs'):(G/p).mkdir(parents=True,exist_ok=True)
 R.mkdir(parents=True,exist_ok=True)
def defs(p,names,ns):
 nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def checkpoint(label):
 clock('checkpoint:'+label);disk('checkpoint',False)
 paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('cw1237_*')]+[str(R.relative_to(ROOT))]+[str(p.relative_to(ROOT))for p in(ROOT/'notes/CRIBSWAP_20261109.md',ROOT/'notes/pending/step1237_IDEAS_ROWS.md')if p.exists()]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','CRIBSWAP step1237: '+label],check=True)
 for _ in range(15):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
def pushed(name):
 p=R/(name+'.json');assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes()
def job_status(stage):
 x=subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True,timeout=20).strip();event('JOBWATCH1237',dict(stage=stage,status=x));return x
if __name__=='__main__':setup();checkpoint(sys.argv[1])
