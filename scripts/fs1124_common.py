"""Owned step1124 puzzle experiments; no import of historical mutable modules."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=Path(os.environ.get('FS1124_GENERATED',str(ROOT/'generated/fs1124'))).resolve();R=ROOT/'results/freestep2_1124_20261106'
assert G.is_relative_to(ROOT/'generated'),'Allbulkandcachewritesmustberepositorygeneratedlocal'
for p in [G,R,G/'tmp',G/'cache',G/'inputs',G/'answers',G/'outputs',G/'books']:p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,copy,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time
START=dt.datetime.fromisoformat('2026-11-06T12:58:16+00:00')
L=[98,102,117,101,136,123,118,119,113]
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
V3_SHA='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
TABLE_SHA='5d1340fbcfc43f6406136809f4f3dd4edbe33a2b9d649a3ba95ffe1dfb55426a'
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,max_workers=2,numeric_threads_per_worker=1,**kw)
 with (R/'CLOCK1124.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert elapsed<12600,'HARD_TIME_LIMIT';return elapsed
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def pushed(path):
 data=subprocess.check_output(['git','show','origin/main:'+str(path.relative_to(ROOT))],cwd=ROOT);assert hashlib.sha256(data).hexdigest()==sha(path),('NOT_PUSHED',str(path))
def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('fs1124_*')]+[str(R.relative_to(ROOT))]
 paths += [p for p in ['notes/FREESTEP2_20261106.md','notes/pending/step1124_IDEAS_ROWS.md'] if (ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],check=True,cwd=ROOT);subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True,cwd=ROOT);subprocess.run(['git','diff','--cached','--check'],check=True,cwd=ROOT)
 if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','FREESTEP1124: '+label],check=True,cwd=ROOT)
 for attempt in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,cwd=ROOT);time.sleep(min(2+attempt,10))
 raise RuntimeError('Concurrent push retries exhausted')
