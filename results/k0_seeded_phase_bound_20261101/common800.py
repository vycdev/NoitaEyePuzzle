print('800_COMMON_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,json,hashlib,time,datetime,signal,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
sys.path.insert(0,str(D))
for p in (G,G/'tmp',G/'cache'):p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='800000000')
START=datetime.datetime(2026,11,1,5,41,41,tzinfo=datetime.timezone.utc).timestamp()
CHILDREN=[]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def heartbeat(*_):
    p=os.environ.get('HEARTBEAT_PATH')
    if p:Path(p).write_text(str(time.process_time()))
def checkpoint(stage,**kw):
    heartbeat();r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_awake_s=time.time()-START,own_cpu_s=time.process_time(),**kw)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canonical(r)+'\n')
    print('800_CHECKPOINT',canonical(r),flush=True);return r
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
def entry(stage,reserve=True):
    checkpoint(stage+'_before')
    assert time.time()-START<(9000 if reserve else 10800),'TIME_LIMIT'
def seal():
    files=['SPEC.md','THEORY.md','literal800.py','NATIVE_SEMANTICS.cjs','symbolic800.py','consumer800.py','validator800.py','controls800.py','RUNTIME.json','CONTROLS.json']
    write(D/'CONTROL_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),hashes={p:sha(D/p) for p in files},before_enumeration=True))
def require_controls():
    r=read(D/'CONTROL_SEAL.json')
    for p,h in r['hashes'].items():assert sha(D/p)==h,('CONTROL_CHANGED',p)
    assert read(D/'CONTROLS.json')['passed'] and read(D/'RUNTIME.json')['passed']
    assert not (D/'FAILED_CONTROL.json').exists()
