#!/usr/bin/env python3
"""Independent normalization diagnostics for the already-frozen map."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,collections,math
from pathlib import Path
import rebuild265 as r
O=Path(__file__).resolve().parent
records=json.loads((O/'generated/records.json').read_text()); table=json.loads((O/'MAP.json').read_text());bounds=json.loads((O/'CATEGORY_BOUNDS.json').read_text());groups=collections.defaultdict(list)
for x in records:groups[(x['study'],x['proxy'],x['language'])].append(x)
result=[]
for row in table:
 s,p,n=row['study'],row['proxy'],row['n']; parts={}
 for kind in ('less','less_equal'):
  parts[kind]=[(n//2,sum((x['S2']<66 if kind=='less' else x['S2']<=66) for x in groups[(s,p,l)])/len(groups[(s,p,l)])) for l in ('en','fi')]
 errors={k:abs(math.fsum(float(y) for y in r.dist(v))-1) for k,v in parts.items()}
 P=[r.probs(groups[(s,p,l)]) for l in ('en','fi')];pool=r.probs(groups[(s,p,'en')]+groups[(s,p,'fi')]);errors['pooled_less']=abs(math.fsum(float(y) for y in r.dist([(n,pool[0])]))-1);errors['pooled_less_equal']=abs(math.fsum(float(y) for y in r.dist([(n,pool[0]+pool[1])]))-1)
 for which,key in [('less','p_lt_bound'),('less_equal','p_le_bound')]:
  for endpoint in (0,1):
   components=[(n//2,next(b[key][endpoint] for b in bounds if (b['study'],b['proxy'],b['language'])==(s,p,l))) for l in ('en','fi')];errors[f'{which}_endpoint_{endpoint}']=abs(math.fsum(float(y) for y in r.dist(components))-1)
 assert max(errors.values())<1e-10
 lo,hi=r.ranks(n);ls=r.dist(parts['less_equal']);hs=r.dist(parts['less']);a=math.fsum(float(x) for x in ls[:lo]);b=math.fsum(float(x) for x in hs[hi:]);ca,cb=r.other([(n//2,x[0],x[1]) for x in P]);assert abs(a-ca)<1e-10 and abs(b-cb)<1e-10 and abs(a-row['exclusion_below'])<1e-10 and abs(b-row['exclusion_above'])<1e-10
 result.append(dict(study=s,proxy=p,n=n,absolute_normalization_errors=errors))
assert len(result)==154
r.dump(O/'NORMALIZATION.json',dict(status='PASS',cells=result,maximum_error=max(v for x in result for v in x['absolute_normalization_errors'].values()),checks='balanced and pooled marginals and all four CP endpoint convolutions per cell; independent CDF comparison of both exclusion tails'))
