"""Step1075 owned bookkeeping. Import never reads Eye inputs."""
import os, sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/exact_census2_1075_20261105';G=ROOT/'generated/ec1075'
for s in ['tmp','cache','inputs','answers','outputs','books']:(G/s).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import json,hashlib,datetime as dt,time,subprocess,random,itertools,collections,re,math,ast,urllib.request,unicodedata
START=dt.datetime.fromisoformat('2026-11-05T14:12:50+00:00')
PY=sys.executable
L=[98,102,117,101,136,123,118,119,113]
ALPH='abcdefghijklmnopqrstuvwxyz '
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
NA=['AQ82','AT82','ABIT82','AQ41','DTRI','S3C7C41','W13C5']
OTHER=['SD_TRIT','RAILRING','FOLDMOB','WALL9','RAILPAIR','WALL81','WALL82','FOLDA81']
MACHINES=NA+OTHER
DOMAINS={**dict.fromkeys(NA,82**3*83),**dict.fromkeys(OTHER,2**24),'SD_TRIT':6480,'RAILRING':164,'FOLDMOB':531360}
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=sha(p))
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,workers=1,**kw)
 with (R/'CLOCK1075.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert elapsed<12600,'3.5hour hard limit'
 return elapsed

def checkpoint(message):
 paths=[str(p.relative_to(ROOT)) for pat in ['scripts/ec1075*','generated/ec1075/.gitignore','results/exact_census2_1075_20261105','notes/EXACT_CENSUS2_20261105.md','notes/pending/step1075_IDEAS_ROWS.md','notes/pending/ALERT_DRAFT_1075.md'] for p in ROOT.glob(pat)]
 subprocess.run(['git','add','--',*paths],check=True)
 subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
 subprocess.run(['git','diff','--cached','--check'],check=True)
 subprocess.run(['git','-c','pack.threads=1','commit','-m','Step1075: '+message],check=True)
 for _ in range(15):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Concurrent push retries exhausted')

def recipe_modules():
 # Execute immutable copied model definitions without their historical side-effect imports.
 ns={k:v for k,v in globals().items() if not k.startswith('__')}
 for kind in ['na','m82']:
  local={**ns};exec((ROOT/f'scripts/ec1075_{kind}_recipes.py').read_text(),local)
  yield local
