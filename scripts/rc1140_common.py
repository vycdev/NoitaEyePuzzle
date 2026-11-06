"""REDCOUNT owned paths; one numerical thread; no source import side effects."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; G=ROOT/'generated/rc1140'; R=ROOT/'results/redcount_1140_20261106'
for p in [G,R,G/'tmp',G/'cache',G/'books',G/'inputs',G/'outputs',G/'answers']:p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE','POLARS_MAX_THREADS','RAYON_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,copy,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time
START=dt.datetime.fromisoformat('2026-11-06T18:08:14+00:00'); L=[98,102,117,101,136,123,118,119,113]
C35=ROOT/'generated/cy1135';R35=ROOT/'results/coresynth_1135_20261106';M95=ROOT.with_name('NoitaEyePuzzle');R95=M95/'results/marathon95_1137_20261106';G95=M95/'generated/m95_1137';RJ=ROOT.with_name('NoitaEyePuzzle-lane3')
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();r=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,workers=1,threads=1,**kw)
 with (R/'CLOCK1140.jsonl').open('a') as f:f.write(json.dumps(r,sort_keys=True)+'\n')
 print(json.dumps(r),flush=True);assert elapsed<12600,'HARD_TIME_LIMIT';return elapsed

def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('rc1140_*')]+[str(R.relative_to(ROOT)),'notes/REDCOUNT_20261106.md','notes/pending/step1140_IDEAS_ROWS.md'];paths=[p for p in paths if (ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True);subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True);subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
 if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','REDCOUNT step1140: '+label],cwd=ROOT,check=True)
 for i in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','--autostash','origin','main'],cwd=ROOT,check=True);time.sleep(2)
 raise RuntimeError('DELIVERY_BLOCKED')
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
