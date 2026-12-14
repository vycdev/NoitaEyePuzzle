"""Combine clean, one substitution and arbitrary-corruption margins."""
import itertools,math,time
from draws import *

start=time.process_time()
whole=[(n-3)*running.PENALTY for n in LENGTHS]
profiles=[(sum(s),s) for s in itertools.product(range(3),repeat=9) if sum(s)<=8]
rows=[]
for c in read(OUT/'stress.json')['rows']:
    assert c['checks'][0]['k']==9 and c['checks'][0]['flip']
    best=[(math.inf,None)]*9
    for p,r in c['extrema'].items():
        costs=[(u,v,w) for (u,v,_,_),w in zip(r,whole)]
        dp=[0.0]*9
        for z in costs:
            dp=[min(z[t]+dp[k-t] for t in range(min(k,2)+1)) for k in range(9)]
        brute=[math.inf]*9
        for k,s in profiles:
            value=sum(v[t] for v,t in zip(costs,s))
            brute[k]=min(brute[k],value)
        for k,v in enumerate(dp):
            assert abs(min(brute[:k+1])-v)<1e-8
            best[k]=min(best[k],(v,int(p)))
    rows.append(best)
    print(best,flush=True)
write(OUT/'profiles.json',dict(cpu=time.process_time()-start,rows=rows))
