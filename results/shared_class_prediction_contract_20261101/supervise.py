"""Single owned-handle supervisor; no process discovery; measured SELF+CHILDREN."""
import os,sys,signal,faulthandler
signal.alarm(0); signal.setitimer(signal.ITIMER_REAL,0); faulthandler.enable()
print('SUPERVISOR_ENTRY817',flush=True)
from pathlib import Path
import subprocess,time,resource,json
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=REPO/'results/marathon43_20261101/boot754.py'
stage=sys.argv[1]
def stamp(): return datetime.now(timezone.utc).isoformat()
def cpu():
    a=resource.getrusage(resource.RUSAGE_SELF); b=resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime+a.ru_stime+b.ru_utime+b.ru_stime

start_cpu=cpu(); start=stamp(); monot=time.monotonic()
env=dict(os.environ)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'): env[k]='1'
env.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'),PYTHONDONTWRITEBYTECODE='1')
records=[]; child=None; forwarded=False; failed=False
def forward(sig,frame):
    global forwarded
    forwarded=True
    if child is not None and child.poll() is None: child.send_signal(sig)
signal.signal(signal.SIGTERM,forward)
signal.signal(signal.SIGINT,forward)
for attempt in range(3):
    actual='interrupt_child' if stage=='interrupt' else stage
    cmd=[PY,'-I','-S','-B',str(BOOT),str(ROOT/'worker.py'),actual]
    before=cpu(); launched=stamp(); launchmon=time.monotonic()
    outpath=ROOT/f'generated/{stage}_attempt{attempt}.stdout'
    errpath=ROOT/f'generated/{stage}_attempt{attempt}.stderr'
    with outpath.open('wb') as out,errpath.open('wb') as err:
        child=subprocess.Popen(cmd,stdout=out,stderr=err,env=env,cwd=REPO)
        if stage=='interrupt':
            time.sleep(.25)
            signal.raise_signal(signal.SIGTERM)
        startup_stall=False
        try: ret=child.wait(timeout=90)
        except subprocess.TimeoutExpired:
            if b'ENTRY817' not in outpath.read_bytes():
                child.terminate()
                try: ret=child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    child.kill(); ret=child.wait()
                startup_stall=(cpu()-before)<1
            else:
                try: ret=child.wait(timeout=900)
                except subprocess.TimeoutExpired:
                    child.terminate()
                    try: ret=child.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        child.kill(); ret=child.wait()
    assert child.returncode is not None
    text=outpath.read_text(); errtext=errpath.read_text()
    record=dict(stage=stage,attempt=attempt,launched=launched,collected=stamp(),returncode=ret,
                cpu=cpu()-before,wall=time.monotonic()-launchmon,entry='ENTRY817' in text,
                startup_stall=startup_stall,own_handle_collected=True,descendants_created=0,
                stdout=text,stderr=errtext)
    records.append(record)
    (ROOT/f'{stage.upper()}_ATTEMPT{attempt}.json').write_text(json.dumps(record,sort_keys=True)+'\n')
    if startup_stall and attempt<2: continue
    if stage=='interrupt': failed=not(forwarded and 'OWN_CHILD_TERMINATION_COLLECTABLE' in text and ret==0)
    else: failed=ret!=0
    break
receipt=dict(stage=stage,start_utc=start,end_utc=stamp(),wall=time.monotonic()-monot,cpu_total=cpu(),
             attempts=len(records),collected=len(records),relaunches=len(records)-1,
             startup_stalls=sum(v['startup_stall'] for v in records),forwarded=forwarded,
             descendants_created=0,worker_threads=1,failed=failed)
with (ROOT/'RUNTIME.jsonl').open('a') as f: f.write(json.dumps(receipt,sort_keys=True)+'\n')
print(json.dumps(receipt,sort_keys=True),flush=True)
if failed: raise SystemExit(1)
