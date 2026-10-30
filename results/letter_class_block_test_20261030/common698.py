"""One-worker, repository-local controls for the owner-authorized step 698."""
import os
for _n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_n]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib, json, hashlib, datetime, time, subprocess
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[1]; G=P/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-30T12:08:37+00:00').timestamp()
DEADLINE=START+10800
os.environ.update(TMPDIR=str(G),XDG_CACHE_HOME=str(G),PIP_CACHE_DIR=str(G/'pip'),NOITA_DATA_ROOT=str(G/'public_data'),EDIT_NAMESPACE='698000000')
PY='/Users/vycdev/eyeloop/venv/bin/python'
def save(path,value):
    path=pathlib.Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def clock(stage,delivery=False):
    now=time.time(); r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=now-START,remaining_seconds=DEADLINE-now)
    with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
    print(json.dumps(r),flush=True)
    if now>DEADLINE-(0 if delivery else 1200):raise TimeoutError(stage)
    return r
def node(*args,**kw):
    return subprocess.run(['node','--single-threaded','--v8-pool-size=1',*map(str,args)],check=True,env=os.environ.copy(),**kw)
def seal(name,paths):save(P/name,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={str(pathlib.Path(p).relative_to(ROOT)):sha(p) for p in paths}))
