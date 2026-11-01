print('M45_SUPERVISOR_ENTRY', flush=True)
import faulthandler, signal, os, sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent; GEN=BASE/'generated'
for k in ('TMPDIR','TEMP','TMP'): os.environ[k]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache'); os.environ['NOITA_DATA_ROOT']=str(GEN/'unused')
import subprocess, json, time, resource, hashlib, datetime
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT='/Users/vycdev/code/NoitaEyePuzzle-lane3/results/prefix_acceptance_normalizer_20261101/boot754.py'
SCI=str(BASE/'science.py'); LOG=BASE/'RUNTIME.jsonl'; CHECK=BASE/'CHECKPOINTS.jsonl'
START=datetime.datetime.fromisoformat('2026-11-01T12:57:04+00:00')
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(p,x): p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def append(p,x):
    with p.open('a') as f: f.write(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def digest(p): return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def checkpoint(stage,**kw):
    t=datetime.datetime.now(datetime.timezone.utc); elapsed=(t-START).total_seconds()
    append(CHECK,dict(stage=stage,utc=t.isoformat(),awake_seconds=elapsed,**kw))
    assert elapsed<10800,'HARD_AWAKE_CAP'

def launch(label,args,rehearse=False):
    checkpoint(label+'_before'); marker=GEN/(label+'.ready'); log=GEN/(label+'.log')
    assert not log.exists(),'Never overwrite an attempt'
    before=resource.getrusage(resource.RUSAGE_CHILDREN); self0=time.process_time(); wall=time.monotonic(); child=None; forwarded=[]; outcome='UNKNOWN'
    old={}
    def forward(sig,frame):
        forwarded.append(sig)
        if child is not None and child.poll() is None: child.send_signal(sig)
    for sig in (signal.SIGTERM,signal.SIGINT): old[sig]=signal.signal(sig,forward)
    try:
        with log.open('wb') as f:
            cmd=[PY,'-I','-S','-B',BOOT,SCI]+(['waitsignal',str(marker)] if rehearse else args)
            child=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy())
            if rehearse:
                until=time.monotonic()+10
                while not marker.exists() and time.monotonic()<until:
                    if child.poll() is not None: break
                    time.sleep(.05)
                assert marker.exists(),'OWN_CHILD_READINESS_FAILED'
                os.kill(os.getpid(),signal.SIGTERM)
            try: rc=child.wait(timeout=90)
            except subprocess.TimeoutExpired:
                heartbeat=GEN/'worker_last.json'
                cpu=json.loads(heartbeat.read_text()).get('cpu',0) if heartbeat.exists() else 0
                if cpu<1:
                    outcome='STARTUP_STALL'; child.terminate(); rc=child.wait(timeout=10)
                else:
                    try: rc=child.wait(timeout=300)
                    except subprocess.TimeoutExpired:
                        outcome='TIME_LIMIT'; child.terminate(); rc=child.wait(timeout=10)
            if outcome=='UNKNOWN': outcome='EXPECTED_INTERRUPTION' if rehearse and rc==23 else ('PASS' if rc==0 else 'FAILED_ATTEMPT')
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            try: child.wait(timeout=10)
            except subprocess.TimeoutExpired: child.kill(); child.wait()
        for sig,handler in old.items(): signal.signal(sig,handler)
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu=(after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime)
        receipt=dict(label=label,utc=now(),outcome=outcome,exit=child.returncode if child else None,collected=child is not None and child.returncode is not None,worker_cpu=cpu,supervisor_cpu=time.process_time()-self0,wall_seconds=time.monotonic()-wall,forwarded=forwarded,descendants=0,log=str(log.relative_to(BASE)),log_pin=digest(log))
        append(LOG,receipt); checkpoint(label+'_after',outcome=outcome)
        print(json.dumps(receipt),flush=True)
    assert outcome in ('PASS','EXPECTED_INTERRUPTION'),outcome
    return receipt

def receipts(): return [json.loads(x) for x in LOG.read_text().splitlines()] if LOG.exists() else []
def compare(a,b,path):
    # Only called after both independently built directories have complete seals.
    checkpoint('compare_'+path.stem)
    records=[]
    for root in (a,b):
        seals=json.loads((root/'SEAL.json').read_bytes())
        for name,pin in seals.items(): assert digest(root/name)==pin
    for name in ('OBJECT.json','DECISION.json','REPORT.md'):
        assert (a/name).read_bytes()==(b/name).read_bytes(),name
        records.append(dict(file=name,**digest(a/name)))
    write(path,dict(status='PASS',complete_bytes=sum(r['bytes'] for r in records),files=records,seal_before_compare=True))
    print(path.read_text(),flush=True)

def budget():
    checkpoint('budget_before_main')
    r=receipts(); measured=sum(x['worker_cpu']+x['supervisor_cpu'] for x in r)
    pilot=sum(x['worker_cpu']+x['supervisor_cpu'] for x in r if x['label'].startswith('pilot'))
    forecast=2*(200+measured+2*pilot+20+2*(len(r)+2))
    physical=0
    for sub in ('controls/A','controls/B','controls_v2/A','controls_v2/B','pilot_A','pilot_B'):
        physical+=json.loads((GEN/sub/'CONSUMER.json').read_bytes())['physical_rows']
    assert physical==60192
    gate=dict(status='PASS' if forecast<600 else 'PILOT_TOO_SLOW',measured_cpu=measured,whole_pilot_cpu=pilot,factor2_cpu_forecast=forecast,preparation_delivery_charge=200,physical_so_far=physical,forecast_total_physical=80256,cpu_cap=600,wall_science_cutoff='2026-11-01T15:27:04Z')
    write(BASE/'BUDGET_GATE.json',gate); print(json.dumps(gate),flush=True)
    assert gate['status']=='PASS'

def main():
    mode=sys.argv[1]
    if mode=='rehearsal': launch(mode,[],True)
    elif mode=='controls': launch(mode,['controls',str(GEN/'controls')])
    elif mode=='controls_v2': launch(mode,['controls',str(GEN/'controls_v2')])
    elif mode in ('pilot_A','pilot_B','main_A','main_B'):
        if mode.startswith('main'): assert json.loads((BASE/'BUDGET_GATE.json').read_bytes())['status']=='PASS'
        launch(mode,['run',mode[-1],str(GEN/mode)])
    elif mode=='pilot_compare':
        compare(GEN/'pilot_A',GEN/'pilot_B',BASE/'PILOT_REBUILD.json')
        launch('pilot_claims',['pilot-claims',str(GEN/'pilot_A'),str(GEN/'pilot_B'),str(BASE/'PILOT_CLAIMS.json')])
    elif mode=='budget': budget()
    elif mode=='main_compare': compare(GEN/'main_A',GEN/'main_B',BASE/'REBUILD.json')
    elif mode=='account':
        r=receipts(); measured=sum(x['worker_cpu']+x['supervisor_cpu'] for x in r)
        physical=sum(json.loads((GEN/sub/'CONSUMER.json').read_bytes())['physical_rows'] for sub in ('controls/A','controls/B','controls_v2/A','controls_v2/B','pilot_A','pilot_B','main_A','main_B'))
        obj=dict(utc=now(),measured_supervised_cpu=measured,preparation_delivery_allowance=200,launch_tail_charge=2*len(r),conservative_inclusive_cpu=measured+200+2*len(r),physical_rows=physical,own_children=len(r),collected=sum(x['collected'] for x in r),descendants=0,startup_stalls=sum(x['outcome']=='STARTUP_STALL' for x in r),relaunches=0,failed_attempts=sum(x['outcome']=='FAILED_ATTEMPT' for x in r))
        assert obj['conservative_inclusive_cpu']<600 and physical<100000
        write(BASE/'RUNTIME_SUMMARY.json',obj); print(json.dumps(obj),flush=True)
    else: raise ValueError(mode)
    checkpoint(mode+'_complete')
if __name__=='__main__': main()
