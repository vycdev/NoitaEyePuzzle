"""Deterministic post-search verification; no new model points are selected."""
from common import *
import numpy as np
from scipy.optimize import linprog
from search import basis

def main():
    clock('before_post_search_verification')
    frozen=read('FROZEN.json');assert pin(OUT/'FROZEN.json')['sha256']==read('FROZEN_PIN.json')['sha256']
    F=np.zeros((83,83));F[:41,:41]=1/41;F[41:,41:]=1/42
    J=np.full((83,83),1/83);I=np.eye(83)
    matrix_checks=[]
    # Includes negative nonconstant eigenvalue, unmixed classes and full mixing.
    for kf,kn,a,z,r in [(40,42,.96,.96,.9263536726023249),(39,41,.2,.98,.99),
                         (20,20,-1/82,0.,.5),(38,42,0.,1.,.95),
                         (40,42,0.,0.,.5),(0,0,1.,1.,0.)]:
        M=a*I+(z-a)*F+(1-z)*J
        assert M.min()>-1e-15
        assert np.max(abs(M.sum(axis=0)-1))<1e-14
        assert np.max(abs(M.sum(axis=1)-1))<1e-14
        v=np.ones(83);v[:kf]=0;v[41:41+kn]=0
        w=np.zeros(83)
        if kf: w[0]=r
        if kf<41:w[kf]=1-r
        f=1-kf/41;g=1-(kf+kn)/83
        predicted=g+(f-g)*z**np.arange(64)+(1-r-f)*a**np.arange(64)
        observed=[]
        for _ in range(64):observed.append(w@v);v=M@v
        err=float(np.max(abs(predicted-observed)));assert err<1e-13
        matrix_checks.append(dict(kF=kf,kN=kn,alpha=a,z=z,r=r,max_error=err))
    checks=[]
    # An independent LP solves the same r problem, including constant constraints.
    for target_name in ('target','control'):
        limits=np.array(frozen[target_name]['intervals']+[frozen[target_name]['S2']])
        for kf,kn in [(0,0),(20,20),(38,42),(39,42),(40,42),(41,42)]:
            for a,z in [(0.,0.),(0.,1.),(.865,.965),(.96,.96),(.97,.98),(1.,1.)]:
                f=1-kf/41;g=1-(kf+kn)/83;A=basis(a);Z=basis(z)
                C=g+(f-g)*Z+(1-f)*A;C[5]=1152*g+(f-g)*Z[5]+(1-f)*A[5]
                bounds=(1. if kf==41 else 0.,0. if kf==0 else 1.)
                for n in (4,6):
                    b=A[:n];c=C[:n];l,h=limits[:n].T
                    result=linprog([0.],A_ub=np.r_[-b,b][:,None],b_ub=np.r_[h-c,c-l],bounds=[bounds],method='highs',options={'threads':1})
                    lo,hi=bounds
                    for bb,cc,ll,hh in zip(b,c,l,h):
                        if bb==0:
                            if not ll<=cc<=hh:lo,hi=1.,0.;break
                        else:lo=max(lo,(cc-hh)/bb);hi=min(hi,(cc-ll)/bb)
                    assert bool(result.success)==(lo<=hi),(target_name,kf,kn,a,z,n)
                    checks.append(dict(target=target_name,kF=kf,kN=kn,alpha=a,z=z,constraints=n,feasible=bool(result.success)))
    expected=[37282501,0]
    for name in ('TARGET_SEARCH.json','CONTROL_SEARCH.json'):
        result=read(name);assert [result['grid_points_examined'],result['continuous_r_intervals']]==expected
    save('AUDIT.json',dict(status='PASS',matrix_cases=matrix_checks,independent_affine_LP_cases=len(checks),
         positive_prefix_controls=sum(c['feasible'] for c in checks if c['constraints']==4),
         max_matrix_error=max(c['max_error'] for c in matrix_checks),no_rng=True,
         full_grid_receipts_consistent=True,limitations='The full grid was not duplicated in a second solver. LP checks verify selected deterministic boundary and near-target cases.'))
    clock('verification_checkpoint_PASS')

if __name__=='__main__':main()
