print('794_COMMON_ENTRY', flush=True)
import faulthandler
faulthandler.enable()
import os, sys
from pathlib import Path
D = Path(__file__).resolve().parent
ROOT = D.parents[1]
G = D / 'generated'
for p in (G, G/'tmp', G/'cache'):
    p.mkdir(parents=True, exist_ok=True)
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
             'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'),
                 PYTHONDONTWRITEBYTECODE='1', EDIT_NAMESPACE='794000000')
sys.path.insert(0, str(D))
import json, hashlib, datetime, time, signal, subprocess
START = datetime.datetime(2026,11,1,4,20,6,tzinfo=datetime.timezone.utc).timestamp()
CHILDREN = []
def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',',':'), allow_nan=False)
def read(p):
    return json.loads(Path(p).read_text())
def write(p, x):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):
            h.update(b)
    return h.hexdigest()
def heartbeat(*args):
    p = os.environ.get('HEARTBEAT_PATH')
    if p:
        Path(p).write_text(str(time.process_time()))
def checkpoint(stage, **kw):
    heartbeat()
    v = dict(stage=stage, utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             elapsed_awake_s=time.time()-START, own_cpu_s=time.process_time(), **kw)
    with (D/'CLOCK.jsonl').open('a') as f:
        f.write(canonical(v)+'\n')
    print('794_CHECKPOINT', canonical(v), flush=True)
    return v
def noalarm():
    signal.setitimer(signal.ITIMER_REAL,0)
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
def collect_all(sig=signal.SIGTERM):
    for p in CHILDREN:
        if p.poll() is None:
            p.send_signal(sig)
            try:
                p.wait(timeout=3)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait(timeout=3)
        assert p.poll() is not None, 'OWN_CHILD_NOT_COLLECTED'
def oninterrupt(sig, frame):
    collect_all(sig)
    checkpoint('interrupted', signal=sig, own_children_collected=True)
    raise SystemExit(128+sig)
for s in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):
    signal.signal(s,oninterrupt)
signal.signal(signal.SIGALRM,heartbeat)
signal.setitimer(signal.ITIMER_REAL,1,1)
heartbeat()
def run_child(args, timeout=60, stdin=None):
    p = subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE,text=True,preexec_fn=noalarm)
    CHILDREN.append(p)
    try:
        out,err = p.communicate(stdin,timeout=timeout)
    except BaseException:
        collect_all()
        raise
    assert p.returncode is not None
    if p.returncode:
        raise RuntimeError(dict(args=args,returncode=p.returncode,stdout=out,stderr=err))
    return out,err
def node(script, args=(), stdin=None, timeout=60):
    return run_child(['node','--single-threaded','--v8-pool-size=1',str(script),*map(str,args)],timeout,stdin)
