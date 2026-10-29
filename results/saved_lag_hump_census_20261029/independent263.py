import json
from fractions import Fraction
import census263 as C
import continuation263 as R
C.clock('continuation: before independent predicate audit')
source=C.load();saved=R.readclosed(R.G/'census.jsonl',[x[0] for x in source]);compared=0
for (uid,cohort,p),r in zip(source,saved):
 c,o=C.stream(p['S']);assert c==r['lag_counts'] and o==r['lag_opportunities']
 cc=[sum(c[0:4]),sum(c[4:8]),sum(c[8:16]),sum(c[16:32]),sum(c[32:64])];oo=[sum(o[0:4]),sum(o[4:8]),sum(o[8:16]),sum(o[16:32]),sum(o[32:64])];assert cc==r['counts'] and oo==r['opportunities']
 den=[oo[0],sum(oo[1:4]),oo[4]];num=[cc[0],sum(cc[1:4]),cc[4]]
 if 0 in den:flag=None;rates=[float(Fraction(x,y)) if y else None for x,y in zip(num,den)]
 else:
  vals=[Fraction(x,y) for x,y in zip(num,den)];flag=vals[2]<vals[0]<vals[1];rates=[float(x) for x in vals]
 assert flag==r['hump'] and rates==r['rates'];compared+=1
C.dump(C.P/'CONTINUATION_INDEPENDENT_PREDICATE.json',dict(records=compared,differences=0,method='streaming counter, independently summed bins and exact fractions for strict ordering; missing if any necessary denominator zero',code=C.sha(C.P/'independent263.py')))
C.clock('continuation: independent predicate audit checkpoint')
