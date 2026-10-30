import json, numpy as np
from scipy.stats import binom
from report627 import decision
rng=np.random.default_rng(627810000);cohorts=rng.multinomial(128,[.20,.03,.77],size=10000); wins=0
for aa,bb,_ in cohorts:
 rows=[]
 for i in range(128):
  for arm in ('NG','guard'):
   t=(i<aa if arm=='NG' else aa<=i<aa+bb)
   rows.append({'trial':i,'arm':arm,'language':'en','book':'fixture','hits':{'triangle':bool(t)}})
 d=decision(json.loads(json.dumps(rows)));expect=min(1.,2*binom.cdf(min(aa,bb),aa+bb,.5)) if aa+bb else 1.
 assert abs(d['p']-expect)<1e-12 and d['effect']==(aa-bb)/128
 assert (d['status']!='GUARD_EFFECT_UNRESOLVED')==(expect<=.05)
 wins+=d['status']!='GUARD_EFFECT_UNRESOLVED'
print(json.dumps({'serialized_cohorts':len(cohorts),'rejections':int(wins),'rate':wins/len(cohorts),'status':'PASS'}))
