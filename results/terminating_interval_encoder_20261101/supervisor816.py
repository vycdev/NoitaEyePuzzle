"""One own child at a time. No process inventory. Retain every attempt."""
import os,sys,json,time,signal,resource,subprocess
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=str(ROOT.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py')
ENTRY=str(ROOT/'entry816.py')
def utc():return datetime.now(timezone.utc).isoformat()
def cpu():
    a=resource.getrusage(resource.RUSAGE_SELF);b=resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime+a.ru_stime+b.ru_utime+b.ru_stime
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def main():
    mode=sys.argv[1]
    if mode=='signal-child':
        flag=Path(sys.argv[2])
        def done(sig,frame):flag.write_text('COLLECTABLE_SIGTERM\n');raise SystemExit(0)
        signal.signal(signal.SIGTERM,done)
        flag.write_text('READY\n')
        while True:signal.pause()
    stage=sys.argv[2];result=ROOT/f'RUNTIME_{stage}.json'
    if result.exists():raise RuntimeError('attempt already recorded')
    start=utc();c0=cpu();active=None;interrupted=[]
    def forward(sig,frame):
        interrupted.append(sig)
        if active is not None and active.poll() is None:active.send_signal(sig)
    signal.signal(signal.SIGINT,forward);signal.signal(signal.SIGTERM,forward)
    if mode=='interrupt-test':
        ready=ROOT/'generated'/f'{stage}.ready'
        command=[PY,'-I','-S','-B',BOOT,ENTRY,str(ROOT/'supervisor816.py'),'signal-child',str(ready)]
    else:
        command=[PY,'-I','-S','-B',BOOT,ENTRY,*sys.argv[3:]]
    log=ROOT/'generated'/f'{stage}.log';begin=time.monotonic();startup_stall=False
    try:
        with log.open('w') as out:
            active=subprocess.Popen(command,stdout=out,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
            if mode=='interrupt-test':
                while not ready.exists() and active.poll() is None and time.monotonic()-begin<20:time.sleep(.02)
                if not ready.exists():raise RuntimeError('signal readiness missing')
                # Exercise the supervisor forwarding path using only its own child handle.
                forward(signal.SIGTERM,None)
            while active.poll() is None:
                elapsed=time.monotonic()-begin
                if elapsed>90 and 'ENTRY816' not in log.read_text():
                    startup_stall=True;active.terminate();break
                if elapsed>240 or cpu()>500:active.terminate();raise RuntimeError('stage time/CPU guard')
                time.sleep(.05)
            rc=active.wait(timeout=10)
        used=cpu()-c0
        status='PASS' if rc==0 else 'FAILED_ATTEMPT'
        if startup_stall:status='STARTUP_STALL' if used<1 else 'STARTUP_TIMEOUT'
        if mode=='interrupt-test' and (ready.read_text()!='COLLECTABLE_SIGTERM\n' or rc!=0):status='FAILED_CONTROL'
        obj={'stage':stage,'status':status,'start_utc':start,'end_utc':utc(),
             'inclusive_cpu_seconds':used,'wall_seconds':time.monotonic()-begin,
             'child_returncode':rc,'owned_children_started':1,'owned_children_collected':1,
             'forwarded_signals':interrupted,'command':command,'log':str(log.relative_to(ROOT))}
        save(result,obj);print(json.dumps(obj),flush=True)
        if status!='PASS':raise SystemExit(1)
    finally:
        if active is not None and active.poll() is None:
            active.terminate()
            try:active.wait(timeout=10)
            except subprocess.TimeoutExpired:active.kill();active.wait()
        if not result.exists():save(result,{'stage':stage,'status':'FAILED_ATTEMPT','start_utc':start,
            'end_utc':utc(),'inclusive_cpu_seconds':cpu()-c0,'wall_seconds':time.monotonic()-begin,
            'owned_children_started':int(active is not None),'owned_children_collected':int(active is not None)})
if __name__=='__main__':main()
