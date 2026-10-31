print('783_BASE_ENTRY', flush=True)
import faulthandler; faulthandler.enable()
import os, sys, json, hashlib, pathlib, datetime, time, signal
D = pathlib.Path(__file__).resolve().parent
ROOT = D.parents[1]
G = D / 'generated'
START = datetime.datetime.fromisoformat(os.environ.get('SPELL783_START_UTC','2026-10-31T22:01:38+00:00'))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), EDIT_NAMESPACE='783000000')
def beat(*args):
    if os.getenv('CPU783_PATH'):
        pathlib.Path(os.environ['CPU783_PATH']).write_text(str(time.process_time()))
signal.signal(signal.SIGALRM, beat)
signal.setitimer(signal.ITIMER_REAL, 5, 5)
beat()
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):
    h=hashlib.sha256()
    with pathlib.Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576), b''): h.update(b)
    return h.hexdigest()
def read(p): return json.loads(pathlib.Path(p).read_text())
def save(n, x, folder=D):
    p=folder/n; p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def rows(p):
    with pathlib.Path(p).open() as f:
        for s in f: yield json.loads(s)
def clock(stage, delivery=False, **kw):
    beat(); now=datetime.datetime.now(datetime.timezone.utc)
    x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(x)+'\n')
    print(canon(x),flush=True)
    assert x['charged_awake_seconds'] < 14400-(0 if delivery else 1500)
    return x
def checkpoint(stage, **kw): save(stage.upper()+'_CHECKPOINT.json', dict(clock=clock(stage+'_after',delivery=stage.startswith(('validation','delivery'))),**kw))
