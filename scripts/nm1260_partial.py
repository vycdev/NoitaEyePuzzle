"""Conditional L100 practice-puzzle pilot with latent-letter soft weights.

This optional surrogate averages letter actions and reader evidence. Its
factorization is approximate; only the original exact replay certifies.
"""
from nm1260_solver import *
from nm1260_soft import model_banks
from nm1260_inherited import sinkhorn,initialise

def mixture_evidence(pre,y,alpha,rs):
 n=len(pre);w=np.zeros(n);w[np.asarray(rs)]=alpha;E=np.tile(1-(1-1e-4)*w,(n,1));E[y]=1e-4+(1-1e-4)*w
 return sinkhorn(pre*E,iterations=5),E

def partial_relax(p,seconds=240):
 start=time.monotonic();n=p.get('n',83);a=p.get('a',27);rs=model_banks(n,a);Q,bm,qmask=bootstrap(p);P,unknown,mask=initialise(p,1260);prior=np.ones(a)
 for rr in p['crib']:
  for x in rr:
   if x is not None:prior[x]+=1
 prior/=prior.sum();post=[]
 for rr in p['crib']:
  z=np.tile(prior,(len(rr),1))
  for t,x in enumerate(rr):
   if x is not None:z[t]=np.eye(a)[x]
  post.append(z)
 fixed={int(k):v for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,list(range(n)));best=None;history=[]
 groups=model.union_source([],lengths=list(map(len,p['crib'])),extra=[((b,t+i),(c,u+i)) for b,t,c,u,l in p.get('copies',[]) for i in range(l)])
 for it in range(240):
  if time.monotonic()-start>=seconds:break
  cnt=np.zeros_like(P);ncnt=np.zeros_like(Q);loss=0.;obs=0;newpost=[]
  # Supplied actions participate literally in each latent-action mixture.
  for j,row in fixed.items():P[j]=np.eye(n)[(np.asarray(row)+1)%n]
  for bi,(text,ct) in enumerate(zip(p['crib'],p['ciphertext'])):
   L=len(text);F=np.empty((L,n,n));evidence_tables=[];mixes=[];nextpost=post[bi].copy();pre=Q
   for t,y in enumerate(ct):
    if t:
     mix=np.tensordot(nextpost[t-1],P,axes=(0,0));mixes.append(mix);pre=F[t-1]@mix.T
    alpha=post[bi][t]*pre[y,np.asarray(rs)];norm=max(float(alpha.sum()),1e-250);loss-=math.log(norm);obs+=1;alpha/=norm
    if text[t] is None:nextpost[t]=.5*post[bi][t]+.5*alpha
    F[t],E=mixture_evidence(pre,y,alpha,rs);evidence_tables.append(E)
   B=np.ones((n,n))
   for t in range(L-1,0,-1):
    E=B*evidence_tables[t];E/=np.maximum(E.max(axis=1,keepdims=True),1e-250);mix=mixes[t-1];pre=F[t-1]@mix.T;z=np.maximum((pre*E).sum(axis=1),1e-250);base=(E/z[:,None]).T@F[t-1]
    for j in unknown:
     w=float(nextpost[t-1,j])
     if w>1e-6:cnt[j]+=w*P[j]*base
    B=E@mix;B/=np.maximum(B.max(axis=1,keepdims=True),1e-250)
   z=F[0]*B;z/=np.maximum(z.sum(axis=1,keepdims=True),1e-250);ncnt+=z;newpost.append(nextpost)
  loss/=max(1,obs)
  if best is None or loss<best[0]:best=(loss,P.copy(),Q.copy(),[v.copy() for v in post])
  temp=max(.7,1.25-.55*it/50)
  for j in unknown:
   pr=np.full((n,n),.02/max(1,n-1));pr[np.arange(n),(np.arange(n)+1)%n]=.4;target=sinkhorn((cnt[j]+pr)**(1/temp),mask[j],20);P[j]=sinkhorn(.45*P[j]+.55*target,mask[j],12)
  Q=sinkhorn(.5*Q+.5*sinkhorn((ncnt+1e-4)**(1/temp),qmask,30),qmask,30);post=newpost
  for group in groups:
   known=[p['crib'][b][t] for b,t in group if p['crib'][b][t] is not None]
   if known:z=np.eye(a)[known[0]]
   else:
    z=np.exp(np.mean([np.log(np.maximum(post[b][t],1e-250)) for b,t in group],axis=0));z/=z.sum()
   for b,t in group:post[b][t]=z.copy()
  history.append(dict(iteration=it,loss=loss,seconds=time.monotonic()-start,observations=obs))
 if best is None:best=(float('inf'),P,Q,post)
 loss,P,Q,post=best
 return P[:,:,((np.arange(n)+1)%n)],Q,post,dict(seconds=time.monotonic()-start,iterations=len(history),best_surrogate_loss=loss,history=history,bootstrap=bm,known_letters=sum(x is not None for rr in p['crib'] for x in rr),letter_posterior='Per-observation reader evidence and action mixtures, copy-group log averaging; projected heuristic, no exact posterior claim',all_observations_per_pass=sum(map(len,p['crib'])))

def solve_partial(p,output):
 start=time.monotonic();probs,Q,post,meta=partial_relax(p,min(240,p['cap']*.45));np.save(str(output)+'.marginals.npy',probs);np.save(str(output)+'.names.npy',Q);write(str(output)+'.soft.json',meta);write(str(output)+'.letters.json',[v.tolist() for v in post]);filled=[np.argmax(z,axis=1).tolist() for z in post];key,rounded=round_tables(dict(p,crib=filled,fixed_q=hard(Q)),probs,output)
 if not key:
  for q in name_alternatives(Q):
   T=rounded['best_T'];pt=model.decode(p['ciphertext'],model.pulls(T),q)
   if pt is None:continue
   candidate=dict(T=T,q=q,plaintext=pt)
   try:model.verify(p,candidate)
   except (AssertionError,ValueError,TypeError):continue
   key=candidate;break
 if key:model.verify(p,key);out=dict(status='SAT',reason='EXACT_LEGAL_PARTIAL_TEXT_REPLAY',keys=[key],rounding=rounded,soft=meta,seconds=time.monotonic()-start,complete=False)
 else:out=exact(p,output,probs,rounded,Q);out.update(rounding=rounded,soft=meta)
 write(output,out);return out
