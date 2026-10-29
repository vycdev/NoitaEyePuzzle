#!/usr/bin/env python3
import json, math
from pathlib import Path
P=Path(__file__).parent
REGION=7.814727903251179

def shape(counts,opps):
    if len(counts)!=5 or len(opps)!=5 or any(o<=0 for o in opps) or any(c<0 or c>o for c,o in zip(counts,opps)): raise ValueError('invalid counts/opportunities')
    c=counts[:4]; n=sum(c)
    if not n:return None,False
    w=[opps[0]*14/31,*opps[1:4]]; z=sum(w); q=[v/z for v in w]
    return 132*sum((v/n)*math.log((v/n)/p) for v,p in zip(c,q) if v),None

def run(c,o):
    v,_=shape(c,o); return {'D66':v,'inside':v is not None and v<=REGION}
o=[144,144,288,576,1152]
t=run([14,31,62,124,0],o); assert abs(t['D66'])<1e-12 and t['inside']
h=run([4,11,17,34,17],o); assert abs(h['D66']-0.5686394154512713)<1e-12 and h['inside']
e=run([0,0,0,0,1],o); assert e=={'D66':None,'inside':False}
scaled=run([8,22,34,68,34],o); assert abs(scaled['D66']-h['D66'])<1e-12
fifth=run([4,11,17,34,0],o); assert fifth==h
try: shape([0]*5,[0,144,288,576,1152]); assert False
except ValueError: pass
# Return exactly at each boundary maps to one of five disjoint bins.
bins=[(1,4),(5,8),(9,16),(17,32),(33,64)]
assert [next(i for i,(lo,hi) in enumerate(bins) if lo<=k<=hi) for k in [1,4,5,8,9,16,17,32,33,64]]==[0,0,1,1,2,2,3,3,4,4]
assert (REGION<=REGION) and not (math.nextafter(REGION,math.inf)<=REGION)
(P/'SHAPE_EXPECTATIONS.json').write_text(json.dumps({'bins':bins,'template_counts':[14,31,62,124,0],'opportunities':o,'template':t,'published_counts':[4,11,17,34,17],'published':h,'empty':e,'common_count_scaling':scaled,'fifth_bin_only':fifth,'zero_opportunity':'invalid','region':REGION,'region_inclusive':True,'cutoff':'geometric, not calibrated probability'},indent=2)+'\n')
print('shape oracle pass')
if __name__=='__main__': pass
