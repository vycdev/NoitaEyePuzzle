print('STEP840_SUPERVISOR_FIRST_STATEMENT',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
signal.signal(signal.SIGALRM,signal.SIG_DFL)
import os,sys,time,json,subprocess,resource,datetime,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
BOOT=ROOT.parent/'prefix_acceptance_normalizer_20261101/boot754.py'; PY='/Users/vycdev/eyeloop/venv/bin/python'
CHECK=ROOT/'CHECKPOINTS.jsonl'
def enc(o): return (json.dumps(o,sort_keys=True,separators=(',',':'))+'\n').encode()
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def events(): return [json.loads(line) for line in CHECK.read_text().splitlines()] if CHECK.exists() else []
def charge(): return 180+sum(e.get('cpu',0)+e.get('launch_tail',0) for e in events() if e['event']=='after')
def log(o):
    with CHECK.open('ab') as f: f.write(enc(o))
def main():
    stage=sys.argv[1]; args=sys.argv[2:]; started=time.process_time()
    now=datetime.datetime.now(datetime.timezone.utc)
    cutoff=datetime.datetime(2026,11,1,18,55,24,tzinfo=datetime.timezone.utc)
    hard=datetime.datetime(2026,11,1,19,25,24,tzinfo=datetime.timezone.utc)
    assert now<(hard if stage in ('delivery','artifact') else cutoff),'clock cap'
    assert charge()<580,'inclusive cap delivery reserve'
    log(dict(event='before',stage=stage,args=args,utc=utc(),charged_CPU=charge()))
    if stage=='main_authorization':
        p=json.loads((ROOT/'PILOT.json').read_bytes()); c=json.loads((ROOT/'CONTROLS.json').read_bytes())
        forecast=charge()+2*(2*max(r['cpu'] for r in p['routes'].values())+4)+30
        pre=json.loads((ROOT/'PRECHECK.json').read_bytes())
        out=dict(utc=utc(),pilot_pass=p['passed'],controls_pass=c['passed'],factor2_inclusive_CPU_forecast=forecast,
                 rows_bound=pre['physical_source_occurrences_bound'],labels_bound=pre['label_operations_bound'],
                 passed=bool(p['passed'] and c['passed'] and forecast<600 and pre['physical_source_occurrences_bound']<=100000 and pre['label_operations_bound']<=6000000))
        (ROOT/'MAIN_AUTHORIZATION.json').write_bytes(enc(out))
        log(dict(event='after',stage=stage,utc=utc(),cpu=time.process_time()-started,launch_tail=0,collected=True))
        print(json.dumps(out),flush=True); assert out['passed']; return
    cmd=[PY,'-I','-S','-B',str(BOOT),str(ROOT/'worker.py'),'interrupt_child' if stage=='interrupt' else stage]+args
    old=resource.getrusage(resource.RUSAGE_CHILDREN)
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy())
    timeout=False; initial=''
    try:
        if stage=='interrupt':
            initial=p.stdout.readline()+p.stdout.readline()
            assert 'INTERRUPT_READY' in initial
            p.send_signal(signal.SIGINT)
        stdout,stderr=p.communicate(timeout=90)
    except subprocess.TimeoutExpired:
        timeout=True; p.send_signal(signal.SIGINT)
        try: stdout,stderr=p.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            p.kill(); stdout,stderr=p.communicate()
    stdout=initial+stdout
    new=resource.getrusage(resource.RUSAGE_CHILDREN)
    child_cpu=new.ru_utime+new.ru_stime-old.ru_utime-old.ru_stime
    cpu=child_cpu+time.process_time()-started
    ident=str(sum(e['event']=='after' for e in events()))+'_'+stage
    outpath=ROOT/'generated'/('attempt_'+ident)
    outpath.with_suffix('.stdout').write_text(stdout); outpath.with_suffix('.stderr').write_text(stderr)
    log(dict(event='after',stage=stage,args=args,utc=utc(),cpu=cpu,child_cpu=child_cpu,launch_tail=2,collected=True,
             returncode=p.returncode,timeout=timeout,startup_stall=bool(timeout and child_cpu<1),relaunches=0,
             first_marker='STEP840_FIRST_STATEMENT' in stdout,stdout=str(outpath.relative_to(ROOT))+'.stdout'))
    if stage=='interrupt':
        out=dict(utc=utc(),collected=True,returncode=p.returncode,forwarded='SIGINT',new_owned_handle_only=True,stdout=stdout,stderr=stderr)
        (ROOT/'INTERRUPT.json').write_bytes(enc(out)); assert 'OWN_INTERRUPT_COLLECTABLE' in stdout
    print(stdout[-9000:],end='',flush=True)
    if stderr: print(stderr[-5000:],file=sys.stderr,flush=True)
    print(json.dumps(dict(stage=stage,cpu=cpu,inclusive_charged=charge(),collected=True,returncode=p.returncode)),flush=True)
    assert p.returncode==0 and not timeout,'stage failure retained; stop dependent science'
    assert charge()<600
if __name__=='__main__': main()
