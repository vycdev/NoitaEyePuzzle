"""Step 736 owned utilities. All computational consumers run serially."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib,json,hashlib,datetime,time,subprocess
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
OLD=ROOT/'results/wf_public_geometry_exhaustive_20261030'
START=datetime.datetime.fromisoformat('2026-10-30T15:06:53+00:00').timestamp()
PY='/Users/vycdev/eyeloop/venv/bin/python'
def read(p):return json.loads(pathlib.Path(p).read_text())
def save(p,v):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def clock(stage,reserve=1200):
    t=time.time();z={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':t-START,'remaining_seconds':START+10800-t}
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    if z['remaining_seconds']<reserve:raise TimeoutError('hard limit delivery reserve')
    return z
def env():
    e=os.environ.copy();e.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='736000000',PYTHONPYCACHEPREFIX=str(G/'cache'))
    return e
def seal(paths,dest):
    z={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[{'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in paths if p.exists()]}
    save(dest,z);return z
def checkseal(dest):
    for x in read(dest)['files']:assert sha(D/x['path'])==x['sha256']
