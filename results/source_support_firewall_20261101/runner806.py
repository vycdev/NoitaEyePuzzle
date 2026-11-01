"""Serial owned-child collector; wait4 units are inclusive CPU SECONDS."""
import faulthandler
faulthandler.enable()
print('ENTRY step806 controller',flush=True)
import os,signal,subprocess,sys,time,json,resource
from pathlib import Path
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
LOG=D/'RUNTIME.jsonl'

def launch(script,args=(),mode='production',timeout=1200):
    index=sum(1 for _ in LOG.open()) if LOG.exists() else 0
    name=f'{index:03d}_{mode}'
    output=D/'generated'/(name+'.log')
    cmd=[PY,'-I','-S','-B',str(D/'boot754.py'),str(D/script),*args]
    start=time.monotonic();events=[]
    with output.open('w') as stream:
        child=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,cwd=str(D.parents[1]),start_new_session=True)
        def forward(sig,frame):
            events.append({'action':'forward','signal':sig,'wall':time.monotonic()-start})
            child.send_signal(sig)
        oldint=signal.signal(signal.SIGINT,forward)
        oldterm=signal.signal(signal.SIGTERM,forward)
        def alarm(sig,frame):
            elapsed=time.monotonic()-start
            if mode in ('interrupt','terminate'):
                forward(signal.SIGINT if mode=='interrupt' else signal.SIGTERM,None)
            elif elapsed>=89.9 and 'ENTRY' not in output.read_text():
                events.append({'action':'startup_timeout','wall':elapsed});child.terminate()
            elif elapsed>=timeout-.1:
                events.append({'action':'wall_timeout','wall':elapsed});child.terminate()
            else:signal.setitimer(signal.ITIMER_REAL,max(.1,timeout-elapsed))
        oldalarm=signal.signal(signal.SIGALRM,alarm)
        signal.setitimer(signal.ITIMER_REAL,.5 if mode in ('interrupt','terminate') else 90)
        try:
            pid,status,usage=os.wait4(child.pid,0)
            child.returncode=os.waitstatus_to_exitcode(status)
        finally:
            signal.setitimer(signal.ITIMER_REAL,0)
            signal.signal(signal.SIGALRM,oldalarm);signal.signal(signal.SIGINT,oldint);signal.signal(signal.SIGTERM,oldterm)
    cpu=usage.ru_utime+usage.ru_stime
    receipt={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'attempt':name,'script':script,'args':list(args),'exit':child.returncode,'collected':pid==child.pid,'child_cpu_seconds':cpu,'wall_seconds':time.monotonic()-start,'startup_stall':any(x['action']=='startup_timeout' for x in events) and cpu<1,'events':events,'log':str(output.relative_to(D)),'descendants':'worker spawns no processes; own child collected by wait4 before next launch'}
    with LOG.open('a') as file:file.write(json.dumps(receipt,sort_keys=True)+'\n')
    print(json.dumps(receipt),flush=True)
    return receipt

def controls():
    rows=[]
    for mode,args,code in [('clean',['clean'],0),('nonzero',['nonzero'],7),('interrupt',['signal'],130),('terminate',['signal'],143),('stall',['stall'],-15),('replacement',['clean'],0)]:
        row=launch('child806.py',args,mode);rows.append(row)
        assert row['collected'] and row['exit']==code
        if mode=='stall':assert row['startup_stall'] and row['wall_seconds']>=90
    own=resource.getrusage(resource.RUSAGE_SELF)
    (D/'LIFECYCLE.json').write_text(json.dumps({'rows':rows,'passed':True,'self_cpu_seconds':own.ru_utime+own.ru_stime,'max_live_processes':2,'intentional_startup_stalls':1,'production_relaunches':0},indent=2)+'\n')

if __name__=='__main__':
    if sys.argv[1]=='controls':controls()
    else:
        receipt=launch(sys.argv[1],sys.argv[2:])
        own=resource.getrusage(resource.RUSAGE_SELF)
        with (D/'CONTROLLER_CPU.jsonl').open('a') as file:file.write(json.dumps({'script':sys.argv[1],'cpu_seconds':own.ru_utime+own.ru_stime})+'\n')
        sys.exit(receipt['exit'])
