print('STEP836_SUPERVISOR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,signal,time,json,subprocess,resource
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
G=D/'generated'
for n in ('tmp','cache'):
    (G/n).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'),PYTHONPYCACHEPREFIX=str(G/'cache'))
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[n]='1'
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT='/Users/vycdev/code/NoitaEyePuzzle/results/prefix_acceptance_normalizer_20261101/boot754.py'
START=datetime(2026,11,1,15,35,43,tzinfo=timezone.utc).timestamp()
mode=sys.argv[1]
stage_before=datetime.now(timezone.utc).isoformat()
if time.time()>START+(10800 if mode=='compare' else 9000):
    raise SystemExit('TIME_STOP')
runtime=D/'RUNTIME.jsonl'
past=[json.loads(v) for v in runtime.read_text().splitlines()] if runtime.exists() else []
spent=sum(r['measured_inclusive_cpu'] for r in past)
handles=sum(len(r['handles']) for r in past)
if 200+spent+2*(handles+1)+2>=600:
    raise SystemExit('CPU_STOP')
child=None
def forward(sig,frame):
    if child is not None and child.poll() is None:
        child.send_signal(sig)
signal.signal(signal.SIGINT,forward)
signal.signal(signal.SIGTERM,forward)
before=resource.getrusage(resource.RUSAGE_CHILDREN)
own=time.process_time()
wall=time.monotonic()
if mode=='preflight':
    sys.path.insert(0,str(D))
    import science
    pre=science.arithmetic_precheck()
    # Two independent closed forms only; no scientific outcomes yet.
    (D/'PRECHECK.json').write_text(json.dumps(pre,sort_keys=True,indent=2)+'\n')
    print(json.dumps(pre),flush=True)
records=[]
for attempt in range(3):
    log=G/(mode+f'.attempt{attempt}.log')
    hb=G/'heartbeat.json'
    if hb.exists():
        hb.unlink()
    start=time.monotonic()
    cmd=[PY,'-I','-S','-B',BOOT,str(D/'worker.py'),'probe' if mode=='preflight' else mode]
    with log.open('wb') as output:
        child=subprocess.Popen(cmd,stdout=output,stderr=subprocess.STDOUT,env=os.environ.copy())
        if mode=='preflight':
            try:
                child.wait(timeout=.5)
            except subprocess.TimeoutExpired:
                pass
            if 'OWN_PROBE_READY' not in log.read_text():
                child.terminate()
                child.wait(timeout=10)
                raise RuntimeError('PROBE_START_FAILED_OWN_HANDLE_COLLECTED')
            # Exercise the installed forwarding signal handler, not a mock.
            os.kill(os.getpid(),signal.SIGINT)
            rc=child.wait(timeout=10)
            assert rc==130 and 'OWN_PROBE_INTERRUPT_COLLECTABLE' in log.read_text()
            records.append({'attempt':attempt,'pid':child.pid,'returncode':rc,'collected':True,'probe':True})
            break
        stalled=False
        while True:
            try:
                rc=child.wait(timeout=30)
                break
            except subprocess.TimeoutExpired:
                heart=json.loads(hb.read_text()) if hb.exists() else {'cpu':0}
                elapsed=time.monotonic()-start
                stalled=elapsed>=90 and heart['cpu']<1
                if stalled or elapsed>120 or time.time()>START+9000 or 200+spent+heart['cpu']+2*(handles+attempt+1)+2>=590:
                    forward(signal.SIGINT,None)
                    try:
                        rc=child.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        rc=child.wait(timeout=10)
                    break
        records.append({'attempt':attempt,'pid':child.pid,'returncode':rc,
                        'collected':True,'startup_stall':stalled})
    # Never replace an uncollected handle. Relaunch cannot expand frozen rows.
    if stalled and attempt<2 and not any((G/x).exists() for x in ('controls_A','pilot_A','main_A','rebuild_B')):
        continue
    break
after=resource.getrusage(resource.RUSAGE_CHILDREN)
cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime+time.process_time()-own
record={'before_utc':stage_before,
        'after_utc':datetime.now(timezone.utc).isoformat(),'mode':mode,
        'measured_inclusive_cpu':cpu,'wall_seconds':time.monotonic()-wall,'handles':records,
        'conservative_cpu':200+spent+cpu+2*(handles+len(records))+2}
with runtime.open('a') as f:
    f.write(json.dumps(record,sort_keys=True)+'\n')
print(json.dumps(record),flush=True)
if mode!='preflight' and rc!=0:
    raise SystemExit(rc or 1)
if mode=='pilot':
    forecast=2*(200+spent+cpu+cpu+20+2*3+2)
    gate={'factor':2,'forecast_cpu':forecast,'cap':600,'pass_budget':forecast<600,
          'measured_so_far':spent+cpu,'pilot_cpu':cpu}
    (D/'BUDGET_GATE.json').write_text(json.dumps(gate,sort_keys=True,indent=2)+'\n')
    print(json.dumps(gate),flush=True)
    if not gate['pass_budget']:
        raise SystemExit('PILOT_TOO_SLOW')
if record['conservative_cpu']>=600:
    raise SystemExit('CPU_STOP')
