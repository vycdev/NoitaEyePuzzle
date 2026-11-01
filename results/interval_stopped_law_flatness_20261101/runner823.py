print('RUNNER_ENTRY823',flush=True)
import faulthandler,signal,sys,os,time,json,subprocess,resource
faulthandler.enable();signal.alarm(0)
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import common823 as C
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=str(HERE.parents[0]/'prefix_acceptance_normalizer_20261101/boot754.py')
mode=sys.argv[1];ledger=HERE/'RUNTIME.json'
records=json.loads(ledger.read_text()) if ledger.exists() else []
start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN);self_start=time.process_time()
child=None
def forward(sig,frame):
    if child is not None and child.poll() is None:child.send_signal(sig)
signal.signal(signal.SIGTERM,forward);signal.signal(signal.SIGINT,forward)
prior=sum(r['child_cpu']+r['supervisor_cpu'] for r in records)+30
if prior>=480 and mode not in ('rehearsal',):raise RuntimeError('CPU_RESERVE_STOP')
if mode in ('A','B','compare'):
    pilot=json.loads((HERE/'PILOT.json').read_text())
    if prior+pilot['remaining_factor2_cpu_forecast']>=600:raise RuntimeError('PILOT_TOO_SLOW')
if mode=='pilot':
    controls=json.loads((HERE/'CONTROLS.json').read_text())
    if len(controls)!=20:raise RuntimeError('INSTRUMENT_WEAK')
cmd=[PY,'-I','-S','-B',BOOT,str(HERE/'worker823.py'),'hold' if mode=='rehearsal' else mode]
env=dict(os.environ);env.update(TMPDIR=str(HERE/'generated/tmp'),XDG_CACHE_HOME=str(HERE/'generated/cache'))
child=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
if mode=='rehearsal':
    first=child.stdout.readline();ready=child.stdout.readline()
    if 'ENTRY823' not in first or 'READY823' not in ready:raise RuntimeError('rehearsal entry')
    forward(signal.SIGTERM,None)
    out,err=child.communicate(timeout=10);out=first+ready+out
else:
    try:out,err=child.communicate(timeout=90)
    except subprocess.TimeoutExpired:
        child.terminate();out,err=child.communicate(timeout=10)
        err+='\nTIME_GUARD: collected own handle; no automatic replacement'
after=resource.getrusage(resource.RUSAGE_CHILDREN)
cpu=(after.ru_utime-before.ru_utime)+(after.ru_stime-before.ru_stime)
record={'mode':mode,'utc':C.utc(),'wall':time.monotonic()-start,'child_cpu':cpu,'supervisor_cpu':time.process_time()-self_start,
        'returncode':child.returncode,'collected':True,'stdout':out[-3000:],'stderr':err[-3000:],'startup_stall':cpu<1 and time.monotonic()-start>=90}
metric=HERE/(mode.upper()+'_METRICS.json')
record['states']=json.loads(metric.read_text())['states'] if metric.exists() else 0
records.append(record);C.save(ledger,records)
print(C.dump(record),flush=True)
if sum(r['states'] for r in records)>100000:raise RuntimeError('GLOBAL_STATE_CAP_UNKNOWN')
if mode=='rehearsal':
    if child.returncode!=-signal.SIGTERM:raise RuntimeError('rehearsal collection failure')
elif child.returncode:raise SystemExit(child.returncode)
