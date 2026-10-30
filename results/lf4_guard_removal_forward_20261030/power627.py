import json, numpy as np
from scipy.stats import binom
N=128
pvals=np.ones((N+1,N+1))
for a in range(N+1):
 for b in range(N+1-a):
  if a+b:pvals[a,b]=min(1.,2*binom.cdf(min(a,b),a+b,.5))
def exact(q,r):
 z=0.
 for d in range(N+1):
  if q+r==0:continue
  z+=binom.pmf(d,N,q+r)*sum(binom.pmf(a,d,q/(q+r)) for a in range(d+1) if pvals[a,d-a]<=.05+1e-14)
 return z
rng=np.random.default_rng(627800000); n=20000
cohorts=rng.multinomial(N,[.20,.03,.77],size=n)
monte=float(np.mean(pvals[cohorts[:,0],cohorts[:,1]]<=.05+1e-14));power=exact(.20,.03);size=exact(.115,.115)
assert power>=.8
print(json.dumps({'power':power,'simulation_n':n,'simulation_rejection':monte,'symmetric_discordance_exact_size':size,'status':'PASS'}))
