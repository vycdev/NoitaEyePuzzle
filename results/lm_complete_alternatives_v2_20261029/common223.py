"""Owned step223 inputs, one numerical worker, UTC/monotonic checkpoints."""
import datetime,hashlib,json,math,os,random,time
from pathlib import Path
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
DATA=Path('/Users/vycdev/code/NoitaEyePuzzle')
CAP=12600
NS=223000000

def save(name,value):
    p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def load(name):return json.loads((ROOT/name).read_text())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rng(tag,purpose):return random.Random(int.from_bytes(hashlib.sha256(f'{NS}:{purpose}:{tag}'.encode()).digest()[:8],'little'))
def seed(tag,purpose):return rng(tag,purpose).getrandbits(64)
def clock(stage):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=time.monotonic()-load('START.json')['monotonic']
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,remaining_seconds=CAP-elapsed)
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    assert elapsed<CAP,'hard awake limit'
    return row

def verify_seal():
    for row in load('SEAL.json')['files']:assert digest(ROOT/row['path'])==row['sha256'],row['path']
