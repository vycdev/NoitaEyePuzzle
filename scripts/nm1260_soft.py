"""Joint reset-card names and sparse letter-move practice-puzzle smoother.

Q[glyph,reset_card] acts only at reset/output. As in1254, projected card
tables are a surrogate, not a calibrated likelihood or a key certificate.
"""
from nm1260_inherited import *
from scipy.optimize import linear_sum_assignment

def hard(Q):return linear_sum_assignment(-np.log(np.maximum(Q,1e-250)))[1].tolist()

def anchors(p):
 n=p.get('n',83);a=p.get('a',27);rs=model_banks(n,a);mask=np.ones((n,n));pins={};conflicts=[]
 fixed={int(k):v for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,list(range(n)))
 for text,ct in zip(p['crib'],p['ciphertext']):
  deck=list(range(n))
  for x,y in zip(text,ct):
   if x is None:break
   v=deck[rs[x]]
   if (y in pins and pins[y]!=v) or any(g!=y and u==v for g,u in pins.items()):conflicts.append([y,v])
   else:pins[y]=v
   if x not in fixed:break
   deck=[deck[(u+1)%n] for u in fixed[x]]
 for y,v in pins.items():mask[y,:]=0;mask[:,v]=0;mask[y,v]=1
 return mask,pins,conflicts

def model_banks(n,a):return list(range(0,81,3)) if (n,a)==(83,27) else [n*i//a for i in range(a)]

def bootstrap(p):
 n=p.get('n',83);a=p.get('a',27);rs=model_banks(n,a);fixed={int(k):v for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,list(range(n)));score=np.zeros((n,n));mask,pins,conflicts=anchors(p)
 for text,ct in zip(p['crib'],p['ciphertext']):
  deck=list(range(n));m=0
  for x,y in zip(text,ct):
   if x is None:break
   score[y,deck[rs[x]]]+=math.exp(-4*m/n)
   if x not in fixed:m+=1
   T=fixed.get(x,list(range(n)));deck=[deck[(u+1)%n] for u in T]
 Q=sinkhorn(np.exp(np.minimum(score*5,60)),mask,100)
 return Q,dict(hard=hard(Q),anchors=pins,anchor_conflicts=conflicts,score=score.tolist()),mask

def joint_step(p,P,Q,unknown,check):
 n=p.get('n',83);a=p.get('a',27);rs=model_banks(n,a);counts=np.zeros_like(P);names=np.zeros_like(Q);loss=0.;total=0
 fixed={int(k):(np.asarray(v)+1)%n for k,v in p.get('fixed_actions',{}).items()};fixed.setdefault(0,(np.arange(n)+1)%n)
 for text,ct in zip(p['crib'],p['ciphertext']):
  check();L=len(text);F=np.empty((L,n,n));loss-=math.log(max(float(Q[ct[0],rs[text[0]]]),1e-250));total+=1;F[0]=evidence(Q,ct[0],rs[text[0]])
  for t in range(1,L):
   j=text[t-1];pre=F[t-1][:,fixed[j]] if j in fixed else F[t-1]@P[j].T
   loss-=math.log(max(float(pre[ct[t],rs[text[t]]]),1e-250));total+=1;F[t]=evidence(pre,ct[t],rs[text[t]])
  B=np.ones((n,n))
  for t in range(L-1,0,-1):
   j=text[t-1];E=B.copy();E[ct[t],:]*=1e-4;E[:,rs[text[t]]]*=1e-4;E[ct[t],rs[text[t]]]=B[ct[t],rs[text[t]]];E/=np.maximum(E.max(axis=1,keepdims=True),1e-250)
   if j in unknown:
    pre=F[t-1]@P[j].T;z=np.maximum((pre*E).sum(axis=1),1e-250);counts[j]+=P[j]*((E/z[:,None]).T@F[t-1])
   B=E[:,np.argsort(fixed[j])] if j in fixed else E@P[j];B/=np.maximum(B.max(axis=1,keepdims=True),1e-250)
  z=F[0]*B;z/=np.maximum(z.sum(axis=1,keepdims=True),1e-250);names+=z
 return counts,names,loss/max(1,total),total

def joint_relax(p,seconds=240,seed=1260,max_iterations=480):
 start=time.monotonic();n=p.get('n',83);a=p.get('a',27);boot,bmeta,qmask=bootstrap(p);best=None;history=[]
 def check():
  if time.monotonic()-start>=seconds:raise TimeoutError
 for restart in range(3):
  P,unknown,mask=initialise(p,seed+restart);Q=boot.copy()
  if restart:Q=sinkhorn(Q**(.7 if restart==1 else 1.4),qmask,40)
  for it in range(max_iterations//3):
   try:check();cnt,ncnt,loss,obs=joint_step(p,P,Q,unknown,check)
   except TimeoutError:break
   if best is None or loss<best[0]:best=(loss,P.copy(),Q.copy())
   temp=max(.7,1.25-.55*it/50)
   for j in unknown:
    prior=np.full((n,n),.02/max(1,n-1));prior[np.arange(n),(np.arange(n)+1)%n]=.4
    target=sinkhorn((cnt[j]+prior)**(1/temp),mask[j],20);P[j]=sinkhorn(.45*P[j]+.55*target,mask[j],12)
   target=sinkhorn((ncnt+1e-4)**(1/temp),qmask,30);Q=sinkhorn(.5*Q+.5*target,qmask,30)
   history.append(dict(restart=restart,iteration=it,loss=loss,seconds=time.monotonic()-start,names=hard(Q)))
  if time.monotonic()-start>=seconds:break
 if best is None:best=(float('inf'),P,Q)
 loss,P,Q=best
 return P[:,:,((np.arange(n)+1)%n)],Q,dict(seconds=time.monotonic()-start,iterations=len(history),best_surrogate_loss=loss,bootstrap=bmeta,history=history,all_observations_per_pass=sum(map(len,p['crib'])),anchor_conflicts=bmeta['anchor_conflicts'],scope='Joint projected heuristic; exact replay alone certifies.')
