"""Step 212: owned paths, one thread, explicit inputs, persisted awake clock."""
import datetime, hashlib, importlib.util, json, math, os, random, time
from pathlib import Path
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
DATA=Path('/Users/vycdev/code/NoitaEyePuzzle')
HIST=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/equivalence_class_crib_solver_20261029')
START_UTC='2026-10-29T17:07:25+00:00'
CAP=12600
def save(name,value):
    p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(name):return json.loads((ROOT/name).read_text())
def clock(stage):
    now=datetime.datetime.now(datetime.timezone.utc);p=ROOT/'START.json'
    if not p.exists():save('START.json',dict(utc=START_UTC,monotonic=time.monotonic()-(now-datetime.datetime.fromisoformat(START_UTC)).total_seconds(),cap_awake_seconds=CAP,method='monotonic; Mac never sleeps per owner'))
    elapsed=time.monotonic()-load('START.json')['monotonic']
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,remaining_seconds=CAP-elapsed)
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    assert elapsed<CAP,'hard awake limit'
    return row
def load_old():
    spec=importlib.util.spec_from_file_location('copied142',ROOT/'model142.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def rng(tag,purpose):return random.Random(int.from_bytes(hashlib.sha256(f'212000000:{purpose}:{tag}'.encode()).digest()[:8],'little'))
def pins():
    return json.loads((DATA/'results/selection_matched_families_20261028/PROTOCOL.json').read_text())['source']['books']
def verify_seal():
    for r in load('SEAL.json')['files']:assert digest(ROOT/r['path'])==r['sha256'],r['path']
