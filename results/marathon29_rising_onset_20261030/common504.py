"""Step 504 owned storage, single-worker limits, and conservative awake clock."""
import os
for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
              'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[_name]='1'
from pathlib import Path
import datetime as dt
import hashlib
import json
import time

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent.parent
GEN=OUT/'generated'
START=dt.datetime(2026,10,30,5,10,16,tzinfo=dt.timezone.utc)
LIMIT=14400
os.environ.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),
                  PYTHONDONTWRITEBYTECODE='1')

def save(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')

def read(name):
    return json.loads((OUT/name).read_text())

def pin(path):
    p=Path(path);b=p.read_bytes()
    return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def clock(stage,stage_limit=None):
    now=dt.datetime.now(dt.timezone.utc)
    elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),elapsed_seconds=elapsed,
             remaining_seconds=LIMIT-elapsed,delivery_reserve_seconds=1200)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    assert elapsed<LIMIT,'Four-hour measured-awake limit'
    if stage_limit is not None:assert elapsed<stage_limit,'Stage budget exhausted'
    print(json.dumps(row),flush=True)
    return row

if __name__=='__main__':
    clock('start_receipt_written')
    save('START.json',dict(start_utc=START.isoformat(),measured_awake='All UTC elapsed charged on owner-described nonsleeping Mac',
         hard_limit_seconds=LIMIT,delivery_reserve_seconds=1200,namespace=504000000,
         workers=1,threads=1,owned=['results/marathon29_rising_onset_20261030/',
         'notes/MARATHON29_RISING_ONSET_20261030.md','notes/pending/step504_IDEAS_ROWS.md']))
