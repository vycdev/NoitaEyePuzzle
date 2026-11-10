"""Global soft card-position relaxation, never an exact key certificate.

F[card,position] is a projected forward deck marginal. P[new,old] is a
pull table, hence F_next=F@P.T. Each emission forces the observed card at
its reader, softly; all other cards are excluded there. Independent-card
backward messages and expected transition counts couple every emission
through shared P. Sinkhorn deck projections break exact HMM likelihood:
this is a heuristic smoother/EM surrogate, not a posterior sampler.
"""
from wf1261_common import *
import numpy as np

def sinkhorn(x,mask=None,iterations=12):
 z=np.maximum(x,1e-250).copy()
 if mask is not None:z*=mask
 for _ in range(iterations):
  z/=np.maximum(z.sum(axis=1,keepdims=True),1e-250)
  z/=np.maximum(z.sum(axis=0,keepdims=True),1e-250)
 return z

def evidence(f,c,r,eps=1e-4):
 z=f.copy();z[c,:]*=eps;z[:,r]*=eps;z[c,r]=f[c,r]
 # Full doubly-stochastic projection, including every card/position.
 return sinkhorn(z,iterations=5)

def em_step(p,P,unknown,mask,check=lambda:None):
 n=p.get('n',83);a=p.get('a',27);rs=list(range(0,81,3)) if (n,a)==(83,27) else [n*i//a for i in range(a)];q=np.asarray(p['fixed_q']);counts=np.zeros_like(P);loss=0.;total=0;fixed={int(k):np.asarray(v) for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,np.arange(n));fixed={k:(v+1)%n for k,v in fixed.items()}
 for text,ct in zip(p['crib'],p['ciphertext']):
  check();L=len(text);F=np.empty((L,n,n));F[0]=evidence(np.eye(n)[q],ct[0],rs[text[0]])
  for t in range(1,L):
   label=text[t-1];pre=F[t-1][:,fixed[label]] if label in fixed else F[t-1]@P[label].T
   prob=pre[ct[t],rs[text[t]]];loss-=math.log(max(float(prob),1e-250));total+=1;F[t]=evidence(pre,ct[t],rs[text[t]])
  B=np.ones((n,n))
  for t in range(L-1,0,-1):
   label=text[t-1];E=B.copy();E[ct[t],:]*=1e-4;E[:,rs[text[t]]]*=1e-4;E[ct[t],rs[text[t]]]=B[ct[t],rs[text[t]]]
   E/=np.maximum(E.max(axis=1,keepdims=True),1e-250)
   if label in unknown:
    pre=F[t-1]@P[label].T;z=np.maximum((pre*E).sum(axis=1),1e-250)
    counts[label]+=P[label]*((E/z[:,None]).T@F[t-1])
   B=E[:,np.argsort(fixed[label])] if label in fixed else E@P[label]
   B/=np.maximum(B.max(axis=1,keepdims=True),1e-250)
  check()
 return counts,loss/max(1,total),total

def initialise(p,seed,exclusions=()):
 n=p.get('n',83);a=p.get('a',27);rs=list(range(0,81,3)) if (n,a)==(83,27) else [n*i//a for i in range(a)];fixed={int(k):v for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,list(range(n)));unknown=set(range(a))-set(fixed);rng=np.random.default_rng(seed);P=np.zeros((a,n,n));mask=np.ones_like(P)
 # The full unknown move is cyclic advance followed by the sparse T action.
 for j in range(a):
  mask[j,rs,rs[j]]=0
  if j in fixed:P[j]=np.eye(n)[(np.asarray(fixed[j])+1)%n]
  else:
   z=np.full((n,n),p.get('support',4)/(n*max(1,n-1)));z[np.arange(n),(np.arange(n)+1)%n]=1-p.get('support',4)/n;z*=np.exp(rng.normal(0,.15,(n,n)));P[j]=sinkhorn(z,mask[j],40)
 for j,r,v in exclusions:mask[j,r,(v+1)%n]=0
 # Diagnostic oracle: supply only support membership, never image values.
 for name,support in p.get('oracle_supports',{}).items():
  j=int(name);support=set(support)
  for r in range(n):
   allowed=support-{r} if r in support else {r}
   for v in range(n):
    if v not in allowed:mask[j,r,(v+1)%n]=0
 for j in unknown:P[j]=sinkhorn(P[j],mask[j],30)
 return P,unknown,mask

def relax(p,seconds,seed=1254,max_iterations=240,exclusions=(),progress=None):
 start=time.monotonic();P,unknown,mask=initialise(p,seed,exclusions);n=p.get('n',83);a=p.get('a',27);best=None;history=[];checks=0
 def check():
  nonlocal checks
  checks+=1
  if time.monotonic()-start>=seconds:raise TimeoutError
 # Iterations are capped as well as wall-timed. Three deterministic restarts.
 for restart in range(3):
  P,unknown,mask=initialise(p,seed+restart,exclusions)
  for it in range(max_iterations//3):
   try:check();cnt,loss,obs=em_step(p,P,unknown,mask,check)
   except TimeoutError:break
   if best is None or loss<best[0]:best=(loss,P.copy())
   temp=max(.7,1.35-.65*it/35)
   for j in unknown:
    prior=np.full((n,n),.02/max(1,n-1));prior[np.arange(n),(np.arange(n)+1)%n]=.4
    target=sinkhorn(np.power(cnt[j]+prior,1/temp),mask[j],20);P[j]=sinkhorn(.45*P[j]+.55*target,mask[j],12)
   # Store the final updated tables as well; selection uses the next pass loss.
   history.append(dict(restart=restart,iteration=it,loss=loss,observations=obs+len(p['crib']),seconds=time.monotonic()-start))
   if progress:progress(history[-1])
   if time.monotonic()-start>=seconds:break
  if time.monotonic()-start>=seconds:break
 if best is None:best=(float('inf'),P)
 P=best[1];Tprob=P[:,:,((np.arange(n)+1)%n)]
 return Tprob,dict(seconds=time.monotonic()-start,iterations=len(history),best_surrogate_loss=best[0],history=history,unknown=sorted(unknown),all_observations_per_pass=sum(map(len,p['crib'])),checks=checks,row_error=float(np.max(abs(Tprob.sum(axis=2)-1))),column_error=float(np.max(abs(Tprob.sum(axis=1)-1))),scope='Approximate soft row marginals; not exact posterior, not legal permutation until certified.')

def row_choices(probs,unknown):
 out=[]
 for j in unknown:
  for r,row in enumerate(probs[j]):
   rank=np.argsort(-row,kind='stable');v=int(rank[0]);out.append(dict(letter=j,row=r,value=v,confidence=float(row[v]),margin=float(row[v]-row[rank[1]])))
 return sorted(out,key=lambda z:(-z['confidence'],-z['margin'],z['letter'],z['row']))
