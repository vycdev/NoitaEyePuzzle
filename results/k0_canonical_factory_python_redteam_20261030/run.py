"""Frozen pilot, fixed eight-NAT replay and second empty factory reconstruction."""
import copy
import datetime as dt
import hashlib
import json
import os
import sys
import subprocess
import time
from pathlib import Path
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name]='1'
sys.dont_write_bytecode=True
import factory as F
import measurement as M
import pipeline as P
OWN=Path(__file__).resolve().parent
IMPL=['factory.py','measurement.py','shared_detector.cjs','contract.py','pipeline.py','development.py','supplement.py','run.py']

def implementation_pins():return [dict(path=n,**P.digest(OWN/n)) for n in IMPL]
def freeze():
    P.clock('before complete-route pre-pilot freeze')
    assert json.loads((OWN/'DEVELOPMENT_FINAL.json').read_bytes())['status']=='PASS'
    assert json.loads((OWN/'SUPPLEMENT.json').read_bytes())['status']=='PASS'
    if (OWN/'PIPELINE_FREEZE.json').exists():raise P.Incomplete('pipeline already frozen; never overwrite')
    z=dict(utc=P.now().isoformat(),before_historical_payload_access=True,implementation=implementation_pins(),contract=P.digest(OWN/'CONTRACT.json'),development=P.digest(OWN/'DEVELOPMENT_FINAL.json'),supplement=P.digest(OWN/'SUPPLEMENT.json'),pilot_ids=F.HISTORICAL_IDS[:2],full_ids=F.HISTORICAL_IDS,comparison='exact full named source/key/cipher projection and all keyed scores, predetermined canonical fields; first substantive mismatch stops',delivery_reserve=1200,cap=14400)
    P.save(OWN/'PIPELINE_FREEZE.json',z)
    P.clock('complete-route freeze checkpoint')

def verify_freeze():
    z=json.loads((OWN/'PIPELINE_FREEZE.json').read_bytes())
    P.equal(z['implementation'],implementation_pins(),'frozen implementation pins')
    P.equal(z['contract'],P.digest(OWN/'CONTRACT.json'),'contract freeze')

def pilot_instruments(dest,qs,ss,ids,books):
    d=dest/'instruments';d.mkdir()
    out=[]
    for name in ('output','order'):
        bad=copy.deepcopy(qs);bs=copy.deepcopy(ss)
        if name=='output':bad[0]['S'][0][-1]=(bad[0]['S'][0][-1]+1)%83
        else:bad[0],bad[1]=bad[1],bad[0];bs[0],bs[1]=bs[1],bs[0]
        try:P.validate(bad,bs,ids,books)
        except P.Discrepancy as e:physical=e.trace
        else:raise AssertionError('pilot physical/ordered validator accepted '+name)
        try:P.compare_rows(bad,bs,qs,ss,ids)
        except P.Discrepancy as e:reporter=e.trace
        else:raise AssertionError('pilot reporter accepted '+name)
        out.append(dict(injected=name,physical_detected=True,physical_trace=physical,reporter_detected=True,reporter_trace=reporter))
        P.save(d/(name+'.json'),out[-1])
        (d/(name+'.md')).write_text(P.scientific_report('DISCREPANCY',bad,bs,dict(status='DISCREPANCY')))
    return out

def main():
    if len(sys.argv)>1 and sys.argv[1]=='freeze':freeze();return
    verify_freeze();timings={};start=time.monotonic()
    try:
        P.clock('pilot before independent source/key/physical generation')
        t=time.monotonic();books=F.Books();ids=F.HISTORICAL_IDS[:2]
        dest=OWN/'generated/pilot'
        qs,ss,check=P.construct(dest,ids,books)
        P.clock('pilot generation/seal checkpoint: historical payloads still unopened')
        instruments=pilot_instruments(dest,qs,ss,ids,books)
        P.clock('pilot before selected NAT comparison')
        comparison=P.compare_history(dest,qs,ss,ids)
        timings['pilot_seconds']=time.monotonic()-t
        P.save(OWN/'PILOT.json',dict(status='MATCH',comparison=comparison,validation=check,instruments=instruments,seconds=timings['pilot_seconds']))
        c=P.clock('pilot matched checkpoint / remaining-work feasibility gate')
        # Full eight reconstruction (includes pilot) plus second full eight,
        # independent validation/recounts/reporting included in measured rate.
        dev=json.loads((OWN/'DEVELOPMENT_FINAL.json').read_bytes())
        per_group=max(timings['pilot_seconds']/2,dev['elapsed_seconds']/9)
        estimated_remaining=16*per_group
        forecast=dict(measured_pilot_seconds=timings['pilot_seconds'],development_seconds=dev['elapsed_seconds'],conservative_seconds_per_group=per_group,remaining_factory_groups=16,remaining_factory_recount_rebuild_seconds=estimated_remaining,doubled_plus_reserve=2*estimated_remaining+1200,remaining_awake_seconds=c['remaining_seconds'])
        forecast['advance']=forecast['doubled_plus_reserve']<c['remaining_seconds'];P.save(OWN/'FEASIBILITY.json',forecast)
        if not forecast['advance']:raise P.Incomplete('twice measured remaining factory/recount/rebuild plus delivery reserve does not fit')
        verify_freeze();P.clock('eight fixed NAT before reconstruction')
        t=time.monotonic();a=OWN/'generated/reconstruction_a'
        qa,sa,va=P.construct(a,F.HISTORICAL_IDS,F.Books())
        P.clock('eight fixed NAT generated and sealed checkpoint')
        ca=P.compare_history(a,qa,sa,F.HISTORICAL_IDS,full=True)
        timings['full_a_seconds']=time.monotonic()-t
        P.clock('eight fixed NAT matched source/key/physical/score/summary checkpoint')
        verify_freeze();P.clock('second empty destination before full reconstruction')
        t=time.monotonic();b=OWN/'generated/reconstruction_b'
        qb,sb,vb=P.construct(b,F.HISTORICAL_IDS,F.Books())
        P.clock('second factory reconstruction/seal checkpoint')
        cb=P.compare_history(b,qb,sb,F.HISTORICAL_IDS,full=True)
        replay=P.deterministic_rebuild(a,b)
        timings['full_b_seconds']=time.monotonic()-t
        P.save(OWN/'COMPARISON.json',ca);P.save(OWN/'REBUILD.json',replay)
        timings['research_runtime_seconds']=time.monotonic()-start
        P.save(OWN/'TIMINGS.json',timings)
        P.save(OWN/'RESULT.json',dict(status='MATCH',groups=8,physical_fields_exact=32,characters=8216,bodies=72,validation=va,comparison=ca,rebuild_actual_files=replay['actual_files'],E8_median=P.summary(sa)['E8']['median'],S2_median=P.summary(sa)['S2']['median'],joint=P.summary(sa)['joint'],shared_measurement_limitation=True,original_398_outcome='FAILED_CONTROL unchanged',no_unknown_readable_text=True))
        P.clock('all eight original replays and second empty rebuild checkpoint')
    except (P.Discrepancy,P.Incomplete,FileNotFoundError,subprocess.TimeoutExpired) as e:
        status='DISCREPANCY' if isinstance(e,P.Discrepancy) else 'INCOMPLETE'
        z=dict(status=status,trace=e.trace if isinstance(e,P.Discrepancy) else str(e),no_after_comparison_tuning=True,no_remaining_historical_ids_after_mismatch=True,elapsed_seconds=time.monotonic()-start)
        P.save(OWN/'RESULT.json',z);P.clock('stop checkpoint '+status)
        print(json.dumps(z),flush=True)
        return
if __name__=='__main__':main()
