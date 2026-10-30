"""Resume unchanged sealed pilot after declared reader-only amendment.
Also supports replay in a new empty destination from the same pinned books.
"""
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[n]='1'
sys.dont_write_bytecode=True
import factory as F
import measurement as M
import pipeline as P
import run as R
import transport as T
OWN=Path(__file__).resolve().parent

def verify():
    R.verify_freeze()
    z=json.loads((OWN/'TRANSPORT_FREEZE.json').read_bytes())
    for pin in z['pins']:P.equal(P.digest(OWN/pin['path']),{k:pin[k] for k in ('bytes','sha256')},'reader-only amendment pins')
    assert z['status']=='PASS'
    P.selected_history=T.selected_history

def replay(name):
    verify()
    assert name and all(c.isalnum() or c in '_-' for c in name)
    dest=OWN/'generated'/name
    P.clock('fresh empty replay before independent full factory')
    qs,ss,check=P.construct(dest,F.HISTORICAL_IDS,F.Books())
    cmp=P.compare_history(dest,qs,ss,F.HISTORICAL_IDS,full=True)
    inv=P.deterministic_rebuild(OWN/'generated/reconstruction_a',dest)
    print(json.dumps(dict(status='MATCH',actual_files=inv['actual_files'],groups=8)))
    P.clock('fresh empty replay checkpoint')

def main():
    if len(sys.argv)>1:replay(sys.argv[1]);return
    verify();start=time.monotonic();timings={}
    try:
        P.clock('sealed pilot resume before selected historical comparison')
        dest=OWN/'generated/pilot';P.verify_seal(dest)
        qs=P.rows(dest/'packets.jsonl');ss=P.rows(dest/'scores.jsonl');ids=F.HISTORICAL_IDS[:2]
        # Revalidate the unchanged sealed factory product and repeat identical
        # precomparison physical/reporter perturbations in a fresh owned path.
        P.validate(qs,ss,ids,F.Books())
        instrument=OWN/'generated/pilot_amended_instrument';instrument.mkdir(exist_ok=False)
        t=time.monotonic();instruments=R.pilot_instruments(instrument,qs,ss,ids,F.Books())
        comparison=P.compare_history(dest,qs,ss,ids)
        initial=P.rows(OWN/'CLOCK.jsonl')
        before=next(z for z in initial if z['stage']=='pilot before independent source/key/physical generation')['charged_awake_seconds']
        seal=next(z for z in initial if z['stage']=='pilot generation/seal checkpoint: historical payloads still unopened')['charged_awake_seconds']
        timings['pilot_factory_seconds']=seal-before
        timings['pilot_instruments_comparison_seconds']=time.monotonic()-t
        timings['pilot_measured_work_seconds']=timings['pilot_factory_seconds']+timings['pilot_instruments_comparison_seconds']
        P.save(OWN/'PILOT.json',dict(status='MATCH',comparison=comparison,instruments=instruments,reader_only_amendment=True,unchanged_seal=P.digest(dest/'SEAL.json'),timings=timings))
        c=P.clock('pilot matched checkpoint / remaining-work feasibility gate')
        dev=json.loads((OWN/'DEVELOPMENT_FINAL.json').read_bytes())
        rate=max(timings['pilot_measured_work_seconds']/2,dev['elapsed_seconds']/9)
        forecast=dict(measured_pilot_seconds=timings['pilot_measured_work_seconds'],development_seconds=dev['elapsed_seconds'],conservative_seconds_per_group=rate,remaining_factory_groups=16,remaining_factory_recount_rebuild_seconds=16*rate,doubled_plus_reserve=32*rate+1200,remaining_awake_seconds=c['remaining_seconds'])
        forecast['advance']=forecast['doubled_plus_reserve']<c['remaining_seconds'];P.save(OWN/'FEASIBILITY.json',forecast)
        if not forecast['advance']:raise P.Incomplete('twice measured remaining factory/recount/rebuild plus reserve does not fit')
        verify();P.clock('eight fixed NAT before independent reconstruction')
        t=time.monotonic();a=OWN/'generated/reconstruction_a'
        qa,sa,va=P.construct(a,F.HISTORICAL_IDS,F.Books())
        P.clock('eight fixed NAT generated and sealed checkpoint')
        ca=P.compare_history(a,qa,sa,F.HISTORICAL_IDS,full=True);timings['full_a_seconds']=time.monotonic()-t
        P.clock('eight fixed NAT exact comparison checkpoint')
        verify();P.clock('second empty destination before independent full reconstruction')
        t=time.monotonic();b=OWN/'generated/reconstruction_b'
        qb,sb,vb=P.construct(b,F.HISTORICAL_IDS,F.Books())
        P.clock('second full factory/seal checkpoint')
        cb=P.compare_history(b,qb,sb,F.HISTORICAL_IDS,full=True)
        rebuilt=P.deterministic_rebuild(a,b);timings['full_b_seconds']=time.monotonic()-t
        timings['post_reader_amendment_research_seconds']=time.monotonic()-start
        P.save(OWN/'COMPARISON.json',ca);P.save(OWN/'REBUILD.json',rebuilt);P.save(OWN/'TIMINGS.json',timings)
        c=P.summary(sa)
        P.save(OWN/'RESULT.json',dict(status='MATCH',groups=8,physical_fields_exact=32,characters=8216,bodies=72,validation=va,comparison=ca,rebuild_actual_files=rebuilt['actual_files'],E8_median=c['E8']['median'],S2_median=c['S2']['median'],joint=c['joint'],shared_measurement_limitation=True,original_398_outcome='FAILED_CONTROL unchanged',no_unknown_readable_text=True,reader_only_amendment=True))
        P.clock('all original replays and second empty reconstruction checkpoint')
    except (P.Discrepancy,P.Incomplete,FileNotFoundError,subprocess.TimeoutExpired) as e:
        status='DISCREPANCY' if isinstance(e,P.Discrepancy) else 'INCOMPLETE'
        z=dict(status=status,trace=e.trace if isinstance(e,P.Discrepancy) else str(e),no_after_comparison_factory_or_score_tuning=True,no_remaining_historical_ids_after_mismatch=True,elapsed_seconds=time.monotonic()-start)
        P.save(OWN/'RESULT.json',z);P.clock('stop checkpoint '+status);print(json.dumps(z))
if __name__=='__main__':main()
