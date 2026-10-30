from common726 import *
import analysis726 as A
import numpy as np
from scipy.stats import binom
def main():
    clock('stage3_power_before');selection=load(D/'SELECTION.json');assert selection['status']=='SELECTED' and selection['instrument']['passes']
    forecast=load(D/'FORECAST.json');largest=forecast['largest_fitting_n'];assert largest is not None
    rng=np.random.default_rng(726050000);reps=20000;results={};boundary=0
    # Every possible discordant count has its exact rejection boundary checked.
    critical=[]
    for n in range(8193):
        w=int(binom.isf(.01,n,.5))+1
        while w<=n and binom.sf(w-1,n,.5)>=.01:w+=1
        while w>0 and binom.sf(w-2,n,.5)<.01:w-=1
        assert w>n or binom.sf(w-1,n,.5)<.01
        assert w==0 or binom.sf(w-2,n,.5)>=.01
        critical.append(w);boundary+=1
    integer_checks=0
    for n in [*range(513),2048,4096,8192]:
        w=critical[n];den=1<<n
        upper=sum(math.comb(n,j) for j in range(w,n+1));prior=upper+(math.comb(n,w-1) if w else 0)
        assert 100*upper<den and (w==0 or 100*prior>=den);integer_checks+=1
    critical=np.asarray(critical)
    # Independent, nested and disjoint corner couplings. E is a nested event
    # inside each model's own corner; conditional E probabilities preserve the
    # declared marginal .0025/.0015. Map, S2 and rise nuisance gates are favourable.
    for n in (2048,4096,8192):
        if n>largest:continue
        results[str(n)]={}
        for coupling in ('independent','nested','disjoint'):
            if coupling=='independent':
                probs=[(.08 if a else .92)*(.03 if k else .97)*(.03 if z else .97) for a,k,z in itertools.product((0,1),repeat=3)]
                pk=[(.08 if a else .92)*(.03 if k else .97) for a,k in itertools.product((0,1),repeat=2)]
            elif coupling=='nested':
                probs=[0.]*8;probs[0]=.92;probs[4]=.05;probs[7]=.03
                pk=[.92,0,.05,.03]
            else:
                probs=[0.]*8
                for a,k,z in itertools.product((0,1),repeat=3):
                    ix=4*a+2*k+z
                    probs[ix]=.08 if a and not k and not z else 0 if a else .92*(.03/.92 if k else 1-.03/.92)*(.03/.92 if z else 1-.03/.92)
                pk=[.89,.03,.08,0]
            assert abs(sum(probs)-1)<1e-12 and abs(sum(pk)-1)<1e-12
            first=rng.multinomial(512,probs,size=reps);rest=rng.multinomial(n-512,pk,size=reps)
            ac=first[:,4:].sum(1)+rest[:,2:].sum(1);kc=first[:,[2,3,6,7]].sum(1)+rest[:,[1,3]].sum(1);nc=first[:,[1,3,5,7]].sum(1)
            wk=first[:,[4,5]].sum(1)+rest[:,2];lk=first[:,[2,3]].sum(1)+rest[:,1]
            wn=first[:,[4,6]].sum(1);ln=first[:,[1,3]].sum(1)
            ea=rng.binomial(ac,.0025/.08);ek=rng.binomial(kc,.0015/.03)
            labels=collections.Counter();success=0
            for j in range(reps):
                m=dict(null_corners=int(nc[j]),above_K0=bool(wk[j]>=critical[wk[j]+lk[j]]),above_null=bool(wn[j]>=critical[wn[j]+ln[j]]),band=True,medianJ_gate=True,target_inside=bool(ac[j]),rise=True,E_gate=bool(ea[j]>=3 and ea[j]>=ek[j]))
                verdict=A.classify(m);labels[verdict]+=1;success+=verdict=='CODED_CANDIDATE'
            results[str(n)][coupling]=dict(successes=success,reps=reps,power=success/reps,exact95=A.cp(success,reps),verdict_counts=dict(labels))
    power=min(v['exact95'][0] for v in results[str(largest)].values());status=None if power>=.8 else 'UNPOWERED_COHORT'
    save('POWER.json',dict(status='PASS',seed=726050000,actual_production_classifier=pin(D/'analysis726.py'),method='Each simulated paired count state passes through the actual production classify() used by finalize(); count boundaries exhaust all discordant totals0..8192. Production quantile boundaries1..8192 and serialized full finalize()/renderer branches were checked before pilot.',planning_point=dict(arm_corner=.08,K0_corner=.03,own_null_corner=.03,arm_E=.0025,K0_E=.0015),couplings='independent corners; maximally nested corners; arm corners disjoint from baseline/null corners. Every E sampled conditionally within its own corner, independently between models. Paired nulls use the first512 blocks. One selected arm is assessed per rule, never requiring both selected arms to exceed rare counts.',nuisance_assumptions='S2 band, median J, within-corner central95% R/J/M bands and median rise all pass with probability1 at this conditional planning point. Not an unconditional prose-source power guarantee.',results=results,exact_tail_boundary_totals=boundary,independent_integer_tail_boundary_checks=integer_checks,quantile_boundary_receipt=pin(D/'STAGE2_VALIDATION.json'),largest_fitting_n=largest,gate='Conservative minimum lower two-sided95% Monte Carlo power bound over the three stated couplings >=.80',whole_rule_power_lower=power,power_status=status))
    save('MAIN_STATUS.json',dict(n=largest,arms=selection['chosen'],null_n=512,power_status=status));seal('PRE_MAIN_SEAL.json');clock('stage3_checkpoint')
if __name__=='__main__':main()
