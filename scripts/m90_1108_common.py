"""Owned administrative helpers for Marathon90 puzzle research."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']: os.environ[k]='1'
from pathlib import Path
import json,hashlib,datetime,time,subprocess,sys,random,itertools,collections,ast,re
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/m90_1108';R=ROOT/'results/marathon90_1108_20261106'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),PYTHONPYCACHEPREFIX=str(G/'cache'))
START=datetime.datetime.fromisoformat('2026-11-06T05:55:22+00:00')
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
L=[98,102,117,101,136,123,118,119,113]
def read(p):return json.loads(Path(p).read_text())
def write(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);p=p if p.is_absolute()else ROOT/p
 return dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 v=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with(R/'CLOCK1108.jsonl').open('a')as f:f.write(json.dumps(v,sort_keys=True)+'\n')
 print(json.dumps(v),flush=True);assert elapsed<12600,'HARD_TIME_LIMIT';return elapsed
def checkpoint(label):
 pats=['scripts/m90_1108_*','results/marathon90_1108_20261106','notes/MARATHON90_20261106.md','notes/pending/step1108_IDEAS_ROWS.md']
 paths=[str(p.relative_to(ROOT))for pat in pats for p in ROOT.glob(pat)]
 subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
 subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
 subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
 subprocess.run(['git','-c','pack.threads=1','commit','-m','MARATHON90 1108: '+label],cwd=ROOT,check=True)
 for _ in range(8):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
 raise RuntimeError('Delivery retries exhausted')
def pushed(p):
 data=subprocess.check_output(['git','show','origin/main:'+str(Path(p).relative_to(ROOT))],cwd=ROOT)
 assert hashlib.sha256(data).hexdigest()==sha(p),'FREEZE_NOT_PUSHED'
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
