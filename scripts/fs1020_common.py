"""Task 1020 puzzle research; serial, local outputs and explicit inputs."""
import sys
sys.dont_write_bytecode = True
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/first_symbol_framing_1020_20261104'
G = R/'generated'
for folder in ['tmp','cache','inputs','outputs','tables']:
    (G/folder).mkdir(parents=True,exist_ok=True)
for var in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[var] = '1'
for var in ['TMPDIR','TMP','TEMP']:
    os.environ[var] = str(G/'tmp')
os.environ.update(XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import json,hashlib,datetime,time,subprocess,itertools,random,collections
START = datetime.datetime.fromisoformat('2026-11-04T16:33:27+00:00')
C0 = [50,80,36,76,63,34,27,77,33]
LENGTHS = [98,102,117,101,136,123,118,119,113]
OPEN = [24,24,24,5,9,5,20,20,20]
LANE2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
LANE3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
def canon(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(obj):return hashlib.sha256(canon(obj).encode()).hexdigest()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def write(path,obj):Path(path).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def checkpoint(stage,**extra):
    elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed,conservative_machine_seconds=elapsed,workers=1,**extra)
    with (R/'CLOCK1020.jsonl').open('a') as f:f.write(canon(row)+'\n')
    if stage != 'before_call':print(canon(row),flush=True)
    assert elapsed<12000, '200 machine minutes including 20-minute closeout reserve'
    return row
