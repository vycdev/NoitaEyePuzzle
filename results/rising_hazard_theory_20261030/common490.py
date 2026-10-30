"""Step 490: clock, compact receipts, and explicitly owned storage only."""
import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[_v]='1'
from pathlib import Path
import datetime as dt, hashlib, json, time
OUT=Path(__file__).resolve().parent
ROOT=OUT.parent.parent
GEN=OUT/'generated'
os.environ.update(TMPDIR=str(GEN/'tmp'), XDG_CACHE_HOME=str(GEN/'cache'), PYTHONDONTWRITEBYTECODE='1')
START=dt.datetime(2026,10,30,4,38,tzinfo=dt.timezone.utc)
def save(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
def read(name): return json.loads((OUT/name).read_text())
def pin(path):
    p=Path(path); b=p.read_bytes()
    return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc); elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),elapsed_seconds=elapsed,remaining_seconds=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    assert elapsed<10800,'Measured-awake cap reached'
    print(json.dumps(row),flush=True)
    return row
