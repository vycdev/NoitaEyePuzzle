import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key] = '1'
import json, pathlib, datetime, hashlib
import numpy as np
from scipy.stats import beta, binom
D = pathlib.Path(__file__).resolve().parent

def paired(w, l, n=256):
    lower = 0.0 if w == 0 else float(beta.ppf(.0125, w, n-w+1))
    upper = 1.0 if l == n else float(beta.ppf(.9875, l+1, n-l))
    return lower-upper, float(binom.sf(w-1, w+l, .5)) if w+l else 1.0

def main():
    n=256
    test=np.zeros((n+1,n+1), dtype=bool)
    conjunction=np.zeros_like(test)
    for w in range(n+1):
        for l in range(n+1-w):
            lower,p=paired(w,l,n)
            test[w,l]=p<=.05
            conjunction[w,l]=test[w,l] and lower>0
    def exact(q,r,mask):
        total=0.0
        for w in range(n+1):
            for l in range(n+1-w):
                if mask[w,l]:
                    total += binom.pmf(w+l,n,q+r)*binom.pmf(w,w+l,q/(q+r))
        return float(total)
    # Independent multinomial sampling, lookup of the same actual decision rule.
    rng=np.random.default_rng(608)
    N=200000
    def simulation(q,r):
        a=rng.multinomial(n,[q,r,1-q-r],size=N)
        return float(test[a[:,0],a[:,1]].mean()),float(conjunction[a[:,0],a[:,1]].mean())
    ep=exact(5/64,1/64,test); ec=exact(5/64,1/64,conjunction)
    en=exact(3/64,3/64,test); enc=exact(3/64,3/64,conjunction)
    sp,sc=simulation(5/64,1/64); sn,snc=simulation(3/64,3/64)
    assert abs(ep-sp)<.005 and abs(ec-sc)<.005 and abs(en-sn)<.005 and abs(enc-snc)<.005
    assert paired(0,0)[0]<0 and paired(0,0)[1]==1
    out=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), n=n,lf4_only=5/64,k0_only=1/64,alpha=.05, interval='simultaneous 97.5% two-sided Clopper-Pearson bounds for the discordance probabilities',exact_test_power=ep,exact_conjunction_power=ec,exact_test_null_size=en,exact_conjunction_null_size=enc,simulation_seed=608,simulation_draws=N,simulation_test_power=sp,simulation_conjunction_power=sc,simulation_test_null_size=sn,simulation_conjunction_null_size=snc,zero_event_lower=paired(0,0)[0],status='UNPOWERED' if ec<.8 else 'PASS')
    (D/'POWER.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
