print('STEP834_SUPERVISOR_ENTRY', flush=True)
import faulthandler
faulthandler.enable()
import os,sys,signal,time,subprocess,resource,json
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
G=D/'generated'
G.mkdir(exist_ok=True)
for name in ('tmp','cache'):
    (G/name).mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/prefix_acceptance_normalizer_20261101/boot754.py'
START=datetime(2026,11,1,14,36,36,tzinfo=timezone.utc).timestamp()
mode=sys.argv[1]
if time.time()>START+9000 and mode not in ('compare',):
    raise SystemExit('SCIENCE_CUTOFF')
runtime=D/'RUNTIME.jsonl'
past=[json.loads(x) for x in runtime.read_text().splitlines()] if runtime.exists() else []
spent=sum(r['measured_inclusive_cpu'] for r in past)
if 200+spent+2*(len(past)+1)>=600:
    raise SystemExit('INCLUSIVE_CPU_STOP')
child=None
def forward(sig,frame):
    if child is not None and child.poll() is None:
        child.send_signal(sig)
signal.signal(signal.SIGINT,forward)
signal.signal(signal.SIGTERM,forward)
before=resource.getrusage(resource.RUSAGE_CHILDREN)
own=time.process_time()
wall=time.monotonic()
cmd=[PY,'-I','-S','-B',BOOT,str(D/'worker.py'),'probe' if mode=='preflight' else mode]
attempt=0
records=[]
while True:
    log=G/(mode+f'.attempt{attempt}.log')
    start=time.monotonic()
    hb=G/'heartbeat.json'
    if hb.exists():
        hb.unlink()
    with log.open('wb') as output:
        child=subprocess.Popen(cmd,stdout=output,stderr=subprocess.STDOUT,env=os.environ.copy())
        if mode=='preflight':
            # Only this newly created child handle can be signalled. Sleep is
            # bounded and not busy-waiting; handler path is the actual forwarder.
            try:
                child.wait(timeout=0.5)
            except subprocess.TimeoutExpired:
                pass
            if 'OWN_PROBE_READY' not in log.read_text():
                child.terminate()
                child.wait(timeout=10)
                raise RuntimeError('probe not ready; own child collected')
            forward(signal.SIGINT,None)
            rc=child.wait(timeout=10)
            assert rc==130 and 'OWN_PROBE_INTERRUPT_COLLECTABLE' in log.read_text()
            records.append(dict(attempt=attempt,pid=child.pid,returncode=rc,collected=True,interruption_forwarded=True))
            break
        stall=False
        while True:
            try:
                rc=child.wait(timeout=30)
                break
            except subprocess.TimeoutExpired:
                data=json.loads(hb.read_text()) if hb.exists() else {'cpu':0}
                elapsed=time.monotonic()-start
                if elapsed>=90 and data['cpu']<1:
                    stall=True
                if elapsed>120 or stall:
                    forward(signal.SIGINT,None)
                    try:
                        rc=child.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        rc=child.wait(timeout=10)
                    break
        records.append(dict(attempt=attempt,pid=child.pid,returncode=rc,collected=True,startup_stall=stall))
    if stall and attempt<2:
        attempt+=1
        continue
    break
after=resource.getrusage(resource.RUSAGE_CHILDREN)
cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime+time.process_time()-own
record=dict(utc=datetime.now(timezone.utc).isoformat(),stage=mode,measured_inclusive_cpu=cpu,
            wall_seconds=time.monotonic()-wall,handles=records,
            conservative_inclusive_cpu=200+spent+cpu+2*(sum(len(r['handles']) for r in past)+len(records)))
with runtime.open('a') as f:
    f.write(json.dumps(record,sort_keys=True)+'\n')
print(json.dumps(record,sort_keys=True),flush=True)
if mode=='preflight':
    raise SystemExit(0)
if rc!=0:
    raise SystemExit(rc or 1)
if record['conservative_inclusive_cpu']>600:
    raise SystemExit('INCLUSIVE_CPU_EXCEEDED')
if mode=='pilot':
    total=spent+cpu
    forecast=2*(200+total+2*cpu+20+2*3)
    result=dict(factor=2,forecast_cpu=forecast,cap_cpu=600,pass_budget=forecast<600,
                measured_so_far=total,pilot_cpu=cpu,remaining_launches=3)
    (D/'BUDGET_GATE.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result),flush=True)
    if not result['pass_budget']:
        raise SystemExit('PILOT_TOO_SLOW')
