"""Predeclared saved-data capability pilot; no Eye vector or binding score."""
from common import *
import numpy as np
import orthant as D
from finalizer import finalize


def main():
    clock('stage3 before capability pilot; no Eye evaluation')
    check_policy()
    L=legacy(); g=groups(); x,rows=selected_reference(g)
    order=np.random.default_rng(206000001).permutation(len(x)); h=len(x)//2
    ri,qi=order[:h],order[h:]
    qi=qi[np.random.default_rng(206000002).permutation(len(qi))[:64]]
    assert not set(ri)&set(qi)
    reference=x[ri]; query=x[qi]; cal=D.loo(reference)
    sx=D.score(reference,query); own=D.pvalues(sx,cal)
    # 2 marginal rank SD shift, unchanged coordinates retain their exact values.
    u,v=D.ranks(reference,query); sd=u.std(axis=0,ddof=1)
    pattern=np.array([1,-1,1,-1,0,0,0,0])
    shifted=np.clip(v+2*sd*pattern,u.min(axis=0),u.max(axis=0))
    plant=query.copy()
    for j in range(4):
        ix=np.argsort(reference[:,j],kind='stable')
        for i in range(len(plant)):
            k=np.argmin(np.abs(u[ix,j]-shifted[i,j]))
            plant[i,j]=reference[ix[k],j]
    sp=D.score(reference,plant); ps=D.pvalues(sp,cal)
    q4,q4rows=L.matrix(sorted(g[Q4],key=lambda r:r['trial']))
    q4ix=np.random.default_rng(206000004).permutation(len(q4))[:64]
    sq=D.score(reference,q4[q4ix]); qp=D.pvalues(sq,cal)
    o3,o3rows=L.matrix(sorted(g[O3],key=lambda r:r['trial']))
    oi=np.random.default_rng(206000003).permutation(len(o3)); oh=len(o3)//2
    ori=oi[:oh]; oqi=oi[oh:];oqi=oqi[np.random.default_rng(206000005).permutation(len(oqi))[:64]]
    ocal=D.loo(o3[ori]); so=D.score(reference,o3[oqi]); op=D.pvalues(so,cal)
    sr=D.score(o3[ori],query); rp=D.pvalues(sr,ocal)
    soo=D.score(o3[ori],o3[oqi]); oop=D.pvalues(soo,ocal)

    def detail(p,s):
        return dict(n=len(p),detected_at_05=int(np.count_nonzero(p<=.05)),
                    rate=float(np.mean(p<=.05)),median_p=float(np.median(p)),
                    min_p=float(p.min()),max_p=float(p.max()),pvalues=p,
                    T_counts=s['counts'],reference_n=s['denominator'])
    a=detail(own,sx);a['pass_']=a['rate']<=.15
    b=detail(ps,sp);b.update(pass_=b['detected_at_05']>=32,rank_sd=sd,pattern=pattern,shift_sd=2)
    c=detail(qp,sq);c.update(pass_=c['detected_at_05']>=32,cohort=Q4,orientation='Q4 -> TB3')
    passed=all(z['pass_'] for z in (a,b,c))
    report=dict(status='PASS' if passed else 'STOP_CAPABILITY_FAIL',
        own_reference=a,moderate_shift=b,failing_cohort=c,
        O3_to_TB3=detail(op,so),TB3_to_O3=detail(rp,sr),O3_own=detail(oop,soo),
        O3_distinguished=bool(sum(op<=.05)>=32 or sum(rp<=.05)>=32),
        failed_conditions=[k for k,z in (('a',a),('b',b),('c',c)) if not z['pass_']],
        pilot_reference_n=len(reference),pilot_query_reservoir_n=len(x)-h,
        arithmetic_floor=1/(len(reference)+1),calibration_zero=int(sum(cal==0)),
        actual_minimum_p_at_T_zero=(1+int(sum(cal==0)))/(len(reference)+1),
        loo_count_histogram={str(k):int(sum(cal==k)) for k in np.unique(cal)},
        selected_pool_reference_indices=ri,selected_pool_query_indices=qi,
        selected_pool_reference_ids=[(rows[i]['cohort'],rows[i]['trial']) for i in ri],
        selected_pool_query_ids=[(rows[i]['cohort'],rows[i]['trial']) for i in qi],
        selected_Q4_indices=q4ix,selected_Q4_trials=[q4rows[i]['trial'] for i in q4ix],
        selected_O3_reference_indices=ori,selected_O3_query_indices=oqi,
        full_binding_reference_scored=False,Eye_evaluated=False,
        seeds=[206000001,206000002,206000003,206000004,206000005])
    save('CAPABILITY.json',report)
    np.savez(GEN/'pilot_arrays.npz',reference=reference,query=query,plant=plant,
             q4=q4[q4ix],o3_query=o3[oqi],o3_reference=o3[ori],calibration=cal,
             o3_calibration=ocal)
    save('PILOT_RECEIPT.json',finalize(False,reason='Pilot-only receipt; not an Eye result',
        capability_passed=passed,failed_conditions=report['failed_conditions']))
    clock('stage3 capability checkpoint '+report['status'])
    print(json.dumps({k:{a:z[a] for a in ('n','detected_at_05','median_p','min_p','max_p')}
        for k,z in report.items() if isinstance(z,dict) and 'detected_at_05' in z}))
    print(json.dumps(dict(status=report['status'],zero=report['calibration_zero'],
                         actual_min_p=report['actual_minimum_p_at_T_zero'])))


if __name__=='__main__':main()
