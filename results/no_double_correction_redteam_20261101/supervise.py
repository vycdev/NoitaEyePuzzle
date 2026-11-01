"""One supervisor + one serial owned worker, no unrelated-process inspection."""
import os,sys,signal,faulthandler,subprocess,time,json,resource,select
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0); faulthandler.enable()
print('SUPERVISOR_ENTRY842',flush=True)
D=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
BOOT=D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'
PY='/Users/vycdev/eyeloop/venv/bin/python'
def utc(): return datetime.now(timezone.utc).isoformat()
def cpu():
    a=resource.getrusage(resource.RUSAGE_SELF); b=resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime+a.ru_stime+b.ru_utime+b.ru_stime
def collect(job,out):
    started=utc(); c0=cpu(); t0=time.monotonic()
    p=subprocess.Popen([PY,'-I','-S','-B',str(BOOT),str(D/'worker.py'),job,str(out)],
        stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
        text=True,bufsize=1,env=os.environ.copy())
    # ENTRY arrives before scientific imports. Only this newly owned handle is used.
    ready,_,_=select.select([p.stdout],[],[],90)
    if not ready:
        p.terminate(); output=p.communicate()[0]
        receipt=dict(job=job,start=started,end=utc(),exit=p.returncode,collected=True,
            cpu=cpu()-c0,wall=time.monotonic()-t0,startup='STARTUP_STALL' if cpu()-c0<1 else 'STARTUP_TIMEOUT',output=output)
    else:
        first=p.stdout.readline()
        if job=='probe':
            lines=[first]
            while 'PROBE_READY' not in lines[-1]:
                line=p.stdout.readline()
                if not line: break
                lines.append(line)
            p.send_signal(signal.SIGINT)
            rest=p.communicate()[0]; output=''.join(lines)+rest
        else:
            output=first+p.communicate()[0]
        receipt=dict(job=job,start=started,end=utc(),exit=p.returncode,collected=True,
            cpu=cpu()-c0,wall=time.monotonic()-t0,startup='ENTRY',output=output)
    with (D/'generated/RUNTIME.jsonl').open('a') as f: f.write(json.dumps(receipt,sort_keys=True)+'\n')
    print(json.dumps(receipt,sort_keys=True),flush=True)
    expected=130 if job=='probe' else 0
    if p.returncode!=expected: raise SystemExit(3)
    return receipt
job=sys.argv[1]
collect(job,D/'generated'/job)
