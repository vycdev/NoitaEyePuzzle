"""Recompute first surrogate per family by occurrence lists, not label propagation."""
import link as c
import skip,exact
import null
import time, json
from itertools import permutations
start=time.monotonic()
rows=c.base.eyes()
out={}
for name in ['N','text','order']:
    _,x,m=null.make(name,1,rows,c.source())
    tests=0
    hit=-1
    for w,(a,b) in enumerate(m):
        t=[(v[0],range(len(v[0]))) for v in [a,b]]
        for p,q in permutations(range(9),2):
            tests+=1
            r=[x[p],x[q]]
            if not skip.test({k:skip.options(t,r,k,False) for k in skip.demands(t)}):continue
            if exact.Embed(t,r).solve(8):
                hit=100*w+10*p+q
                break
        if hit>=0:break
    first=json.loads((c.OUT/f'null_{name}.json').read_text())['records'][0]
    assert (first[1]>=0)==(hit>=0)
    print(name,tests,hit,time.monotonic()-start,flush=True)
    out[name]=dict(hit=hit,tests=tests)
out['seconds']=time.monotonic()-start
(c.OUT/'check_null.json').write_text(json.dumps(out,indent=1)+'\n')
