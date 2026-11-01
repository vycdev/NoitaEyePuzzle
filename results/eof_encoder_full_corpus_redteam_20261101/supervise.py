print('STEP837_SUPERVISOR_FIRST_STATEMENT',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
signal.signal(signal.SIGALRM,signal.SIG_DFL)
import os,sys,time,json,subprocess,resource,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
from route import canonical
BOOT=ROOT.parent/'prefix_acceptance_normalizer_20261101/boot754.py'
PY='/Users/vycdev/eyeloop/venv/bin/python'
CHECK=ROOT/'CHECKPOINTS.jsonl'
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def events(): return [json.loads(line) for line in CHECK.read_text().splitlines()] if CHECK.exists() else []
def charge(): return sum(e.get('cpu',0)+e.get('launch_tail',0) for e in events() if e.get('event')=='after')
def log(obj):
    with CHECK.open('ab') as f: f.write(canonical(obj))
def main():
    stage=sys.argv[1]; args=sys.argv[2:]; started=time.process_time()
    now=datetime.datetime.now(datetime.timezone.utc)
    limit=datetime.datetime(2026,11,1,18,5,45,tzinfo=datetime.timezone.utc)
    assert now<limit,'science cutoff reached; reserve delivery30minutes'
    assert 150+charge()<580,'inclusive CPU cap reserve'
    log(dict(event='before',stage=stage,args=args,utc=utc(),charged_before=150+charge()))
    if stage=='main_authorization':
        p=json.loads((ROOT/'PILOT.json').read_bytes()); c=json.loads((ROOT/'CONTROLS.json').read_bytes())
        forecast=2*(150+charge()+2*max(r['cpu'] for r in p['routes'].values())+20)
        out=dict(utc=utc(),pilot_pass=p['passed'],controls_pass=c['passed'],factor2_inclusive_CPU_forecast=forecast,
                 passed=p['passed'] and c['passed'] and forecast<600)
        (ROOT/'MAIN_AUTHORIZATION.json').write_bytes(canonical(out))
        log(dict(event='after',stage=stage,utc=utc(),cpu=time.process_time()-started,launch_tail=0,collected=True))
        print(json.dumps(out),flush=True); assert out['passed']; return
    cmd=[PY,'-I','-S','-B',str(BOOT),str(ROOT/'worker.py'),stage]+args
    previous=resource.getrusage(resource.RUSAGE_CHILDREN)
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ.copy(),text=True)
    # communicate blocks efficiently and collects this exact owned handle. No process inventory.
    timeout=False
    try: stdout,stderr=p.communicate(timeout=90)
    except subprocess.TimeoutExpired:
        timeout=True; p.send_signal(signal.SIGINT)
        try: stdout,stderr=p.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            p.kill(); stdout,stderr=p.communicate()
    used=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=used.ru_utime+used.ru_stime-previous.ru_utime-previous.ru_stime+time.process_time()-started
    ident=str(sum(1 for e in events() if e['event']=='after'))+'_'+stage
    (ROOT/'generated'/('attempt_'+ident+'.stdout')).write_text(stdout)
    (ROOT/'generated'/('attempt_'+ident+'.stderr')).write_text(stderr)
    log(dict(event='after',stage=stage,args=args,utc=utc(),cpu=cpu,launch_tail=2,
             collected=True,returncode=p.returncode,timeout=timeout,marker='STEP837_FIRST_STATEMENT' in stdout,
             startup_stall='not observed' if not timeout else 'timeout retained; no automatic relaunch',
             stdout_path='generated/attempt_'+ident+'.stdout',stderr_path='generated/attempt_'+ident+'.stderr'))
    print(stdout[-5000:],end='',flush=True)
    if stderr: print(stderr[-5000:],file=sys.stderr,flush=True)
    print(json.dumps(dict(stage=stage,cpu=cpu,inclusive_charged=150+charge(),collected=True,returncode=p.returncode)),flush=True)
    assert p.returncode==0 and not timeout,'failed stage retained; dependent science stopped'
    assert 150+charge()<600,'inclusive cap'
if __name__=='__main__': main()
