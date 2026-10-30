"""Step289 one-worker clocks and exact allowlisted historical imports."""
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

def clock(stage):
    start=json.loads((ROOT/'START.json').read_text());elapsed=time.monotonic()-start['monotonic']
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed,remaining_seconds=start['cap_seconds']-elapsed)
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    assert elapsed<start['cap_seconds'],'hard awake cap'
    return row

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def canon(seq):
    names={}
    return tuple(names.setdefault(x,len(names)) for x in seq)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,REPO/path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def history():
    import sys
    oldroot=REPO/'results/full_partition_scaling_20261029'
    if str(oldroot) not in sys.path:sys.path.append(str(oldroot))
    import posterior
    posterior.ROOT=ROOT
    return posterior
