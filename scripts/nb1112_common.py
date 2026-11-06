"""Owned NAMEBEAM puzzle-research helpers; import never opens Eye packets."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/nb1112';R=ROOT/'results/namebeam_1112_20261106'
for p in [R,G,*[G/s for s in ['tmp','cache','books','inputs','answers','outputs','tables']]]:p.mkdir(parents=True,exist_ok=True)
if not(G/'.gitignore').exists():(G/'.gitignore').write_text('*\n')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,copy,ctypes,datetime,hashlib,itertools,json,math,random,re,shutil,subprocess,time,unicodedata,urllib.request
START=datetime.datetime.fromisoformat('2026-11-06T07:33:24+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113]
V3_SHA='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
def read(p):return json.loads(Path(p).read_text())
def write(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb')as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def pin(p):
 p=Path(p);p=p if p.is_absolute()else ROOT/p
 return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),sha256=sha(p),bytes=p.stat().st_size)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 v=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with(R/'CLOCK1112.jsonl').open('a')as f:f.write(json.dumps(v,sort_keys=True)+'\n')
 print(json.dumps(v),flush=True);assert elapsed<12600,'HARD_TIME_LIMIT';return elapsed
def checkpoint(label):
 paths=[str(p.relative_to(ROOT))for pat in ['scripts/nb1112_*','results/namebeam_1112_20261106','notes/NAMEBEAM_20261106.md','notes/pending/step1112_IDEAS_ROWS.md']for p in ROOT.glob(pat)]
 subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
 subprocess.run([PY,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
 subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
 subprocess.run(['git','-c','pack.threads=1','commit','-m','NAMEBEAM 1112: '+label],cwd=ROOT,check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
 raise RuntimeError('Concurrent push retries exhausted')
def pushed(p):
 p=Path(p);data=subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))],cwd=ROOT)
 assert hashlib.sha256(data).hexdigest()==sha(p),'SEAL_NOT_PUSHED'
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def locate(rel):
 for root in [ROOT,ROOT.with_name('NoitaEyePuzzle')]+[ROOT.with_name(f'NoitaEyePuzzle-lane{k}')for k in range(3,16)]:
  p=root/rel
  if p.is_file():return p
 raise FileNotFoundError(rel)
