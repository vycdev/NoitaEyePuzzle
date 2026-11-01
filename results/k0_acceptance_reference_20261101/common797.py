print('797_COMMON_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,json,hashlib,time,datetime,signal,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
sys.path.insert(0,str(D))
for p in (G,G/'tmp',G/'cache'):p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='797000000')
START=datetime.datetime(2026,11,1,5,5,50,tzinfo=datetime.timezone.utc).timestamp()
CHILDREN=[]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def heartbeat(*_):
    p=os.environ.get('HEARTBEAT_PATH')
    if p:Path(p).write_text(str(time.process_time()))
def checkpoint(stage,**kw):
    heartbeat();r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_awake_s=time.time()-START,own_cpu_s=time.process_time(),**kw)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canonical(r)+'\n')
    print('797_CHECKPOINT',canonical(r),flush=True);return r
def noalarm():signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,signal.SIG_DFL)
def collect_all(sig=signal.SIGTERM):
    for p in CHILDREN:
        if p.poll() is None:
            p.send_signal(sig)
            try:p.wait(timeout=3)
            except subprocess.TimeoutExpired:p.kill();p.wait(timeout=3)
        assert p.poll() is not None
def interrupted(sig,_):
    collect_all(sig);checkpoint('interrupted',signal=sig,children_collected=True);raise SystemExit(128+sig)
for s in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):signal.signal(s,interrupted)
signal.signal(signal.SIGALRM,heartbeat);signal.setitimer(signal.ITIMER_REAL,1,1);heartbeat()
def child(args,stdin=None,timeout=60):
    p=subprocess.Popen(list(map(str,args)),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,preexec_fn=noalarm);CHILDREN.append(p)
    try:o,e=p.communicate(stdin,timeout=timeout)
    except BaseException:collect_all();raise
    assert p.returncode==0,(p.returncode,o,e)
    return o,e
def node(script,args=(),stdin=None,timeout=60):return child(['node','--single-threaded','--v8-pool-size=1',script,*args],stdin,timeout)
def entry(stage):
    checkpoint(stage+'_before')
    assert time.time()-START<9300,'DELIVERY_RESERVE'
def seal_controls():
    assert read(D/'RUNTIME.json')['passed'] and read(D/'CONTROLS.json')['passed']
    files=['SPEC.md','OBSERVER_PIN.json','observer797.py','kernel797.py','pipeline797.py','validator797.py','consumer797.cjs','controls797.py','RUNTIME.json','CONTROLS.json']
    write(D/'CONTROL_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),hashes={p:sha(D/p) for p in files},before_enumeration=True))
def require_controls():
    r=read(D/'CONTROL_SEAL.json')
    for p,h in r['hashes'].items():assert sha(D/p)==h,('CONTROL_CHANGED',p)
    assert not (D/'FAILED_CONTROL.json').exists()
