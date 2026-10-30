"""Step554: canonical receipts, serial environment and conservative awake clock."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import datetime as dt, hashlib, json, pathlib, time
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
START=dt.datetime.fromisoformat('2026-10-30T07:03:01+00:00')
CAP=10800
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def save(name,x):
    (D/name).write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def pin(p):
    p=pathlib.Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
    z=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canonical(z)+'\n')
    print(canonical(z),flush=True)
    if used>CAP-120:raise TimeoutError(stage)
    return CAP-used
def env():
    z=os.environ.copy();z.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='554000000')
    return z
