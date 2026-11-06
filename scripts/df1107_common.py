"""Owned administrative utilities for the deck puzzle experiment."""
import os
for _v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[_v]='1'
from pathlib import Path
import json,hashlib,datetime,time,subprocess,sys,random,itertools,collections,ast,re
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/df1107';R=ROOT/'results/deckfamily_1107_20261106'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),PYTHONPYCACHEPREFIX=str(G/'cache'))
START=datetime.datetime.fromisoformat('2026-11-06T05:22:43+00:00')
def read(p):return json.loads(Path(p).read_text())
def write(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 v=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with (R/'CLOCK1107.jsonl').open('a')as f:f.write(json.dumps(v,sort_keys=True)+'\n')
 print(json.dumps(v),flush=True);assert elapsed<12600,'HARD_TIME_LIMIT';return elapsed
def checkpoint(label):
 owned=['scripts/df1107_*','results/deckfamily_1107_20261106','notes/DECKFAMILY_20261106.md','notes/pending/step1107_IDEAS_ROWS.md']
 paths=[str(p.relative_to(ROOT))for pattern in owned for p in ROOT.glob(pattern)]
 subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
 subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
 subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
 subprocess.run(['git','-c','pack.threads=1','commit','-m','DECKFAMILY1107: '+label],cwd=ROOT,check=True)
 for attempt in range(6):
  z=subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT)
  if z.returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
 raise RuntimeError('Git delivery retries exhausted')
