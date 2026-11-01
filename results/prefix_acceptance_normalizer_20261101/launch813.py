"""Serial own-handle runner. All children are waited; no process lookup."""
import os,sys,time,signal,faulthandler,subprocess,resource,json,selectors
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0);faulthandler.enable();print('ENTRY813 controller',flush=True)
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
def cpu(who):
    r=resource.getrusage(who);return r.ru_utime+r.ru_stime
start=time.monotonic();stamp=datetime.now(timezone.utc).isoformat();prior=cpu(resource.RUSAGE_CHILDREN)
env=os.environ.copy()
env.update({k:'1' for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS')})
env.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONDONTWRITEBYTECODE='1')
tag=sys.argv[1];interruption=None;entered=False;timeout=False
args=[PY,'-I','-S','-B',str(D/'boot754.py'),str(D/sys.argv[2]),*sys.argv[3:]]
p=subprocess.Popen(args,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
def forward(sig,frame):
    if p.poll() is None:p.send_signal(sig)
signal.signal(signal.SIGINT,forward);signal.signal(signal.SIGTERM,forward)
sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ)
deadline=start+240;raised=False
while sel.get_map():
    now=time.monotonic()
    if now>deadline or (not entered and now>start+90):timeout=True;break
    for key,event in sel.select(timeout=min(5,max(.01,deadline-now))):
        b=os.read(key.fileobj.fileno(),65536)
        if not b:sel.unregister(key.fileobj);continue
        if b'ENTRY813' in b:entered=True
        sys.stdout.buffer.write(b);sys.stdout.buffer.flush()
        if tag=='interrupt' and b'READY813' in b and not raised:
            signal.raise_signal(signal.SIGINT);raised=True
if timeout:
    p.send_signal(signal.SIGINT)
    try:code=p.wait(timeout=10)
    except subprocess.TimeoutExpired:p.kill();code=p.wait()
    code=124
else:code=p.wait(timeout=10)
sel.close();p.stdout.close()
if tag=='interrupt':
    interruption={'signal':'SIGINT','forwarded':raised,'child_returncode':code,'collected':True}
    assert raised and code==23
    code=0
receipt={'stage':tag,'start_utc':stamp,'end_utc':datetime.now(timezone.utc).isoformat(),
         'wall_seconds':time.monotonic()-start,'self_cpu_seconds':cpu(resource.RUSAGE_SELF),
         'child_cpu_seconds':cpu(resource.RUSAGE_CHILDREN)-prior,'returncode':code,
         'own_children_collected':True,'entry_marker_received':entered,'timeout':timeout,
         'startup_stall':bool(timeout and not entered and cpu(resource.RUSAGE_CHILDREN)-prior<1),
         'startup_relaunches':0,'interruption':interruption}
receipt['inclusive_cpu_seconds']=receipt['self_cpu_seconds']+receipt['child_cpu_seconds']
with (D/'RUNTIME.jsonl').open('a') as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
print(json.dumps(receipt),flush=True)
raise SystemExit(code)
