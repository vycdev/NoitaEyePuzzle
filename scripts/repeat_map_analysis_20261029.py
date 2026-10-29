"""Repeat-map null preparation, diagnostics and corpus counting; no text fitting."""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[key]='1'
import datetime as dt
import hashlib
import json
import pathlib
import sys
import time
import numpy as np
from scipy.optimize import linear_sum_assignment
from selection_matched_families_diagnostics_20261028 import diagnostic

ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'results/repeat_map_20261029'
GEN=OUT/'generated'
SEED=202610290138
OPEN=[24,24,24,5,9,5,20,20,20]
MAPS=[(6,67,7,70,34),(7,33,8,32,33),(7,67,8,65,33),(1,28,2,33,28),(6,67,8,68,30)]
def read(p):return json.loads(p.read_text())
def put(name,x):
    with (OUT/name).open('x') as f:json.dump(x,f,indent=2);f.write('\n')
def clock(stage):
    b=read(OUT/'CLOCK_BASE.json');now=dt.datetime.now(dt.timezone.utc)
    e=max(b['charged_before_anchor_s']+(time.monotonic_ns()-b['anchor_monotonic_ns'])/1e9,(now-dt.datetime.fromisoformat(b['start_utc'])).total_seconds())
    row=dict(stage=stage,utc=now.isoformat(),elapsed_awake_s=e,remaining_s=10800-e)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    if e>=10800:raise TimeoutError('three-hour cap')
    print(json.dumps(row),flush=True)
    return row
def prepare():
    clock('stage3_matching_starts_start');s=read(GEN/'EYE_INPUT.json')
    opening=[set(range(o+1)) for o in OPEN];blocks=[set() for _ in s]
    for i,a,j,b,n in MAPS:blocks[i].update(range(a,a+n));blocks[j].update(range(b,b+n))
    total=np.array([np.bincount(x,minlength=83) for x in s]);op=np.array([np.bincount([x[t] for t in opening[i]],minlength=83) for i,x in enumerate(s)])
    bc=np.array([np.bincount([x[t] for t in blocks[i]-opening[i]],minlength=83) for i,x in enumerate(s)])
    allowed=np.all(bc[:,:,None]<=(total-op)[:,None,:],axis=0)
    for i,x in enumerate(s):
        for t in range(1,len(x)):
            if t-1 in opening[i] and t in blocks[i]-opening[i]:allowed[x[t],x[t-1]]=False
            if t in opening[i] and t-1 in blocks[i]-opening[i]:allowed[x[t-1],x[t]]=False
    assert allowed.diagonal().all();starts=[list(range(83))]
    for chain in range(1,4):
        cost=np.random.default_rng(SEED+110000000+chain*1009).random((83,83));cost[~allowed]=-1e9
        a,b=linear_sum_assignment(cost,maximize=True);assert np.array_equal(a,np.arange(83)) and allowed[a,b].all();starts.append(b.tolist())
    (GEN/'NULL_STARTS.json').write_text(json.dumps(dict(allowed=allowed.astype(int).tolist(),starts=starts))+'\n')
    put('NULL_DESIGN.json',dict(allowed_edges=int(allowed.sum()),start_distances=[[sum(a!=b for a,b in zip(x,y)) for y in starts] for x in starts],target='Uniform feasible common block relabelling P, then uniform no-double residual conditional on P; not uniform over final packets.',sampler='Unchanged step60 Sampler; symmetric transpositions/cycles, connected matching space and self loops; no finite-time mixing proof.',seed=SEED,chains=4,draws=2048,burn=65536,thin=256))
    clock('stage3_matching_starts_complete')
def diagnostics():
    clock('stage3_diagnostics_start');rows=[json.loads(s) for s in (GEN/'SELF_NULL.jsonl').read_text().splitlines()]
    assert [(q['chain'],q['draw']) for q in rows]==[(c,d) for c in range(4) for d in range(2048)]
    ds={};hist={}
    for k in ['non_implied','total_self','changed']:
        a=np.array([q[k] for q in rows]).reshape(4,2048);ds[k]=diagnostic(a);ds[k]['constant']=bool(np.ptp(a)==0)
        v,c=np.unique(a,return_counts=True);hist[k]={str(int(x)):int(y) for x,y in zip(v,c)}
    # Historical diagnostic is stricter than the frozen bulk-only rule: retain tails too.
    passed=all(d['Rhat']<=1.05 and d['bulk_ESS']>=400 for d in ds.values())
    eye=read(OUT/'SELF_OBSERVED.json');obs=eye['non_implied'];exceed=sum(q['non_implied']>=obs for q in rows);p=(1+exceed)/8193
    # Four observed windows extend already implied cores. Do not call these new
    # independent structures. The stored null count upper-bounds wholly unlinked
    # hits, giving a conservative descriptive check without a new tuned scan.
    genuine=eye['completely_unlinked'];gex=sum(q['non_implied']>=genuine for q in rows);gp=(1+gex)/8193
    put('SELF_ISOMORPHS.json',dict(status='COMPLETE',observed=eye,null_n=8192,exceedances=exceed,raw_p=p,corrected_p=p,smallest_attainable_corrected_p=1/8193,correction='One frozen global count endpoint scans all lags and windows; no individually calibrated p-values.',certification='PASS' if passed else 'UNCERTIFIED',diagnostics=ds,null_histograms=hist,qualification='Empirical ESS/Rhat, not a stationarity proof; constant endpoints use historical ESS=N convention and are flagged; null preserves A-E, not all eighteen passages.',novelty_sensitivity=dict(wholly_unlinked_observed=genuine,null_superset_exceedances=gex,conservative_descriptive_p=gp,rule='Post-observation interpretive safeguard, not a new frozen endpoint: use the original null non-implied count, a pointwise upper bound on wholly unlinked hits. Four core extensions are not independent discoveries. No significance claim beyond the frozen statistic.'),sampling=read(OUT/'NULL_COMPLETION.json')))
    clock('stage3_complete');print(json.dumps(dict(observed=obs,p=p,certified=passed,diagnostics=ds)))
if __name__=='__main__':{'prepare':prepare,'diagnostics':diagnostics}[sys.argv[1]]()
