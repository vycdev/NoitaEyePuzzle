"""Step 256: local clocks, sealed receipts and explicit input policy."""
import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
           'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_v] = '1'
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
GEN = OUT / 'generated'
START = dt.datetime.fromisoformat('2026-10-29T20:00:51+00:00')
LIMIT = 12600
OPEN = (24,24,24,5,9,5,20,20,20)
LENGTHS = (98,102,117,101,136,123,118,119,113)
BINS = ((1,4),(5,8),(9,16),(17,32),(33,64))
LANE8 = Path('/Users/vycdev/code/NoitaEyePuzzle-lane8')
SAVED = LANE8 / 'results/tb3_fresh_onset_baseline_20261029'

def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    elapsed = (now - START).total_seconds()
    z = dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,
             monotonic=time.monotonic(),remaining_seconds=LIMIT-elapsed,
             basis='UTC elapsed conservatively charged; owner says Mac never sleeps')
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    assert elapsed < LIMIT, '3.5 hour measured-awake limit'
    return elapsed

def dump(name, value):
    p = OUT/name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')

def pin(path):
    p = Path(path).resolve()
    s = str(p)
    assert '/scratch/' not in s and '/data/derived/' not in s
    assert not any(t in s for t in ('source_agreement_inversion_20261029',))
    b = p.read_bytes()
    return dict(path=s,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def seal(name, paths, **extra):
    z = dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
             pins=[pin(p) for p in paths],**extra)
    dump(name,z)
    return z

if __name__ == '__main__':
    clock(' '.join(sys.argv[1:]))
