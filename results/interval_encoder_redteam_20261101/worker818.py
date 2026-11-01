print('WORKER_818',flush=True)
import sys,json,signal,time,hashlib
from pathlib import Path
from datetime import datetime,timezone
import pipeline818 as P
import rational_a818 as A
import consumer818 as C
import controls818 as T
import meter818 as meter
D=Path(__file__).resolve().parent
def checkpoint(stage,data):
    (D/f'CHECKPOINT_{stage}.json').write_bytes(P.serial({'utc':datetime.now(timezone.utc).isoformat(),'stage':stage,**data}))
mode=sys.argv[1]
def record_labels():
    # Registered before any mode: failed attempts retain their emission costs too.
    path=D/f'LABELS_{mode}_{sys.argv[2] if mode=="hold" and len(sys.argv)>2 else "attempt"}.json'
    if path.exists(): raise RuntimeError('label receipt reuse')
    path.write_bytes(P.serial({'mode':mode,'labels':meter.COUNT,'prior':meter.PRIOR,'total':meter.PRIOR+meter.COUNT}))
import atexit
atexit.register(record_labels)
if mode=='hold':
    signal.signal(signal.SIGTERM,lambda sig,frame:sys.exit(143))
    print('READY_818',flush=True); signal.pause()
elif mode=='controls':
    result=T.controls(sys.argv[2]); checkpoint('controls',result); print(result,flush=True)
elif mode=='pilot':
    start=time.process_time(); result=T.pilot(sys.argv[2],sys.argv[3]); elapsed=time.process_time()-start
    # Full prior inclusive CPU plus twice all main/rebuild/consumer allocation and delivery.
    receipts=[json.loads(p.read_bytes()) for p in D.glob('RUNTIME_*.json')]
    prior=sum(r['inclusive_cpu_seconds'] for r in receipts)
    controls=json.loads((D/'RUNTIME_controls.json').read_bytes())['child_cpu_seconds']
    # Controls include two full builds and 25 full-domain/consumer scans, exceeding main's two.
    forecast=30+prior+2*(controls+elapsed+10)+60
    awake=time.monotonic()-float(json.loads((D/'START.json').read_text())['monotonic'])
    passed=forecast<600 and awake+1800+2*(controls+elapsed+10)<10800
    data={'verdict':'PASS' if passed else 'PILOT_TOO_SLOW','inclusive_cpu_forecast':forecast,
          'pilot_cpu_seconds':elapsed,'prior_inclusive_cpu':prior,'awake_seconds':awake,
          'factor':2,'delivery_reserve_seconds':1800,'rows':result['full_domain_rows'],
          'planted_faults_detected':len(result['planted_faults'])}
    checkpoint('pilot',data); print(data,flush=True)
    if not passed: raise SystemExit(2)
elif mode in ('main_a','main_b'):
    assert json.loads((D/'CHECKPOINT_pilot.json').read_bytes())['verdict']=='PASS'
    assert not (D/f'CHECKPOINT_{mode}.json').exists()
    cat=P.build(A) if mode=='main_a' else C.build_b()
    bundle=P.finish(cat,A) if mode=='main_a' else C.finish_b(cat)
    manifest=P.save(bundle,sys.argv[2]); checkpoint(mode,{'manifest':manifest,'rows':len(cat['rows'])})
    print({'stage':mode,'seal':manifest},flush=True)
elif mode=='compare':
    left,right=map(Path,sys.argv[2:4]); differences=[]; count=0; files={}
    for filename in ('CATALOGUE.json','SUMMARY.json','DECISION.json','REPORT.md'):
        a=(left/filename).read_bytes(); b=(right/filename).read_bytes(); count+=len(a)
        files[filename]={'bytes':len(a),'sha256':hashlib.sha256(a).hexdigest(),'equal':a==b}
        if a!=b: differences.append(filename)
    cat=json.loads((left/'CATALOGUE.json').read_bytes()); truth=json.loads((right/'CATALOGUE.json').read_bytes())
    bundle={'catalogue':cat,'summary':json.loads((left/'SUMMARY.json').read_bytes()),
            'decision':json.loads((left/'DECISION.json').read_bytes()),'report':(left/'REPORT.md').read_bytes(),
            'parsed':P.parse((left/'REPORT.md').read_bytes())}
    result=C.consume(bundle,truth)
    data={'files':files,'compared_bytes':count,'differences':differences,'consumer':result,
          'verdict':'REPLICATION_COMPLETE' if not differences and result['verdict']=='PASS' else 'SCOPED_CORRECTION'}
    checkpoint('compare',data); print(data,flush=True)
else: raise ValueError(mode)
