print('M46_SUPERVISOR_ENTRY',flush=True)
import os,sys,signal,faulthandler
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
import subprocess,json,time,resource,hashlib
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT='/Users/vycdev/code/NoitaEyePuzzle-lane3/results/prefix_acceptance_normalizer_20261101/boot754.py'
def stamp(): return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
mode=sys.argv[1]; name=sys.argv[2] if len(sys.argv)>2 else mode
out=ROOT/'generated'/name
receipt=ROOT/(name.upper()+'_RUNTIME.json')
if receipt.exists() or out.exists(): raise RuntimeError('FRESH_STORAGE_REQUIRED')
before=resource.getrusage(resource.RUSAGE_CHILDREN)
start=time.monotonic(); utc=stamp()
cmd=[PY,'-I','-S','-B',BOOT,str(ROOT/'science.py'),mode,str(out)]+sys.argv[3:]
with (ROOT/'generated'/f'{name}.log').open('w') as log:
    if mode=='probe':
        p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=log,text=True)
        line=p.stdout.readline(); log.write(line)
        line=p.stdout.readline(); log.write(line)
        if line.strip()!='PROBE_READY': raise RuntimeError('PROBE_NOT_READY')
        def forward(*_): p.send_signal(signal.SIGTERM)
        old=signal.signal(signal.SIGINT,forward)
        os.kill(os.getpid(),signal.SIGINT)
        code=p.wait(timeout=20); signal.signal(signal.SIGINT,old); p.stdout.close()
    else:
        p=subprocess.Popen(cmd,stdout=log,stderr=log)
        try: code=p.wait(timeout=90)
        except subprocess.TimeoutExpired:
            p.terminate(); code=p.wait(timeout=20)
            # No automatic unrecorded restart. Collected timeout is a required stop.
            code=124
after=resource.getrusage(resource.RUSAGE_CHILDREN); own=resource.getrusage(resource.RUSAGE_SELF)
r=dict(name=name,mode=mode,start_utc=utc,end_utc=stamp(),wall=time.monotonic()-start,exit=code,collected=True,child_cpu=(after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime),supervisor_cpu=own.ru_utime+own.ru_stime,command=cmd)
if mode!='probe' and (out/'METER.json').exists(): r['meter']=json.loads((out/'METER.json').read_text())
receipt.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(json.dumps(r),flush=True)
if code!=(130 if mode=='probe' else 0): sys.exit(1)
