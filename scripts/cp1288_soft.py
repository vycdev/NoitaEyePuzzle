"""One width-aware change: KL project every table to expected support s.

This remains a soft puzzle heuristic. A trace constraint is not a legal-key
certificate, nor the exact convex hull of support-s permutations. All final
keys still require the unchanged support-s certifier and physical replay.
"""
from cp1288_baseline import sinkhorn,evidence,em_step,initialise
from cp1288_common import *
import numpy as np

def width_project(x,mask,s,iterations=512):
 """Cyclic KL projections onto row, column and moved-mass constraints.

 P[new,old] includes cyclic advance, so fixed T rows are P[r,r+1].
 Row and column marginals equal one; sum of all other entries equals s.
 No support membership or image is supplied, selected, or hard masked.
 """
 n=len(x);rows=np.arange(n);base=(rows+1)%n
 z=np.maximum(x,1e-250).copy()*mask
 for it in range(iterations):
  z/=np.maximum(z.sum(axis=1,keepdims=True),1e-250)
  z/=np.maximum(z.sum(axis=0,keepdims=True),1e-250)
  diag=z[rows,base].copy();off=z.sum()-diag.sum()
  z*=s/max(float(off),1e-250)
  z[rows,base]=diag*((n-s)/max(float(diag.sum()),1e-250))
  if it%8==7 and max(np.max(abs(z.sum(axis=0)-1)),np.max(abs(z.sum(axis=1)-1)))<1e-7:break
 return z

def relax(p,seconds,seed=1254,max_iterations=240,exclusions=(),progress=None):
 assert not p.get('oracle_supports') and not p.get('oracle_tables'),'NO_ORACLE_IN_FIX'
 start=time.monotonic();n=p.get('n',83);a=p.get('a',27);s=p['support'];best=None;history=[];checks=0;rows=np.arange(n);base=(rows+1)%n
 def check():
  nonlocal checks
  checks+=1
  if time.monotonic()-start>=seconds:raise TimeoutError
 for restart in range(3):
  P,unknown,mask=initialise(p,seed+restart,exclusions)
  for j in unknown:P[j]=width_project(P[j],mask[j],s)
  for it in range(max_iterations//3):
   try:check();cnt,loss,obs=em_step(p,P,unknown,mask,check)
   except TimeoutError:break
   if best is None or loss<best[0]:best=(loss,P.copy())
   temp=max(.7,1.35-.65*it/35)
   for j in unknown:
    prior=np.full((n,n),.02/max(1,n-1));prior[rows,base]=.4
    target=width_project(np.power(cnt[j]+prior,1/temp),mask[j],s)
    P[j]=width_project(.45*P[j]+.55*target,mask[j],s)
   history.append(dict(restart=restart,iteration=it,loss=loss,observations=obs+len(p['crib']),seconds=time.monotonic()-start))
   if progress:progress(history[-1])
   if time.monotonic()-start>=seconds:break
  if time.monotonic()-start>=seconds:break
 if best is None:best=(float('inf'),P)
 P=best[1];Tprob=P[:,:,base];widths=[float(n-np.trace(Tprob[j])) for j in sorted(unknown)]
 return Tprob,dict(seconds=time.monotonic()-start,iterations=len(history),best_surrogate_loss=best[0],history=history,unknown=sorted(unknown),all_observations_per_pass=sum(map(len,p['crib'])),checks=checks,row_error=float(np.max(abs(Tprob.sum(axis=2)-1))),column_error=float(np.max(abs(Tprob.sum(axis=1)-1))),expected_widths=widths,width_max_error=max([abs(v-s)for v in widths]+[0.]),change='KL projection to expected support s at initialization and every update; all other1259 settings unchanged',projection_iterations=512,projection_tolerance=1e-7,scope='Expected support constraint only; surrogate tables, never exact posterior or legal permutation until certified.')
