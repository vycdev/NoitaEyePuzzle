import sys; print('811_SUPERVISOR_ENTRY', flush=True); import faulthandler; faulthandler.enable()
import datetime, json, os, resource, selectors, signal, subprocess, time
from pathlib import Path
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
signal.alarm(0); signal.setitimer(signal.ITIMER_REAL,0)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k]='1'
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONDONTWRITEBYTECODE='1',UV_THREADPOOL_SIZE='1')
active=None; signals=[]
def forward(sig,frame):
    if active is not None:
        active.send_signal(sig); signals.append(int(sig))
signal.signal(signal.SIGINT,forward); signal.signal(signal.SIGTERM,forward)
stage=sys.argv[1]; args=sys.argv[2:]
begin=time.monotonic(); attempts=[]
for attempt in range(3):
    started=False; stopping=None; interrupted=False
    log=D/'generated/logs'/f'{stage}-{attempt}.log'
    active=subprocess.Popen([PY,'-I','-S','-B',str(D/'boot754.py'),*args],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=os.environ,close_fds=True)
    pid=active.pid; clock=time.monotonic()
    sel=selectors.DefaultSelector(); sel.register(active.stdout,selectors.EVENT_READ)
    with log.open('wb') as f:
        while sel.get_map():
            for key,event in sel.select(1):
                b=os.read(key.fileobj.fileno(),65536)
                if not b: sel.unregister(key.fileobj); continue
                f.write(b); f.flush()
                if b'811_CHILD_ENTRY' in b: started=True
                if stage=='interrupt' and b'811_READY' in b and not interrupted:
                    os.kill(os.getpid(),signal.SIGINT); interrupted=True
            elapsed=time.monotonic()-clock
            if stopping is None and ((not started and elapsed>90) or elapsed>180):
                active.terminate(); stopping=time.monotonic()
            if stopping is not None and time.monotonic()-stopping>4:
                active.kill(); stopping=time.monotonic()+100000
    sel.close(); active.stdout.close()
    got,status,ru=os.wait4(pid,0)
    active.returncode=os.waitstatus_to_exitcode(status); active=None
    cpu=ru.ru_utime+ru.ru_stime
    row=dict(stage=stage,attempt=attempt,pid=pid,collected=got==pid,exit_code=os.waitstatus_to_exitcode(status),child_cpu_seconds=cpu,wall_seconds=time.monotonic()-clock,entry_marker=started,descendants_created=0,startup_stall=not started and time.monotonic()-clock>=90 and cpu<1)
    attempts.append(row)
    if not row['startup_stall']: break
own=resource.getrusage(resource.RUSAGE_SELF); kids=resource.getrusage(resource.RUSAGE_CHILDREN)
receipt=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),attempts=attempts,signals_forwarded=signals,all_newly_owned_handles_collected=all(x['collected'] for x in attempts),max_active_workers=1,supervisor_cpu_seconds=own.ru_utime+own.ru_stime,children_cpu_seconds=kids.ru_utime+kids.ru_stime,inclusive_cpu_seconds=own.ru_utime+own.ru_stime+kids.ru_utime+kids.ru_stime,elapsed_seconds=time.monotonic()-begin)
with (D/'RUNTIME.jsonl').open('a') as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage+'_collected',utc=receipt['utc'],inclusive_cpu_seconds=receipt['inclusive_cpu_seconds']),sort_keys=True)+'\n')
print(json.dumps(receipt,sort_keys=True),flush=True)
if stage=='interrupt': assert signals==[int(signal.SIGINT)] and attempts[-1]['exit_code']==0
sys.exit(attempts[-1]['exit_code'])
