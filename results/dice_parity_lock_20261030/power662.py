from common662 import *
import numpy as np
from scipy.stats import binom
from finalize662 import exact_p,decision

def analytic(n):
    # Conditional on the common DP successes, null and K0 contrasts are independent
    # under the explicitly specified independent-arm planning law.
    maxminus=[]
    for a in range(n+1):
        lo=-1;hi=n-a+1
        while hi-lo>1:
            m=(lo+hi)//2
            if exact_p(a,m)<.01:lo=m
            else:hi=m
        maxminus.append(lo)
    def passprob(p):
        vals=[]
        for k in range(n+1):
            a=np.arange(k+1);pmf=binom.pmf(a,k,1-p)
            vals.append(float(np.sum(pmf*binom.cdf(np.array(maxminus[:k+1]),n-k,p))))
        return np.array(vals)
    k=np.arange(n+1);weights=binom.pmf(k,n,.12);ok=(k>=4)
    return float(np.sum(weights*passprob(.03)*passprob(.035)*ok))

def run(n,replicates=2000):
    clock('stage4_power_before');rng=np.random.default_rng(662090000+n);hits=0;counts={}
    for _ in range(replicates):
        raw=(rng.random((n,4))<np.array([.13,.12,.03,.035])).tolist()
        # Exercise the actual finalizer after a full JSON serialization round trip.
        rows=json.loads(json.dumps(raw,separators=(',',':')))
        z=decision(rows,dict(control_pass=True,reading_correct=True,powered=True,eye_label='LOCK_ABSENT'))
        hits+=z['verdict']=='DP_SURVIVES';counts[z['verdict']]=counts.get(z['verdict'],0)+1
    exact=analytic(n);out=dict(n=n,rates=dict(DICE24=.13,DP24=.12,DP24_NULL=.03,K0=.035),planning_dependence='independent arm Bernoulli outcomes; no claimed guarantee for unknown pairing correlation',exact_whole_rule_power=exact,serialized_replicates=replicates,serialized_whole_rule_power=hits/replicates,verdict_counts=counts,powered=exact>=.80,alpha=.01,DP_minimum_C5=4)
    save(P/f'POWER_{n}.json',out);clock('stage4_power_checkpoint');return out
if __name__=='__main__':
    import sys
    run(int(sys.argv[1]))
