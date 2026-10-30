import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib,json,datetime,time,hashlib
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[1]; G=P/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-30T10:41:25+00:00').timestamp()
DEADLINE=START+10800
os.environ.update(TMPDIR=str(G),XDG_CACHE_HOME=str(G),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='662000000')
def save(path,obj):
    path=pathlib.Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False):
    now=time.time();r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=now-START,remaining_seconds=DEADLINE-now)
    with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
    print(json.dumps(r),flush=True)
    if now>=DEADLINE-(0 if delivery else 1200):raise TimeoutError(stage)
    return r
def sha(path):return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
def seal(name,paths):save(P/name,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={str(p.relative_to(ROOT)):sha(p) for p in paths}))
