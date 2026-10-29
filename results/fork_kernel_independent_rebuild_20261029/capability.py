#!/usr/bin/env python3
import json
import numpy as np
from scipy.stats import beta
from rebuild import clocks,features,fit,prob
rng=np.random.default_rng(276021)
truth=np.array([-4.,-4.,1.,-.5,.2,-.1]);null=np.array([-4.,-4.,-8.,-1.,0.,0.])
probe=features([(1,1,1,1,1,2),(1,0,1,2,0,2)])
true_contrast=float(np.diff(prob(probe,truth))[0]*-1)
strong=0;false=0;errors=[];nfits=0
for rep in range(128):
 rows=[]
 for group in range(16):
  for pair in range(16):
   v=rng.uniform(.15,.85); rows.extend(clocks([0]*34,[0,1]+(rng.random(32)<v).astype(int).tolist()))
 x=features(rows)
 for b in (truth,null):
  y=rng.binomial(1,prob(x,b)); result=fit(x,y);nfits+=1
  delta=float(prob(probe,result.x)[0]-prob(probe,result.x)[1]);
  if b is truth:
   strong+=delta>=.5*true_contrast;errors.append(delta-true_contrast)
  else:false+=delta>=.5*true_contrast
lower=float(beta.ppf(.05,strong,129-strong)) if strong else 0.
print(json.dumps({'seed':276021,'replicates':128,'groups':16,'pairs_per_group':16,'responses':'independent Bernoulli','true_contrast':true_contrast,'success_definition':'fitted first-lag agreement-minus-disagreement contrast >= half planted contrast','successes':strong,'one_sided_95_lower':lower,'no_effect_false_positives':false,'mean_contrast_error':float(np.mean(errors)),'fits':nfits,'pass':strong>=103 and lower>=.8},indent=2))
