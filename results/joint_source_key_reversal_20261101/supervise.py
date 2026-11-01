print('JOINT833_SUPERVISOR_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable();signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent;GEN=BASE/'generated';sys.path.insert(0,str(BASE))
for z in ('TMPDIR','TMP','TEMP'):os.environ[z]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
for z in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[z]='1'
import subprocess,json,time,resource,hashlib,datetime
from recipes import FILES
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT='/Users/vycdev/code/NoitaEyePuzzle/results/prefix_acceptance_normalizer_20261101/boot754.py'
START=datetime.datetime.fromisoformat('2026-11-01T14:36:33+00:00')
def now():return datetime.datetime.now(datetime.timezone.utc)
def write(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def append(p,x):
    with p.open('a') as f:f.write(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def pin(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def checkpoint(stage,**extra):
    t=now();elapsed=(t-START).total_seconds();assert elapsed<10800,'HARD_AWAKE_LIMIT'
    append(BASE/'CHECKPOINTS.jsonl',dict(stage=stage,utc=t.isoformat(),awake_seconds=elapsed,**extra))
def records():
    p=BASE/'RUNTIME.jsonl';return [json.loads(s) for s in p.read_text().splitlines()] if p.exists() else []
def charged():return 200+sum(r['child_cpu']+r['supervisor_cpu']+2 for r in records())
def launch(label,script,args,rehearse=False):
    checkpoint(label+'_before',conservative_cpu=charged());assert charged()<400,'CPU_RESERVE'
    assert (now()-START).total_seconds()<9000,'DELIVERY_RESERVE'
    before=resource.getrusage(resource.RUSAGE_CHILDREN);cpu0=time.process_time();wall=time.monotonic();child=None;status='UNKNOWN';forwarded=[];old={}
    log=GEN/(label+'.log');assert not log.exists(),'ATTEMPT_ALREADY_EXISTS'
    def forward(sig,frame):
        forwarded.append(sig)
        if child is not None and child.poll() is None:child.send_signal(sig)
    for sig in (signal.SIGTERM,signal.SIGINT):old[sig]=signal.signal(sig,forward)
    try:
        env=os.environ.copy();env['JOINT833_LABEL']=label
        with log.open('wb') as out:
            child=subprocess.Popen([PY,'-I','-S','-B',BOOT,str(BASE/script)]+args,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,env=env)
            if rehearse:
                marker=Path(args[-1]);deadline=time.monotonic()+10
                while not marker.exists() and time.monotonic()<deadline:
                    if child.poll() is not None:break
                    time.sleep(.05)
                assert marker.exists(),'OWN_CHILD_READY_MISSING';os.kill(os.getpid(),signal.SIGTERM)
            try:rc=child.wait(timeout=90)
            except subprocess.TimeoutExpired:
                hb=GEN/('heartbeat_'+label+'.json');cpu=json.loads(hb.read_bytes())['cpu'] if hb.exists() else 0
                status='STARTUP_STALL' if cpu<1 else 'TIME_LIMIT';child.terminate();rc=child.wait(timeout=10)
            if status=='UNKNOWN':status='EXPECTED_INTERRUPTION' if rehearse and rc==23 else 'PASS' if rc==0 else 'FAILED_ATTEMPT'
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            try:child.wait(timeout=10)
            except subprocess.TimeoutExpired:child.kill();child.wait()
        for sig,h in old.items():signal.signal(sig,h)
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        r=dict(label=label,utc=now().isoformat(),status=status,exit=child.returncode if child else None,
               collected=child is not None and child.returncode is not None,descendants=0,
               child_cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
               supervisor_cpu=time.process_time()-cpu0,wall_seconds=time.monotonic()-wall,
               forwarded=forwarded,log=log.name,log_pin=pin(log))
        append(BASE/'RUNTIME.jsonl',r);checkpoint(label+'_after',runtime=r);print(json.dumps(r),flush=True)
    assert status in ('PASS','EXPECTED_INTERRUPTION'),status
def compare(left,right,dest):
    checkpoint(dest.stem+'_before')
    for root in (left,right):
        assert json.loads((root/'SEAL.json').read_bytes())=={name:pin(root/name) for name in FILES}
        assert json.loads((root/'CONSUMER.json').read_bytes())['status']=='PASS'
        assert (root/'CONSUMER_SEAL.json').exists()
    # B received no A pathname and was completely sealed before this first A open.
    files=[]
    for name in FILES:
        assert (left/name).read_bytes()==(right/name).read_bytes(),name;files.append(dict(file=name,**pin(left/name)))
    write(dest,dict(status='PASS',both_full_streams_and_consumers_sealed_before_comparison=True,files=files,complete_bytes=sum(r['bytes'] for r in files)))
    checkpoint(dest.stem+'_after')
def main():
    mode=sys.argv[1]
    if mode=='rehearsal':launch(mode,'science.py',['waitsignal',str(GEN/'rehearsal.ready')],True)
    elif mode=='controls':
        assert not (BASE/'CONTROLS.json').exists(),'ONE_COMPLETE_CONTROL_ATTEMPT_ONLY'
        launch(mode,'science.py',['controls',str(GEN/mode)])
    elif mode in ('pilot_A','pilot_B','main_A','main_B'):
        if mode.startswith('main'):assert json.loads((BASE/'BUDGET_GATE.json').read_bytes())['status']=='PASS'
        launch(mode,'science.py',['catalogue',mode[-1],str(GEN/mode)])
        launch(mode+'_consumer','consumer.py',[str(GEN/mode)])
        root=GEN/mode;write(root/'CONSUMER_SEAL.json',pin(root/'CONSUMER.json'))
    elif mode=='pilot_claims':launch(mode,'science.py',['claims',str(GEN/mode)])
    elif mode in ('pilot_compare','main_compare'):
        stem=mode.split('_')[0];compare(GEN/(stem+'_A'),GEN/(stem+'_B'),BASE/('PILOT_REBUILD.json' if stem=='pilot' else 'REBUILD.json'))
    elif mode=='budget':
        checkpoint('budget_before_main');rs=records();pilot=sum(r['child_cpu']+r['supervisor_cpu']+2 for r in rs if r['label'].startswith('pilot'))
        forecast=2*(charged()+pilot+20)
        assert json.loads((BASE/'CONTROLS.json').read_bytes())['status']=='PASS'
        assert json.loads((BASE/'PILOT_CLAIMS.json').read_bytes())['status']=='PASS'
        obj=dict(status='PASS' if forecast<600 else 'PILOT_TOO_SLOW',factor2_inclusive_cpu_forecast=forecast,charged_so_far=charged(),whole_pilot_with_tails=pilot,preparation_delivery_allowance=200,remaining_delivery_reserve=20)
        write(BASE/'BUDGET_GATE.json',obj);print(json.dumps(obj),flush=True);assert obj['status']=='PASS'
    elif mode=='account':
        rs=records();law=paths=bundles=0
        for r in rs:
            p=GEN/r['label']/'WORK.json'
            if p.exists():
                w=json.loads(p.read_bytes());law+=w['law_rows'];paths+=w['path_rows'];bundles+=w['bundles']
        obj=dict(utc=now().isoformat(),conservative_inclusive_cpu=charged(),preparation_delivery_allowance=200,
                 measured_supervised_cpu=sum(r['child_cpu']+r['supervisor_cpu'] for r in rs),launch_tail_charge=2*len(rs),
                 persisted_law_rows=law,persisted_physical_paths=paths,bundles=bundles,inclusive_physical_row_occurrences=4*law+2*paths,
                 own_children=len(rs),collected=sum(r['collected'] for r in rs),descendants=0,stalls=sum(r['status']=='STARTUP_STALL' for r in rs),
                 failed_attempts=sum(r['status']=='FAILED_ATTEMPT' for r in rs),relaunches=0)
        assert charged()<600 and obj['inclusive_physical_row_occurrences']<=100000
        write(BASE/'RUNTIME_SUMMARY.json',obj);print(json.dumps(obj),flush=True)
    else:raise ValueError(mode)
    checkpoint(mode+'_complete',conservative_cpu=charged())
if __name__=='__main__':main()
