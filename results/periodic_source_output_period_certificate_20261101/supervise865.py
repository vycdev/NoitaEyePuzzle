"""Serial owned-child collection; raw UTC and no inherited timers."""
import faulthandler, hashlib, json, os, resource, signal, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
faulthandler.enable()
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
for k in list(os.environ):
    if k.startswith('OWN'): os.environ.pop(k)
import common865 as S
PYTHON='/Users/vycdev/eyeloop/venv/bin/python3.12'
assert sys.executable==PYTHON
stage=sys.argv[1]; now=datetime.now(timezone.utc); age=(now-datetime.fromisoformat(S.START)).total_seconds()
assert age<(10800 if stage=='delivery' else 9000),'deadline'
record=dict(stage=stage,before_utc=now.isoformat(),elapsed=age,raw_git=S.RAW_GIT)
ledger=S.ROOT/'CLOCK_CHILDREN.jsonl'
cmd=[PYTHON,'-I','-S','-B',str(S.ROOT/'boot754.py'),str(S.ROOT/'entry865.py'),stage]
before=resource.getrusage(resource.RUSAGE_CHILDREN)
started=time.monotonic(); owned=None
try:
    if stage=='interrupt':
        cmd=[PYTHON,'-I','-S','-B','-c',"import signal,sys; signal.signal(signal.SIGINT,lambda s,f:sys.exit(130)); print('ENTRY865_PROBE',flush=True); signal.pause()"]
        owned=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy())
        line=owned.stdout.readline(); assert line.strip()=='ENTRY865_PROBE'
        owned.send_signal(signal.SIGINT)
        out,err=owned.communicate(timeout=10); out=line+out
        assert owned.returncode==130
    else:
        owned=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy())
        out,err=owned.communicate(timeout=60)
    record.update(returncode=owned.returncode,collected=True,stdout=out,stderr=err)
except BaseException as exc:
    record['error']=repr(exc)
    if owned is not None:
        if owned.poll() is None: owned.terminate()
        out,err=owned.communicate(timeout=10)
        record.update(returncode=owned.returncode,collected=True,stdout=out,stderr=err)
finally:
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    record.update(after_utc=datetime.now(timezone.utc).isoformat(),wall=time.monotonic()-started,
        child_cpu=(after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime),
        supervisor_cpu=time.process_time())
    with ledger.open('ab') as f: f.write(S.canon(record)+b'\n')
print(json.dumps(record),flush=True)
if 'error' in record or (stage!='interrupt' and record.get('returncode')!=0): sys.exit(1)
