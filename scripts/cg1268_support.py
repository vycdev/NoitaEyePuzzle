"""Discrete moved-card supports for the synthetic W(s) puzzle.

Each fitted action has exactly s active rows. Those rows map only to one
another and have zero diagonal; every other row is identity. Value EM and
support exchanges are distinct operations. An exchange is retained only if
the full projected forward emission loss improves. This is the inherited
soft-card likelihood surrogate, not a probability for an exact puzzle key.
"""
from cg1268_common import *
from cg1268_baseline import initialise, sinkhorn, evidence
from cg1268_soft import relax as warm_relax
from cg1268_legality import select_support
import numpy as np
from scipy.optimize import linear_sum_assignment

WARM_SECONDS = 120.
SUPPORT_SECONDS = 400.
RESTARTS = 3
MAX_STEPS = 180


def support_mask(allowed, pool):
 n=len(allowed);pool=sorted(pool);m=np.zeros((n,n));base=(np.arange(n)+1)%n
 outside=sorted(set(range(n))-set(pool));m[outside,base[outside]]=1
 for r in pool:
  for v in pool:
   if r!=v:m[r,base[v]]=allowed[r,base[v]]
 z=np.where(m[np.ix_(pool,base[pool])]>0,0.,np.inf)
 rr,cc=linear_sum_assignment(z)
 assert np.isfinite(z[rr,cc]).all(),'NO_LEGAL_SUPPORT_DERANGEMENT'
 return m


def project_values(weights, allowed, pool):
 """Exact hard support, doubly stochastic values inside its derangement mask."""
 n=len(weights);base=(np.arange(n)+1)%n;pool=sorted(pool)
 mask=support_mask(allowed,pool);out=np.zeros((n,n));outside=sorted(set(range(n))-set(pool));out[outside,base[outside]]=1
 ix=np.ix_(pool,base[pool]);out[ix]=sinkhorn(weights[ix],mask[ix],iterations=128)
 return out


def forward(p,P,check=lambda:None):
 n=p.get('n',83);a=p.get('a',27);rs=[n*i//a for i in range(a)] if (n,a)!=(83,27) else list(range(0,81,3));q=np.asarray(p['fixed_q']);fixed={int(k):(np.asarray(v)+1)%n for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,(np.arange(n)+1)%n);loss=0.;total=0
 for text,ct in zip(p['crib'],p['ciphertext']):
  check();f=evidence(np.eye(n)[q],ct[0],rs[text[0]])
  for t in range(1,len(text)):
   j=text[t-1];pre=f[:,fixed[j]] if j in fixed else f@P[j].T
   loss-=math.log(max(float(pre[ct[t],rs[text[t]]]),1e-250));total+=1;f=evidence(pre,ct[t],rs[text[t]])
 return loss/max(1,total)


def expectation(p,P,unknown,check=lambda:None):
 """Inherited smoother, with off-support derivative weights retained."""
 n=p.get('n',83);a=p.get('a',27);rs=[n*i//a for i in range(a)] if (n,a)!=(83,27) else list(range(0,81,3));q=np.asarray(p['fixed_q']);counts=np.zeros_like(P);gradient=np.zeros_like(P);loss=0.;total=0;fixed={int(k):(np.asarray(v)+1)%n for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,(np.arange(n)+1)%n)
 for text,ct in zip(p['crib'],p['ciphertext']):
  check();length=len(text);F=np.empty((length,n,n));F[0]=evidence(np.eye(n)[q],ct[0],rs[text[0]])
  for t in range(1,length):
   j=text[t-1];pre=F[t-1][:,fixed[j]] if j in fixed else F[t-1]@P[j].T
   loss-=math.log(max(float(pre[ct[t],rs[text[t]]]),1e-250));total+=1;F[t]=evidence(pre,ct[t],rs[text[t]])
  B=np.ones((n,n))
  for t in range(length-1,0,-1):
   j=text[t-1];E=B.copy();E[ct[t],:]*=1e-4;E[:,rs[text[t]]]*=1e-4;E[ct[t],rs[text[t]]]=B[ct[t],rs[text[t]]];E/=np.maximum(E.max(axis=1,keepdims=True),1e-250)
   if j in unknown:
    pre=F[t-1]@P[j].T;z=np.maximum((pre*E).sum(axis=1),1e-250);H=(E/z[:,None]).T@F[t-1];gradient[j]+=H;counts[j]+=P[j]*H
   B=E[:,np.argsort(fixed[j])] if j in fixed else E@P[j];B/=np.maximum(B.max(axis=1,keepdims=True),1e-250)
  check()
 return counts,gradient,loss/max(1,total),total


def propose(j,P,H,warm,allowed,pool,s,iteration):
 """Rank discrete one-row exchanges by their assignment linearization.

The ranking is a proposal only. A separate all-message forward evaluation
decides whether the support actually changes. No planted rows are inspected.
"""
 n=len(P);base=(np.arange(n)+1)%n;h=H[:,base];outside=sorted(set(range(n))-set(pool));pool=sorted(pool)
 if not outside:return None
 # Warm evidence and the current backward derivative both nominate new rows.
 warm_mass=1-warm[np.arange(n),base]
 strength={v:float(np.max(h[v,pool]-h[v,v])+np.max(h[pool,v]-np.diag(h)[pool])) for v in outside}
 entering=sorted(outside,key=lambda v:(-strength[v],v))[:8]
 entering+=sorted(outside,key=lambda v:(-float(warm_mass[v]),v))[:4]
 entering=list(dict.fromkeys(entering));ranked=[]
 for leave in pool:
  for enter in entering:
   new=sorted((set(pool)-{leave})|{enter});z=-h[np.ix_(new,new)].copy()
   for r,u in enumerate(new):
    for c,v in enumerate(new):
     if u==v or not allowed[u,base[v]]:z[r,c]=np.inf
   try:rr,cc=linear_sum_assignment(z)
   except ValueError:continue
   if not np.isfinite(z[rr,cc]).all():continue
   gain=float(-z[rr,cc].sum()-sum(h[v,v] for v in new))
   ranked.append((gain,leave,enter,new))
 if not ranked:return None
 ranked.sort(reverse=True);_,leave,enter,new=ranked[iteration%min(3,len(ranked))]
 # Preserve learned entries while giving the entering row and column mass.
 scale=H/np.maximum(H.mean(axis=1,keepdims=True),1e-250)
 weights=(.65*P+.35*warm+1e-3)*np.maximum(scale,1e-3)
 return project_values(weights,allowed,new),new,leave,enter


def rounded_replay(p,P,pools,unknown,allowed):
 """An early stop is earned only by the same exact all-message puzzle replay."""
 import cg1268_model as model
 n=p.get('n',83);a=p.get('a',27);base=(np.arange(n)+1)%n;fixed={int(k):v for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,list(range(n)));T=[]
 for j in range(a):
  if j in fixed:T.append(fixed[j]);continue
  pool=pools[j];z=-np.log(np.maximum(P[j][np.ix_(pool,base[pool])],1e-250));mask=support_mask(allowed[j],pool)[np.ix_(pool,base[pool])];z[mask==0]=np.inf
  rr,cc=linear_sum_assignment(z);row=list(range(n))
  for r,c in zip(rr,cc):row[pool[r]]=pool[c]
  T.append(row)
 try:model.verify(p,dict(T=T,q=p['fixed_q'],plaintext=p['crib']))
 except (AssertionError,ValueError,TypeError):return False
 return True


def relax(p,seconds,seed=1254,max_iterations=240,exclusions=(),progress=None):
 assert not p.get('oracle_supports') and not p.get('oracle_tables'),'NO_SUPPORT_OR_VALUE_ORACLE'
 start=time.monotonic();n=p.get('n',83);s=p['support'];base=(np.arange(n)+1)%n;history=[];moves=[];best=None;checks=0
 warm_time=min(WARM_SECONDS,seconds*.30)
 warm_T,meta=warm_relax(p,warm_time,seed,max_iterations,exclusions)
 warm=np.zeros_like(warm_T);warm[:,:,base]=warm_T
 _,unknown,allowed=initialise(p,seed,exclusions);unknown=sorted(unknown);rng=np.random.default_rng(seed);warm_finished=time.monotonic()
 def check():
  nonlocal checks
  checks+=1
  if time.monotonic()-start>=seconds:raise TimeoutError
 mass=1-warm_T[:,np.arange(n),np.arange(n)]
 for restart in range(RESTARTS):
  pools={};P=warm.copy()
  for j in unknown:
   scores=mass[j].copy()
   if restart:scores+=rng.gumbel(0,.13*restart,n)
   pool,_=select_support(scores,allowed[j],s);pools[j]=pool
   P[j]=project_values(warm[j]+.001,allowed[j],pool)
  restart_end=warm_finished+max(0.,seconds-(warm_finished-start))*(restart+1)/RESTARTS
  certified=False
  if rounded_replay(p,P,pools,unknown,allowed):
   best=(forward(p,P,check),P.copy(),{j:v[:]for j,v in pools.items()});break
  for it in range(MAX_STEPS):
   try:
    check();cnt,H,loss,obs=expectation(p,P,set(unknown),check)
    if best is None or loss<best[0]:best=(loss,P.copy(),{j:v[:]for j,v in pools.items()})
    temp=max(.7,1.2-.5*it/25)
    for j in unknown:
     target=project_values(np.power(cnt[j]+.02/max(1,s-1),1/temp),allowed[j],pools[j]);P[j]=project_values(.45*P[j]+.55*target,allowed[j],pools[j])
    current=forward(p,P,check)
    if best is None or current<best[0]:best=(current,P.copy(),{j:v[:]for j,v in pools.items()})
    if rounded_replay(p,P,pools,unknown,allowed):
     best=(current,P.copy(),{j:v[:]for j,v in pools.items()});certified=True;history.append(dict(restart=restart,iteration=it,loss=current,accepted=0,seconds=time.monotonic()-start,exact_early_replay=True));break
    accepted=0
    # Cycle through all letters; each attempt gets one real likelihood test.
    for j in [unknown[(3*it+k)%len(unknown)]for k in range(min(3,len(unknown)))]:
     proposal=propose(j,P[j],H[j],warm[j],allowed[j],pools[j],s,it)
     if proposal is None:continue
     table,pool,leave,enter=proposal;old=P[j].copy();P[j]=table;trial=forward(p,P,check)
     if trial<current-1e-9:
      moves.append(dict(restart=restart,iteration=it,letter=j,leave=leave,enter=enter,before=current,after=trial));current=trial;pools[j]=pool;accepted+=1
      if best is None or trial<best[0]:best=(trial,P.copy(),{jj:v[:]for jj,v in pools.items()})
     else:P[j]=old
    row=dict(restart=restart,iteration=it,loss=current,accepted=accepted,seconds=time.monotonic()-start);history.append(row)
    if progress:progress(row)
   except TimeoutError:break
   if time.monotonic()>=restart_end:break
  if certified or time.monotonic()-start>=seconds:break
 if best is None:
  # A completed warm fit still gives a legal-support table if the first
  # smoother pass consumes the remaining qualification budget.
  best=(float('inf'),P.copy(),{j:v[:]for j,v in pools.items()})
 selected=best[1];Tprob=selected[:,:,base]
 for j in unknown:
  actual=set(np.flatnonzero(1-np.diag(Tprob[j])>1e-8));assert actual==set(best[2][j]) and len(actual)==s,'HARD_SUPPORT_INVARIANT'
 return Tprob,dict(seconds=time.monotonic()-start,iterations=len(history)+meta['iterations'],support_iterations=len(history),best_surrogate_loss=best[0],history=history,support_moves=moves,accepted_support_moves=len(moves),support_pools=best[2],unknown=unknown,warm=meta,checks=checks,row_error=float(np.max(abs(Tprob.sum(axis=2)-1))),column_error=float(np.max(abs(Tprob.sum(axis=1)-1))),expected_widths=[float(n-np.trace(Tprob[j]))for j in unknown],width_max_error=max([abs(n-np.trace(Tprob[j])-s)for j in unknown]+[0.]),change='Exact-s discrete support latent; masked value EM; full projected-forward-loss-accepted one-row support exchanges; three restarts.',all_observations_per_pass=sum(map(len,p['crib'])),scope='Known whole text and card names; fitted soft likelihood surrogate; exact legality and replay remain independently required.')
