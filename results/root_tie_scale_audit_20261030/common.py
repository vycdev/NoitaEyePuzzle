import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[name]='1'
import json,hashlib,time,datetime,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parent;REPO=ROOT.parents[1]
os.environ['TMPDIR']=str(ROOT/'generated/tmp');os.environ['PYTHONDONTWRITEBYTECODE']='1'
def save(name,value):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((ROOT/name).read_text())
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clock(stage):
 s=read('START.json');elapsed=time.monotonic()-s['monotonic'];r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed,remaining_seconds=s['cap_seconds']-elapsed)
 with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 if elapsed>=s['cap_seconds']:raise TimeoutError('732 total cap')
 return r
 def_unused=0

def canon(xs):
 d={};return [d.setdefault(int(x),len(d)) for x in xs]
def load(path,name):
 assert path=='results/differential_crib_solver_20261029/model.py'
 sp=importlib.util.spec_from_file_location(name,ROOT/'model518.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
FAST=REPO/'results/language_prior_n9_calibration_fast_20261030';OLD=REPO/'results/language_prior_n9_calibration_20261030';N7=REPO/'results/language_prior_tiebreak_conditional_n7_20261030';S716=REPO/'results/language_prior_tie_ceiling_n9_20261030'
