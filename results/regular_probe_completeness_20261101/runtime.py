"""Serial supervisor: own handles only, cold CPU accounting and stage gates."""
import sys,os,subprocess,resource,time,datetime,json,signal
from pathlib import Path
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=D.parent/'prefix_acceptance_normalizer_20261101/boot754.py'
ENTRY=D/'entry.py'; WORK=D/'worker.py'; R=D/'RUNTIME.json'

def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def usage():
    s=resource.getrusage(resource.RUSAGE_SELF); c=resource.getrusage(resource.RUSAGE_CHILDREN)
    return s.ru_utime+s.ru_stime+c.ru_utime+c.ru_stime
def read(): return json.loads(R.read_text()) if R.exists() else {'launches':[],'measured_cpu':0,'preparation_delivery_charge':60,'relaunches':0}
def write(x): R.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
child=None; forwarded=False
def forward(signum,frame):
    global forwarded
    forwarded=True
    if child is not None and child.poll() is None: child.send_signal(signum)
signal.signal(signal.SIGTERM,forward); signal.signal(signal.SIGINT,forward)

def launch(args,name,interrupt=False):
    global child,forwarded
    ledger=read(); before=usage(); start=time.monotonic(); stamp=utc()
    assert ledger['measured_cpu']+60<600
    out=D/'generated'/f'{name}.stdout'; err=D/'generated'/f'{name}.stderr'
    env=os.environ.copy()
    for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): env[k]='1'
    env.update(TMPDIR=str(D/'generated/tmp'),TMP=str(D/'generated/tmp'),TEMP=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
    forwarded=False
    with out.open('wb') as fo,err.open('wb') as fe:
        child=subprocess.Popen([PY,'-I','-S','-B',str(BOOT),str(ENTRY),str(WORK),*args],stdout=fo,stderr=fe,env=env)
        try:
            if interrupt:
                # Blocking readiness read, not process lookup; known own child.
                for _ in range(20):
                    time.sleep(.05)
                    if 'INTERRUPT_READY' in out.read_text(): break
                else: raise AssertionError('interruption rehearsal failed readiness')
                signal.raise_signal(signal.SIGTERM)
            while True:
                try: code=child.wait(timeout=30); break
                except subprocess.TimeoutExpired:
                    elapsed=time.monotonic()-start
                    if elapsed>=90 and 'STEP819_ENTRY' not in err.read_text():
                        child.terminate(); code=child.wait(timeout=10); break
                    if elapsed>300:
                        child.terminate(); code=child.wait(timeout=10); break
        finally:
            if child.poll() is None:
                child.terminate()
                try: child.wait(timeout=10)
                except subprocess.TimeoutExpired: child.kill(); child.wait()
            code=child.returncode
    cpu=usage()-before; ledger['measured_cpu']+=cpu
    stalled=time.monotonic()-start>=90 and 'STEP819_ENTRY' not in err.read_text() and cpu<1
    receipt={'name':name,'args':args,'start_utc':stamp,'end_utc':utc(),'wall_seconds':time.monotonic()-start,'inclusive_cpu':cpu,'returncode':code,'entry_marker':'STEP819_ENTRY' in err.read_text(),'startup_stall':stalled,'signal_forwarded':forwarded,'collected':True,'worker_descendants':0}
    ledger['launches'].append(receipt); write(ledger); child=None
    if interrupt: assert forwarded and code==-signal.SIGTERM
    else: assert code==0, err.read_text()[-6000:]
    assert ledger['measured_cpu']+60<600
    print(json.dumps(receipt,sort_keys=True),flush=True)
    return cpu

def checkpoint(stage,extra=None):
    p=D/'CHECKPOINTS.json'; x=json.loads(p.read_text()) if p.exists() else []
    x.append({'stage':stage,'utc':utc(),'charged_cpu':read()['measured_cpu']+60,'extra':extra})
    p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')

def main():
    mode=sys.argv[1]
    if mode=='controls':
        attempt=sys.argv[2] if len(sys.argv)>2 else 'controls'
        checkpoint('before_controls',{'attempt':attempt})
        if not any(x['name']=='interruption' and x['collected'] for x in read()['launches']):
            launch(['interrupt',str(D/'generated/interruption')],'interruption',True)
        launch(['controls',str(D/'generated'/attempt)],attempt); checkpoint('controls_complete')
    elif mode=='pilot':
        checkpoint('before_pilot'); start=read()['measured_cpu']; base=D/'generated/pilot'
        launch(['A',str(base/'A'),'pilot'],'pilot_A'); launch(['B',str(base/'B'),'pilot'],'pilot_B')
        launch(['compare',str(base),'pilot'],'pilot_compare'); launch(['pilot_faults',str(base)],'pilot_faults')
        pilot=read()['measured_cpu']-start
        # Full two-route/re-audit/cold consumer chain with conservative ratio.
        # Include pilot fault overhead in extrapolation, plus30CPU delivery.
        forecast=60+read()['measured_cpu']+2*(pilot*(167049/11529)+30)
        gate={'utc':utc(),'pilot_cpu':pilot,'main_to_pilot_rows':167049/11529,'factor':2,'forecast_inclusive_cpu':forecast,'limit':600,'pass':forecast<600}
        (D/'BUDGET_GATE.json').write_text(json.dumps(gate,sort_keys=True,indent=2)+'\n')
        checkpoint('pilot_complete',gate); assert gate['pass'],'INSTRUMENT_WEAK/PILOT_TOO_SLOW'
    elif mode=='main':
        gate=json.loads((D/'BUDGET_GATE.json').read_text()); assert gate['pass']
        assert (D/'CONTROLS.json').exists() and (D/'PILOT_FAULTS.json').exists()
        checkpoint('before_main',gate); base=D/'generated/main'
        launch(['A',str(base/'A'),'main'],'main_A'); checkpoint('primary_sealed')
        launch(['B',str(base/'B'),'main'],'main_B'); checkpoint('independent_sealed_before_comparison')
        launch(['compare',str(base),'main'],'main_compare'); checkpoint('validation_complete')
    else: raise ValueError(mode)

if __name__=='__main__': main()
