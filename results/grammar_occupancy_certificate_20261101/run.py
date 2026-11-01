print('OCCUPANCY_SUPERVISOR_ENTRY',flush=True)
import os,sys,signal,faulthandler
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
import subprocess,json,time,resource
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT='/Users/vycdev/code/NoitaEyePuzzle/results/prefix_acceptance_normalizer_20261101/boot754.py'
def stamp(): return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
mode,name=sys.argv[1:3]; out=ROOT/'generated'/name; receipt=ROOT/(name.upper()+'_RUNTIME.json')
if out.exists() or receipt.exists(): raise RuntimeError('FRESH_STORAGE_REQUIRED')
cmd=[PY,'-I','-S','-B',BOOT,str(ROOT/'science.py'),mode,str(out)]+sys.argv[3:]
start=time.monotonic(); utc=stamp(); before=resource.getrusage(resource.RUSAGE_CHILDREN); timed=False
with (ROOT/'generated'/f'{name}.log').open('w') as log:
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE if mode=='probe' else log,stderr=log,text=True)
    try:
        if mode=='probe':
            for i in range(2):
                line=p.stdout.readline(); log.write(line)
            if line.strip()!='PROBE_READY': raise RuntimeError('PROBE_NOT_READY')
            old=signal.signal(signal.SIGINT,lambda *_:p.send_signal(signal.SIGTERM))
            os.kill(os.getpid(),signal.SIGINT); code=p.wait(timeout=20); signal.signal(signal.SIGINT,old); p.stdout.close()
        else:
            try: code=p.wait(timeout=90)
            except subprocess.TimeoutExpired:
                timed=True; p.terminate()
                try: code=p.wait(timeout=15)
                except subprocess.TimeoutExpired: p.kill(); code=p.wait(timeout=15)
    finally:
        if p.poll() is None: p.terminate(); p.wait(timeout=15)
after=resource.getrusage(resource.RUSAGE_CHILDREN); own=resource.getrusage(resource.RUSAGE_SELF)
cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
r=dict(name=name,mode=mode,start_utc=utc,end_utc=stamp(),wall=time.monotonic()-start,exit=code,collected=True,child_cpu=cpu,supervisor_cpu=own.ru_utime+own.ru_stime,timeout=timed,classification='STARTUP_STALL' if timed and cpu<1 else 'TIME_CAP' if timed else 'COLLECTED',command=cmd)
if (out/'METER.json').exists(): r['meter']=json.loads((out/'METER.json').read_text())
receipt.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n'); print(json.dumps(r),flush=True)
if timed or code!=(130 if mode=='probe' else 0): sys.exit(1)
