"""Step158: bounded synthetic-only research, one numerical worker."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
            'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[key]='1'
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path
sys.dont_write_bytecode=True
SOURCE=Path(__file__).resolve().parent
ROOT=SOURCE.parents[1]
OUT=Path(os.environ.get('LPI158_OUTPUT_DIR',str(SOURCE))).resolve()
assert OUT.is_relative_to(ROOT),'all outputs must remain repository-local'
OUT.mkdir(parents=True,exist_ok=True)
GEN=OUT/'generated'
START=dt.datetime.fromisoformat(os.environ.get('LPI158_START_UTC','2026-10-29T15:07:09+00:00'))
CAP=12600
for sub in ('tmp','cache'):(GEN/sub).mkdir(parents=True,exist_ok=True)
os.environ['TMPDIR']=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
def save(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc)
    elapsed=(now-START).total_seconds()
    result=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,
                remaining_seconds=CAP-elapsed,basis='UTC elapsed charged as awake; owner says Mac never sleeps')
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
    print(json.dumps(result),flush=True)
    assert elapsed<CAP,'3.5 hour cap'
    return result
def pin(path):
    path=Path(path);b=path.read_bytes()
    return dict(path=str(path),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
