from common735 import *
import numpy as np
clock('stage1_theory_before')
table=load(ROOT/'results/gap_selection_opening_dedup_20261030/TABLES.json')
print(list(table)[:5])
out={}
X=list(range(0,81,2));Y=[i for i in range(83) if i not in X]
for k in (2,4,6,8,12,16,24,32,41):
 B=np.zeros((83,83))
 for pool,j in ((X,round(20*k/41)),(Y,k-round(20*k/41))):
  m=len(pool)
  for i in pool:
   for z in pool:B[i,z]=(1-2*j/m) if i==z else 2*j/(m*(m-1))
 Pk=B[[(i-1)%83 for i in range(83)],:];v=np.zeros(83);v[X]=1/41;probs=[]
 for g in range(1,13):
  v=v@Pk
  if g>=2:probs.append(float(v[X].sum()/41))
 out[str(k)]={'jX':round(20*k/41),'jY':k-round(20*k/41),'probability_gaps2_12':probs}
for key in ('644/R_6_3/all','703/WF11/all'):
 t=table[key];opp=t['adjusted_reference_means']['removed_opp'];actual=t['adjusted_reference_means']['removed'];pp=out['6']['probability_gaps2_12']
 predicted=[x*y for x,y in zip(pp,opp)];out[key]={'comparison':'R6 surrogate also shown against WF, not an exact WF model','observed_removed':actual,'opportunities_removed':opp,'predicted_removed':predicted,'residual_observed_minus_predicted':[a-b for a,b in zip(actual,predicted)],'RMSE':float(np.sqrt(np.mean((np.array(actual)-predicted)**2)))}
save('THEORY_PREDICTIONS.json',out);clock('stage1_theory_checkpoint')
