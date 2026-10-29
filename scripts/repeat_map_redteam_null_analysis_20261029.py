"""Fresh null matching starts and diagnostics under the frozen stricter thresholds."""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[key]='1'
import datetime as dt
import hashlib
import json
import pathlib
import sys
import numpy as np
from scipy.optimize import linear_sum_assignment
from selection_matched_families_diagnostics_20261028 import diagnostic
from repeat_map_redteam_rebuild_20261029 import checkpoint,ROOT,OUT
GEN=OUT/'generated'
OPEN=[24,24,24,5,9,5,20,20,20]
BLOCKS=[(6,67,7,70,34),(7,33,8,32,33),(7,67,8,65,33),(1,28,2,33,28),(6,67,8,68,30)]
def put(path,x):path.write_text(json.dumps(x,indent=2)+'\n')
def prepare():
    checkpoint('2_before_null_preparation')
    data=json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    names=sorted(data,key=lambda n:data[n]['engine_id'])
    S=[data[n]['values'][1:] for n in names]
    put(GEN/'NULL_INPUT.json',S)
    opening=[set(range(o+1)) for o in OPEN];blocks=[set() for _ in S]
    for i,a,j,b,n in BLOCKS:
        blocks[i].update(range(a,a+n));blocks[j].update(range(b,b+n))
    total=np.array([np.bincount(x,minlength=83) for x in S])
    op=np.array([np.bincount([x[t] for t in opening[i]],minlength=83) for i,x in enumerate(S)])
    bc=np.array([np.bincount([x[t] for t in blocks[i]-opening[i]],minlength=83) for i,x in enumerate(S)])
    allowed=np.all(bc[:,:,None]<=(total-op)[:,None,:],axis=0)
    for i,x in enumerate(S):
        for t in range(1,len(x)):
            if t-1 in opening[i] and t in blocks[i]-opening[i]:allowed[x[t],x[t-1]]=False
            if t in opening[i] and t-1 in blocks[i]-opening[i]:allowed[x[t-1],x[t]]=False
    assert allowed.diagonal().all()
    starts=[list(range(83))]
    for chain in range(1,8):
        cost=np.random.default_rng(202610290201+chain*1009).random((83,83));cost[~allowed]=-1e9
        a,b=linear_sum_assignment(cost,maximize=True)
        assert np.array_equal(a,np.arange(83)) and allowed[a,b].all()
        starts.append(b.tolist())
    put(GEN/'NULL_STARTS.json',{'allowed':allowed.astype(int).tolist(),'starts':starts})
    put(GEN/'pilot_config.json',dict(chains=4,burn=65536,thin=1024,draws=1024,seed_offset=100000000,budget_seconds=500))
    put(OUT/'NULL_DESIGN.json',{'allowed_edges':int(allowed.sum()),'start_distances':[[sum(a!=b for a,b in zip(x,y)) for y in starts] for x in starts],
        'target':'uniform feasible common block relabeling P then uniform allowed exact-count residual conditional on P; not uniform final packets',
        'sampler':'unchanged step60 Sampler with symmetric transposition and arbitrary cycle proposals; matching space connected; self loops; no finite-time mixing guarantee',
        'historical_consultation_after_stage1_seal':True,'main_draw_length_selection':'pilot runtime and changed-position diagnostics only; no tail-based stopping'})
    checkpoint('2_after_null_preparation')

def summarize(phase):
    checkpoint('2_'+phase+'_before_diagnostics')
    completion=json.loads((OUT/('NULL_'+phase.upper()+'_COMPLETION.json')).read_text())
    cfg=completion['config'];rows=[json.loads(s) for s in (GEN/(phase+'_trace.jsonl')).read_text().splitlines()]
    assert [(q['chain'],q['draw']) for q in rows]==[(c,d) for c in range(cfg['chains']) for d in range(cfg['draws'])]
    ds={};hist={}
    for k in ['not_fully_linked_count','wholly_unlinked_count','total_self','changed_positions']:
        a=np.array([q[k] for q in rows]).reshape(cfg['chains'],cfg['draws'])
        ds[k]=diagnostic(a);ds[k]['constant']=bool(np.ptp(a)==0)
        ds[k]['strict_pass']=bool(not ds[k]['constant'] and ds[k]['Rhat']<=1.01 and ds[k]['bulk_ESS']>=400)
        vals,counts=np.unique(a,return_counts=True);hist[k]={str(int(x)):int(y) for x,y in zip(vals,counts)}
    passed=all(d['strict_pass'] for d in ds.values())
    N=len(rows);endpoints=[]
    for name,obs in [('not_fully_linked_count',5),('wholly_unlinked_count',1)]:
        ex=sum(q[name]>=obs for q in rows);p=(1+ex)/(N+1)
        endpoints.append(dict(endpoint=name,observed=obs,exceedances=ex,N=N,raw_p=p,corrected_p=min(1,2*p),smallest_attainable_corrected_p=2/(N+1),certified=passed))
    result={'phase':phase,'certification':'PASS' if passed else 'UNCERTIFIED','diagnostics':ds,'null_histograms':hist,'endpoints':endpoints,'completion':completion,
            'constant_rule':'historical diagnostic numerical convention Rhat1 ESSN is shown but constant trace does not certify this run',
            'qualification':'empirical rank/folded split Rhat and bulk ESS; no finite-time stationarity proof; known Eye results, not a holdout'}
    result['certification_scope']='Empirical mixing thresholds only; administrative allocation compliance is reported separately.'
    result['stage2_original_allocation_compliant']=not completion.get('stage2_allocation_overrun_disclosed',False)
    if completion.get('stage2_allocation_overrun_disclosed',False):
        result['protocol_departure']='Two owner-reported model/network interruptions made the executor-allocated4000s stage2 timebox unattainable. Identical fixed draws resumed after a prospectively hashed recovery amendment within the owner10800s task cap. No draw settings, seeds, sample count, endpoints or diagnostics changed; no untouched full-protocol claim.'
    put(OUT/('NULL_PILOT.json' if phase=='pilot' else 'NULL_CERT.json'),result)
    if phase=='pilot':
        # Frozen runtime-only projection. Pilot is discarded from production.
        seconds_per_draw=completion['seconds']/N
        target=4096
        while target>=1024 and seconds_per_draw*(8*target)*1.1>3300:target//=2
        if target<1024:raise RuntimeError('main null cannot fit frozen runtime budget')
        config=dict(chains=8,burn=262144,thin=1024,draws=target,seed_offset=200000000,budget_seconds=3400)
        put(GEN/'main_config.json',config)
        put(OUT/'NULL_MAIN_FREEZE.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'pilot_seconds_per_draw':seconds_per_draw,'selected':config,'rule':'largest power-of-two <=4096 projected <=3300 seconds with10% overhead; pilot discarded','pilot_changed_diagnostics':ds['changed_positions']})
    checkpoint('2_'+phase+'_after_diagnostics')
    print(json.dumps({'phase':phase,'status':result['certification'],'diagnostics':ds,'endpoints':endpoints},indent=2))
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:summarize(sys.argv[1])
