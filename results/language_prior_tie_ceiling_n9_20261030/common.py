"""Step716: task-local paths, immutable-input audit and single-thread runtime."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
import datetime,hashlib,importlib.util,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
os.environ['TMPDIR']=str(ROOT/'generated/tmp')
os.environ['PYTHONDONTWRITEBYTECODE']='1'
def save(name,value):
    p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(name):return json.loads((ROOT/name).read_text())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
def canon(xs):
    names={};return [names.setdefault(int(x),len(names)) for x in xs]
def clock(stage):
    s=read('START.json');e=time.monotonic()-s['monotonic']
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=e,remaining_seconds=s['cap_seconds']-e)
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    if e>=s['cap_seconds']:raise TimeoutError('716 hard measured-awake cap')
    return row
def load(path,name):
    assert path=='results/differential_crib_solver_20261029/model.py'
    spec=importlib.util.spec_from_file_location(name,ROOT/'model518.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
FAST=REPO/'results/language_prior_n9_calibration_fast_20261030'
OLD=REPO/'results/language_prior_n9_calibration_20261030'
N7=REPO/'results/language_prior_tiebreak_conditional_n7_20261030'
