exec("import signal,faulthandler; signal.alarm(0); faulthandler.enable(); print('ENTRY821 controller',flush=True)")
import os,sys,time,subprocess,resource,json,selectors
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=D.parent/'prefix_acceptance_normalizer_20261101/boot754.py'
for directory in ('generated/tmp','generated/cache'):(D/directory).mkdir(parents=True,exist_ok=True)
def cpu(who):
    r=resource.getrusage(who);return r.ru_utime+r.ru_stime
tag=sys.argv[1];start=time.monotonic();stamp=datetime.now(timezone.utc).isoformat();prior=cpu(resource.RUSAGE_CHILDREN)
env=os.environ.copy();env.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):env[k]='1'
prior_charge=120
if (D/'RUNTIME.jsonl').exists():prior_charge+=sum(json.loads(s)['inclusive_cpu_seconds']+2 for s in (D/'RUNTIME.jsonl').read_text().splitlines())
if prior_charge>=500:raise SystemExit('BUDGET_STOP before child')
script='probe821.py' if tag=='interrupt' else ('deliver821.py' if tag.startswith('delivery') else 'run821.py')
args=[PY,'-I','-S','-B',str(BOOT),str(D/script),*sys.argv[2:]]
p=subprocess.Popen(args,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
forwarded=False
def forward(sig,frame):
    global forwarded
    if p.poll() is None:p.send_signal(sig);forwarded=True
signal.signal(signal.SIGINT,forward);signal.signal(signal.SIGTERM,forward)
sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ)
entered=False;timeout=False;raised=False;deadline=start+300
log=(D/'generated'/(tag+'.log')).open('ab')
try:
    while sel.get_map():
        now=time.monotonic()
        if now>deadline or (not entered and now>start+90):timeout=True;break
        for key,event in sel.select(timeout=min(5,max(.01,deadline-now))):
            b=os.read(key.fileobj.fileno(),65536)
            if not b:sel.unregister(key.fileobj);continue
            log.write(b);log.flush()
            if b'ENTRY821 worker' in b or b'ENTRY821 probe' in b or b'ENTRY821 delivery' in b:entered=True
            sys.stdout.buffer.write(b);sys.stdout.buffer.flush()
            if tag=='interrupt' and b'READY821' in b and not raised:signal.raise_signal(signal.SIGTERM);raised=True
finally:
    if timeout and p.poll() is None:p.send_signal(signal.SIGINT)
    try:code=p.wait(timeout=10)
    except subprocess.TimeoutExpired:p.kill();code=p.wait()
    sel.close();p.stdout.close();log.close()
if timeout:code=124
interruption=None
if tag=='interrupt':
    interruption={'signal':'SIGTERM','forwarded':forwarded,'returncode':code,'collected':True}
    assert raised and forwarded and code==23
    code=0
receipt={'stage':tag,'start_utc':stamp,'end_utc':datetime.now(timezone.utc).isoformat(),'wall_seconds':time.monotonic()-start,
         'self_cpu_seconds':cpu(resource.RUSAGE_SELF),'child_cpu_seconds':cpu(resource.RUSAGE_CHILDREN)-prior,
         'returncode':code,'own_children_collected':True,'entry_marker_received':entered,'timeout':timeout,
         'startup_stall':bool(timeout and not entered and cpu(resource.RUSAGE_CHILDREN)-prior<1),'startup_relaunches':0,'interruption':interruption}
receipt['inclusive_cpu_seconds']=receipt['self_cpu_seconds']+receipt['child_cpu_seconds']
with (D/'RUNTIME.jsonl').open('a') as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
print(json.dumps(receipt),flush=True)
raise SystemExit(code)
