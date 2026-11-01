print('PROJECTION830_SUPERVISOR_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent; GEN=BASE/'generated'
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[k]='1'
import subprocess,json,time,resource,hashlib,datetime
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT='/Users/vycdev/code/NoitaEyePuzzle/results/prefix_acceptance_normalizer_20261101/boot754.py'
START=datetime.datetime.fromisoformat('2026-11-01T13:49:35+00:00')
def now(): return datetime.datetime.now(datetime.timezone.utc)
def write(p,x): p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def append(p,x):
    with p.open('a') as f: f.write(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def pin(p): return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def checkpoint(stage,**extra):
    t=now(); elapsed=(t-START).total_seconds(); assert elapsed<10800,'HARD_AWAKE_LIMIT'
    entry=dict(stage=stage,utc=t.isoformat(),awake_seconds=elapsed); entry.update(extra)
    append(BASE/'CHECKPOINTS.jsonl',entry)
def records():
    p=BASE/'RUNTIME.jsonl'; return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
def charged(): return sum(r['child_cpu']+r['supervisor_cpu']+2 for r in records())+200
def launch(label,args,rehearse=False):
    checkpoint(label+'_before',conservative_cpu=charged())
    assert charged()<400,'CPU_RESERVE'
    if not rehearse: assert (now()-START).total_seconds()<9000,'DELIVERY_RESERVE'
    before=resource.getrusage(resource.RUSAGE_CHILDREN); self0=time.process_time(); wall=time.monotonic(); child=None; forwarded=[]; status='UNKNOWN'
    log=GEN/(label+'.log'); assert not log.exists(),'ATTEMPT_ALREADY_EXISTS'
    old={}
    def forward(sig,frame):
        forwarded.append(sig)
        if child is not None and child.poll() is None: child.send_signal(sig)
    for sig in (signal.SIGTERM,signal.SIGINT): old[sig]=signal.signal(sig,forward)
    try:
        env=os.environ.copy(); env['PROJECTION830_LABEL']=label
        with log.open('wb') as output:
            child=subprocess.Popen([PY,'-I','-S','-B',BOOT,str(BASE/'science.py')]+args,stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,env=env)
            if rehearse:
                marker=Path(args[-1]); deadline=time.monotonic()+10
                while not marker.exists() and time.monotonic()<deadline:
                    if child.poll() is not None: break
                    time.sleep(.05)
                assert marker.exists(),'OWN_CHILD_READY_MISSING'
                os.kill(os.getpid(),signal.SIGTERM)
            try: rc=child.wait(timeout=90)
            except subprocess.TimeoutExpired:
                hb=GEN/('heartbeat_'+label+'.json'); cpu=json.loads(hb.read_bytes())['cpu'] if hb.exists() else 0
                if cpu<1:
                    status='STARTUP_STALL'; child.terminate(); rc=child.wait(timeout=10)
                else:
                    try: rc=child.wait(timeout=90)
                    except subprocess.TimeoutExpired:
                        status='TIME_LIMIT'; child.terminate(); rc=child.wait(timeout=10)
            if status=='UNKNOWN': status='EXPECTED_INTERRUPTION' if rehearse and rc==23 else 'PASS' if rc==0 else 'FAILED_ATTEMPT'
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            try: child.wait(timeout=10)
            except subprocess.TimeoutExpired: child.kill(); child.wait()
        for sig,handler in old.items(): signal.signal(sig,handler)
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        r=dict(label=label,utc=now().isoformat(),status=status,exit=child.returncode if child else None,
               collected=child is not None and child.returncode is not None,descendants=0,
               child_cpu=(after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime),
               supervisor_cpu=time.process_time()-self0,wall_seconds=time.monotonic()-wall,
               forwarded=forwarded,log=log.name,log_pin=pin(log))
        append(BASE/'RUNTIME.jsonl',r); checkpoint(label+'_after',**r); print(json.dumps(r),flush=True)
    assert status in ('PASS','EXPECTED_INTERRUPTION'),status
    return r

def compare(left,right,dest):
    checkpoint(dest.stem+'_before')
    # Neither comparison nor any oracle is opened until BOTH complete seals exist.
    for root in (left,right):
        seal=json.loads((root/'SEAL.json').read_bytes())
        assert seal=={n:pin(root/n) for n in ('OBJECT.json','DECISION.json','REPORT.md')}
        assert json.loads((root/'CONSUMER.json').read_bytes())['status']=='PASS'
    result=[]
    for name in ('OBJECT.json','DECISION.json','REPORT.md'):
        assert (left/name).read_bytes()==(right/name).read_bytes(),name
        result.append(dict(file=name,**pin(left/name)))
    write(dest,dict(status='PASS',both_sealed_before_opening_primary=True,files=result,complete_bytes=sum(x['bytes'] for x in result)))
    checkpoint(dest.stem+'_after')

def main():
    mode=sys.argv[1]
    if mode=='rehearsal': launch(mode,['waitsignal',str(GEN/'rehearsal.ready')],True)
    elif mode.startswith('controls'):
        assert (now()-START).total_seconds()<5400,'PREPILOT_TIME_LIMIT'
        launch(mode,['controls',str(GEN/mode)])
    elif mode in ('pilot_A','pilot_B','main_A','main_B'):
        if mode.startswith('main'): assert json.loads((BASE/'BUDGET_GATE.json').read_bytes())['status']=='PASS'
        launch(mode,['catalogue',mode[-1],str(GEN/mode)])
    elif mode=='pilot_claims': launch(mode,['claims',str(GEN/mode)])
    elif mode in ('pilot_compare','main_compare'):
        stem=mode.split('_')[0]; compare(GEN/(stem+'_A'),GEN/(stem+'_B'),BASE/('PILOT_REBUILD.json' if stem=='pilot' else 'REBUILD.json'))
    elif mode=='budget':
        checkpoint('budget_before_main'); r=records()
        pilot=sum(x['child_cpu']+x['supervisor_cpu']+2 for x in r if x['label'].startswith('pilot'))
        forecast=2*(charged()+pilot+20)
        assert json.loads((BASE/'CONTROLS.json').read_bytes())['status']=='PASS'
        assert json.loads((BASE/'PILOT_CLAIMS.json').read_bytes())['status']=='PASS'
        obj=dict(status='PASS' if forecast<600 else 'PILOT_TOO_SLOW',factor2_inclusive_cpu_forecast=forecast,
                 charged_so_far=charged(),whole_pilot_with_tails=pilot,remaining_delivery_reserve=20,
                 preparation_delivery_allowance=200,max_materialized_law_rows=49997,max_object_report_occurrences=99994)
        write(BASE/'BUDGET_GATE.json',obj); print(json.dumps(obj),flush=True); assert obj['status']=='PASS'
    elif mode=='account':
        r=records(); totalrows=0; work=0
        for x in r:
            p=GEN/x['label']/'WORK.json'
            if p.exists():
                st=json.loads(p.read_bytes()); totalrows+=st['physical_rows']; work+=st['work_units']
        obj=dict(utc=now().isoformat(),conservative_inclusive_cpu=charged(),preparation_delivery_allowance=200,
                 measured_supervised_cpu=sum(x['child_cpu']+x['supervisor_cpu'] for x in r),launch_tail_charge=2*len(r),
                 physical_rows=totalrows,object_report_row_occurrences=2*totalrows,work_units=work,own_children=len(r),
                 collected=sum(x['collected'] for x in r),descendants=0,stalls=sum(x['status']=='STARTUP_STALL' for x in r),
                 failed_attempts=sum(x['status']=='FAILED_ATTEMPT' for x in r),relaunches=0)
        assert charged()<600 and 2*totalrows<=100000
        write(BASE/'RUNTIME_SUMMARY.json',obj); print(json.dumps(obj),flush=True)
    else: raise ValueError(mode)
    checkpoint(mode+'_complete',conservative_cpu=charged())
if __name__=='__main__': main()
