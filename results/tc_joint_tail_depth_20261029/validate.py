"""Independent computational audit of the stopped step200 pilot; no Eye queries."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import sys
sys.dont_write_bytecode=True
import collections
import hashlib
import itertools
import json
import math
from pathlib import Path
import numpy as np
import depth as D
import study as S


def independent_vector(arrays):
    opening=(24,24,24,5,9,5,20,20,20)
    hist=np.array([np.bincount(a[o:],minlength=83) for a,o in zip(arrays,opening)])
    ns=hist.sum(axis=1); N=int(ns.sum()); pooled=hist.sum(axis=0)
    b=float(np.sum((pooled-N/83)**2/(N/83)))
    centered=hist-ns[:,None]/83
    c6=float(83/N*(np.sum(centered.sum(axis=0)**2)-np.sum(centered**2)))
    h=np.zeros(64,dtype=int); o=np.zeros(64,dtype=int)
    for i,j in itertools.combinations(range(9),2):
        n=min(len(arrays[i]),len(arrays[j])); a=np.array(arrays[i][:n]); z=np.array(arrays[j][:n])
        unequal=np.flatnonzero(a!=z)
        if not len(unequal) or unequal[0]==0:continue
        d=int(unequal[0]); same=(a==z)[d+1:d+65]
        h[:len(same)]+=same; o[:len(same)]+=1
    boundaries=(0,4,8,16,32,64)
    c=np.array([h[a:z].sum() for a,z in zip(boundaries,boundaries[1:])])
    opp=np.array([o[a:z].sum() for a,z in zip(boundaries,boundaries[1:])])
    total=int(c[:4].sum())
    if total==0 or np.any(opp[:4]==0):return [b,total,c6,None,*([None]*4)]
    x=np.array([2.5,6.5,12.5,24.5]); weights=np.sqrt(opp[:4])
    design=np.column_stack([np.ones(4),x])*weights[:,None]
    slope=float(np.linalg.lstsq(design,np.log((c[:4]+.5)/opp[:4])*weights,rcond=None)[0][1])
    early=float(c[0]/opp[0]/(c[1:4].sum()/opp[1:4].sum())) if c[1:4].sum() else None
    flat=float(c[3]/opp[3]/(c[1:3].sum()/opp[1:3].sum())) if c[1:3].sum() else None
    ratio=early/flat if early is not None and flat else math.inf if early and flat==0 else None
    return [b,total,c6,float((c[0]+c[1])/total),float(c[0]/total),float(c[3]/total),slope,ratio]


def hand_depth(reference,queries):
    # Explicit comparison ranks and direct inverse, separate from rankdata,
    # searchsorted, numpy.cov and the production solve/einsum path.
    m,d=reference.shape
    u=np.array([[(np.count_nonzero(reference[:,j]<row[j])+
                   .5*np.count_nonzero(reference[:,j]==row[j])+.5)/(m+1)
                  for j in range(d)] for row in reference])
    v=np.array([[(np.count_nonzero(reference[:,j]<row[j])+
                   .5*np.count_nonzero(reference[:,j]==row[j])+.5)/(m+1)
                  for j in range(d)] for row in queries])
    mean=u.sum(axis=0)/m; z=u-mean
    cov=z.T@z/(m-1)
    cov=.95*cov+.05*np.diag(np.maximum(np.diag(cov),1e-12))
    inverse=np.linalg.inv(cov)
    return np.array([1/(1+float((q-mean)@inverse@(q-mean))) for q in v])


def run():
    S.clock('before post-stop independent validation')
    g=S.groups(); pins=[]; audits=[]; maximum=np.zeros(8)
    oldpins=json.loads((S.ROOT/'results/canonical_saved_card_census_20261029/INPUT_PINS.json').read_text())
    sources=[(S.TB3,'/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','TB3'),
             (S.Q4,'/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/generated/screen_packets.jsonl','Q4'),
             (S.O3,'/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl','O3')]
    p155=json.loads((S.ROOT/'results/lag_shape_redteam_20261029/PROTOCOL.json').read_text())
    for cohort,path,arm in sources:
        allpins=oldpins+p155['inputs']; want=next(x for x in allpins if x['path']==path)
        data,pin=S.authenticated(path,want);pins.append(pin)
        rows={r['trial']:r for r in g[cohort]}; selected=set(list(rows)[:16]); count=0
        for line in data.splitlines():
            q=json.loads(line)
            if q['id']!=arm or q.get('control') or q['trial'] not in selected:continue
            a=independent_vector(q['S']);b=rows[q['trial']]['vector']
            for j,(x,y) in enumerate(zip(a,b)):
                if x is None or y is None:assert x is y,(cohort,q['trial'],j,x,y)
                elif math.isinf(x) or math.isinf(y):assert x==y
                else:maximum[j]=max(maximum[j],abs(x-y));assert abs(x-y)<1e-9,(cohort,q['trial'],j,x,y)
            count+=1
        assert count==16
        audits.append(dict(cohort=cohort,packets=count,status='PASS'))
    depth_error=0.; loo_error=0.; depth_checks=0
    for cohort in (S.TB3,S.O3,S.Q4):
        x,_=S.matrix(g[cohort]); query=x[:8]
        first=hand_depth(x,query);second=D.evaluate(x,query)['mahalanobis']
        depth_error=max(depth_error,float(np.max(abs(first-second))))
        for i in range(8):
            ref=np.delete(x,i,axis=0)
            err=abs(hand_depth(ref,x[i:i+1])[0]-D.evaluate(ref,x[i:i+1])['mahalanobis'][0])
            loo_error=max(loo_error,float(err))
        depth_checks+=16
    assert max(depth_error,loo_error)<1e-10
    # Ties, constant coordinates and infinite observations are valid rank inputs.
    fixture=np.array([[1,0,math.inf],[1,1,2],[3,2,3],[4,2,math.inf]],dtype=float)
    checks=D.evaluate(fixture,fixture)['mahalanobis']
    assert np.all(np.isfinite(checks)) and np.max(abs(checks-hand_depth(fixture,fixture)))<1e-10
    assert D.holm([.00390625,.02,.3])==[.01171875,.04,.3]
    pilot=json.loads((S.OUT/'PILOT.json').read_text())
    assert pilot['status']=='STOP_TOO_WEAK' and not pilot['Eye_evaluated']
    assert len(pilot['family_contrasts'])==2
    missing={}
    for c in (S.TB3,S.O3,S.Q4):
        x,good=S.matrix(g[c])
        missing[c]=dict(total=len(g[c]),complete=len(good),excluded=len(g[c])-len(good),
                       missing_by_scalar={name:sum(r['vector'][j] is None for r in g[c]) for j,name in enumerate(D.NAMES)},
                       infinite_by_scalar={name:sum(r['vector'][j] is not None and math.isinf(r['vector'][j]) for r in g[c]) for j,name in enumerate(D.NAMES)})
    S.save('VALIDATION.json',dict(status='PASS',independent_packet_audits=audits,
         maximum_scalar_error=dict(zip(D.NAMES,maximum)),depth_cases=depth_checks,
         maximum_depth_error=depth_error,maximum_LOO_error=loo_error,
         ties_constants_infinities='PASS',holm_fixture='PASS',power_complete_cases=missing,
         additional_original_input_pins=pins,no_Eye_evaluation=True,
         scope='Post-stop verification only; no alternative statistic selection, no main/decomposition/direction stage.'))
    S.clock('independent validation checkpoint PASS')


if __name__=='__main__':run()
