"""Serial own-handle runner, inclusive CPU receipts, no process lookup."""
import os,sys,time,signal,faulthandler,subprocess,resource,json,selectors
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0);faulthandler.enable()
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
print('ENTRY812 controller',flush=True)
start=time.monotonic();utc=datetime.now(timezone.utc).isoformat()
def usage(who):
    r=resource.getrusage(who);return r.ru_utime+r.ru_stime
base=usage(resource.RUSAGE_CHILDREN)
env=os.environ.copy()
env.update({k:'1' for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS')})
env.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONDONTWRITEBYTECODE='1')
tag=sys.argv[1]
def child(args,pipe=False):
    return subprocess.Popen([PY,'-I','-S','-B',str(D/'boot754.py'),*args],env=env,
                            stdout=subprocess.PIPE if pipe else None,stderr=subprocess.STDOUT if pipe else None)
interruption=None
if tag=='interrupt':
    ready=D/'generated/interrupt_ready'
    if ready.exists():ready.unlink()
    p=child([str(D/'runtime_probe812.py'),'wait'])
    deadline=time.monotonic()+20
    while not ready.exists() and p.poll() is None and time.monotonic()<deadline:time.sleep(.05)
    assert ready.exists(),'probe did not enter'
    # Forward SIGINT through an own controller handler, then collect exact handle.
    def forward(sig,frame):p.send_signal(sig)
    signal.signal(signal.SIGINT,forward)
    signal.raise_signal(signal.SIGINT)
    code=p.wait(timeout=20)
    signal.signal(signal.SIGINT,signal.default_int_handler)
    assert code==23 and (D/'generated/interrupt_collected').exists()
    interruption={'forwarded':'SIGINT','child_returncode':code,'collected':True}
    code=0
else:
    p=child([str(D/sys.argv[2]),*sys.argv[3:]],pipe=True)
    def forward(sig,frame):
        if p.poll() is None:p.send_signal(sig)
    signal.signal(signal.SIGINT,forward);signal.signal(signal.SIGTERM,forward)
    selector=selectors.DefaultSelector();selector.register(p.stdout,selectors.EVENT_READ)
    entered=False;deadline=time.monotonic()+180;startup_deadline=time.monotonic()+90
    stalled=False;timed_out=False
    while selector.get_map():
        now=time.monotonic()
        if now>=deadline or (not entered and now>=startup_deadline):
            stalled=not entered;timed_out=True;break
        for sel,events in selector.select(timeout=min(10,max(.01,deadline-now))):
            chunk=os.read(sel.fileobj.fileno(),65536)
            if not chunk:selector.unregister(sel.fileobj);continue
            if b'ENTRY812' in chunk:entered=True
            sys.stdout.buffer.write(chunk);sys.stdout.buffer.flush()
    if timed_out:
        p.send_signal(signal.SIGINT)
        try:code=p.wait(timeout=10)
        except subprocess.TimeoutExpired:p.kill();code=p.wait()
        code=124
    else:code=p.wait(timeout=20)
    selector.close();p.stdout.close()
receipt={'stage':tag,'start_utc':utc,'end_utc':datetime.now(timezone.utc).isoformat(),
         'elapsed_seconds':time.monotonic()-start,'self_cpu_seconds':usage(resource.RUSAGE_SELF),
         'child_cpu_seconds':usage(resource.RUSAGE_CHILDREN)-base,'returncode':code,
         'own_children_collected':True,'relaunches':0,'interruption':interruption}
if tag!='interrupt':
    receipt.update(entry_marker_received=entered,timeout=timed_out,
                   startup_stall=bool(stalled and receipt['child_cpu_seconds']<1),
                   startup_stall_rule='<1 inclusive child CPU second after 90 wall seconds; at most 2 collected relaunches (none automatic)')
receipt['inclusive_cpu_seconds']=receipt['self_cpu_seconds']+receipt['child_cpu_seconds']
with (D/'RUNTIME.jsonl').open('a') as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
print(json.dumps(receipt),flush=True)
raise SystemExit(code)
