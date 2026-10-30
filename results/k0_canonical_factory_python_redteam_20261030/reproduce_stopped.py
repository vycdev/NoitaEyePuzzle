"""Reproduce the stopped result without generating the six unrun historical IDs.
Only the nine development IDs and the same two pilot IDs are rebuilt. Historical
comparison is restricted to first EN packet and stops again before H/scores.
"""
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[n]='1'
sys.dont_write_bytecode=True
import factory as F
import pipeline as P
import run as R
import transport as T
OWN=Path(__file__).resolve().parent

def main():
    name=sys.argv[1] if len(sys.argv)==2 else ''
    if not name or not all(c.isalnum() or c in '_-' for c in name):raise SystemExit('Provide one new owned output name')
    dest=OWN/'generated'/name
    if dest.exists():raise SystemExit('Destination already exists')
    dest.mkdir();start=time.monotonic();R.verify_freeze()
    z=json.loads((OWN/'TRANSPORT_FREEZE.json').read_bytes())
    for pin in z['pins']:P.equal(P.digest(OWN/pin['path']),{k:pin[k] for k in ('bytes','sha256')},'reader pins')
    ids=list(range(410000000,410000009));a=dest/'development_a';b=dest/'development_b'
    q,s,_=P.construct(a,ids,F.Books(),'development');P.finish_comparison(a,q,s,P.compare_rows(q,s,q,s,ids))
    qq,ss,_=P.construct(b,ids,F.Books(),'development');P.finish_comparison(b,qq,ss,P.compare_rows(qq,ss,q,s,ids))
    rebuild=P.deterministic_rebuild(a,b)
    expected=json.loads((OWN/'DEVELOPMENT_FINAL.json').read_bytes())['empty_rebuild']['inventory']
    P.equal(rebuild['inventory'],expected,'frozen final development inventory')
    pilot=dest/'pilot';qp,sp,_=P.construct(pilot,F.HISTORICAL_IDS[:2],F.Books())
    expected=json.loads((OWN/'PILOT_PRODUCT_SEAL.json').read_bytes())
    P.equal(json.loads((pilot/'SEAL.json').read_bytes()),expected,'unchanged sealed pilot factory products')
    hq=T.selected_history(P.PROD/'generated/pilot/packets.jsonl',[398100006])
    # Intentionally no historical score read: the frozen comparator must stop
    # at Q before any H/score access. A sentinel supplies identity only.
    try:P.compare_rows(qp[:1],sp[:1],hq,[dict(trial=398100006)],[398100006])
    except P.Discrepancy as e:
        expected=json.loads((OWN/'RESULT.json').read_bytes())['trace']
        P.equal(e.trace,expected,'same retained stop')
        P.save(dest/'RESULT.json',dict(status='DISCREPANCY',expected_stop=True,trace=e.trace,development_rebuild_files=rebuild['actual_files'],historical_groups_generated=2,historical_physical_compared=1,remaining_historical_ids_generated=0,seconds=time.monotonic()-start))
        print(json.dumps(dict(status='DISCREPANCY',expected_stop=True,physical_matched=1,out_of_requested=8)))
    else:raise AssertionError('frozen stop disappeared; do not regrade or continue')
if __name__=='__main__':main()
