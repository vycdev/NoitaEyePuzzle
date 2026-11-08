"""BASEPRE owned puzzle research utilities; imports never read Eye bytes."""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/bp1206'; R=ROOT/'results/basepre_1206_20261108'
for p in (G,R,*[G/n for n in ('tmp','cache','books','inputs','answers','outputs','logs')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time,shutil
START=dt.datetime.fromisoformat('2026-11-08T18:42:22+00:00'); DEADLINE=START+dt.timedelta(hours=4)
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
 with (R/'CLOCK1206.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert elapsed<14400;return elapsed
def checkpoint(label):
 paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('bp1206_*')]+[str(R.relative_to(ROOT)),'notes/BASEPRE_20261108.md','notes/pending/step1206_IDEAS_ROWS.md'];paths=[p for p in paths if(ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','BASEPRE step1206: '+label],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('push retries exhausted')
if __name__=='__main__':checkpoint(sys.argv[1])

SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RULE='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def remaining():return (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
