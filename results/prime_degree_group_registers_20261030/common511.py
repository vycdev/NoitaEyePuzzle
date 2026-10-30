"""Step511 local clock, pins and single-worker environment."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
import datetime as dt, hashlib, json, pathlib, time
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]
GEN=D/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-10-30T05:20:02+00:00')
CAP=14400
def save(name,x):
    p=D/name
    p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=pathlib.Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
    q=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    if used>=CAP-120:raise TimeoutError(stage)
    return CAP-used
def env():
    z=os.environ.copy();z.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='511000000')
    return z
def priority():
    try:os.nice(10);return 'own process nice+10'
    except OSError as e:return str(e)
