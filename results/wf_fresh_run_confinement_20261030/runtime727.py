import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib,json,time,datetime,subprocess,hashlib
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';START=datetime.datetime.fromisoformat(os.environ.get('WF727_REPLAY_START_UTC','2026-10-30T13:57:22+00:00'));END=START.timestamp()+14400;A=json.loads((D/'ALLOCATION.json').read_text())
os.environ.update(EDIT_NAMESPACE='727000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(p):
 with p.open() as f:return [json.loads(x) for x in f if x.strip()]
def clock(stage,reserve=True):
 now=datetime.datetime.now(datetime.timezone.utc);r=END-now.timestamp();q=dict(stage=stage,utc=now.isoformat(),elapsed=now.timestamp()-START.timestamp(),remaining=r,monotonic=time.monotonic());print(json.dumps(q),flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 if reserve and r<1500:raise TimeoutError('delivery reserve')
 return r
def run(jobs,p):
 assert not p.exists();inp=p.with_suffix('.jobs.json');save(inp,jobs);t=time.monotonic()
 with p.with_suffix('.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker727.cjs'),str(inp),str(p),str(END-1500)],stdout=log,stderr=log,check=True,timeout=max(1,END-time.time()-1500))
 return time.monotonic()-t
