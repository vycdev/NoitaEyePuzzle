print('ENTRY802 runtime',flush=True)
import faulthandler
faulthandler.enable()
import datetime,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;G=D/'generated';G.mkdir(exist_ok=True)
PYTHON='/Users/vycdev/eyeloop/venv/bin/python'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1',PYTHONDONTWRITEBYTECODE='1')

def save(name,x):D.joinpath(name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def launch(script,args=(),name='job',cap=180,stall=90,interrupt=False):
    original=name;attempt=0
    while (G/(name+'.log')).exists():
        attempt+=1;name=original+'-attempt'+str(attempt)
    log=G/(name+'.log');started=time.monotonic();proc=None;forward=[]
    def handler(sig,frame):
        forward.append(sig)
        if proc is not None and proc.poll() is None:proc.send_signal(sig)
    previous={s:signal.signal(s,handler) for s in (signal.SIGINT,signal.SIGTERM)}
    with log.open('w') as out:
        proc=subprocess.Popen([PYTHON,'-I','-S','-B',str(D/'boot754.py'),str(D/script),*map(str,args)],stdout=out,stderr=subprocess.STDOUT,env=os.environ.copy())
        terminated=False;sent_interrupt=False;status=None;usage=None;startup_stop=False
        try:
            while True:
                pid,status,usage=os.wait4(proc.pid,os.WNOHANG)
                if pid:break
                elapsed=time.monotonic()-started
                if elapsed>=stall and not terminated and 'READY802' not in log.read_text():
                    proc.terminate();terminated=True;startup_stop=True
                if interrupt and elapsed>=1 and not sent_interrupt:
                    proc.send_signal(signal.SIGTERM);sent_interrupt=True
                if elapsed>cap+10 and not terminated:
                    proc.terminate();terminated=True
                if elapsed>cap+20:proc.kill()
                time.sleep(.1)
        except BaseException:
            proc.terminate();pid,status,usage=os.wait4(proc.pid,0);raise
        finally:
            for s,h in previous.items():signal.signal(s,h)
        proc.returncode=os.waitstatus_to_exitcode(status)
    cpu=usage.ru_utime+usage.ru_stime;wall=time.monotonic()-started
    data=dict(name=name,pid=proc.pid,returncode=proc.returncode,wait4_user=usage.ru_utime,wait4_system=usage.ru_stime,inclusive_cpu_seconds=cpu,wall_seconds=wall,units='wait4 seconds; no Mach ticks',collected=True,forwarded=forward,startup_stall=startup_stop and cpu<1,startup_unclassified=startup_stop and cpu>=1,log=str(log.relative_to(D)))
    with (D/'COLLECTION.jsonl').open('a') as f:f.write(json.dumps(data)+'\n')
    return data

def worker(mode):
    if mode!='stall':print('READY802',mode,flush=True)
    if mode=='normal':return
    if mode=='error':raise RuntimeError('intentional exception')
    if mode=='stall':time.sleep(91);return
    if mode=='cpu':
        signal.setitimer(signal.ITIMER_PROF,.2)
        x=0
        while True:x=(x*1664525+1013904223)%2**32
    if mode=='tree':
        row=launch('runtime802.py',['worker','stall'],'nested-child',cap=3,interrupt=False)
        save('generated/nested_collection.json',row);return
    raise ValueError(mode)

def runtime_controls():
    rows=[]
    for mode,cap in [('normal',5),('error',5),('cpu',5),('stall',80),('tree',10)]:
        r=launch('runtime802.py',['worker',mode],'runtime-'+mode,cap=cap,interrupt=(mode=='tree'));rows.append(r)
    assert rows[0]['returncode']==0 and rows[1]['returncode']!=0 and rows[2]['returncode']<0
    assert rows[3]['wall_seconds']>=90 and rows[3]['inclusive_cpu_seconds']<1 and rows[3]['collected']
    nested=json.loads((G/'nested_collection.json').read_text());assert nested['collected'] and nested['forwarded']==[signal.SIGTERM]
    # Both APIs return seconds, so no platform tick ratio enters the cap.
    a=resource.getrusage(resource.RUSAGE_SELF);r0=a.ru_utime+a.ru_stime;p0=time.process_time()
    end=p0+.05;x=0
    while time.process_time()<end:x+=1
    a=resource.getrusage(resource.RUSAGE_SELF);delta=a.ru_utime+a.ru_stime-r0;pd=time.process_time()-p0
    assert abs(delta-pd)<.01
    save('RUNTIME_CONTROLS.json',dict(status='PASS',rows=rows,nested=nested,cpu_comparison=dict(rusage_seconds=delta,process_seconds=pd),startup_stall_definition='>=90 wall and <1 inclusive CPU after collection',intentional_stalls=1,production_stalls=0,relaunches=0))

if __name__=='__main__':
    if sys.argv[1]=='worker':worker(sys.argv[2])
    elif sys.argv[1]=='controls':runtime_controls()
    elif sys.argv[1]=='run':
        row=launch('audit802.py',sys.argv[2:],'stage-'+sys.argv[2],cap=1200)
        print(json.dumps(row),flush=True)
        if row['returncode']:raise SystemExit(row['returncode'])
