"""One-worker task-local runtime and exact-path receipts."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import datetime as dt,hashlib,json,time
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'
for sub in ('tmp','cache','cache/clang'):(GEN/sub).mkdir(parents=True,exist_ok=True)
os.environ['TMPDIR']=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
os.environ['CLANG_MODULE_CACHE_PATH']=str(GEN/'cache/clang')
START=dt.datetime.fromisoformat('2026-10-30T00:37:50+00:00')
def save(name,x): (OUT/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def rows(p):return [json.loads(l) for l in Path(p).read_text().splitlines() if l]
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p)
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
 q=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=14400-used)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(json.dumps(q),flush=True);assert used<14400
 return used
