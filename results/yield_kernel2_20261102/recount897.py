"""Independent literal counter. Imports no production census/counter/forecast."""
import json,itertools,gzip,math,collections
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import minimize,brentq
from scipy.special import expit,ndtr,ndtri
from numpy.polynomial.hermite import hermgauss

def independent(pt,S,tree):
 rows=[];bins=[0]*5
 for pair,(a,b,f)in enumerate(tree):
  for lag in range(1,65):
   at=f+lag;depth=0
   for j in range(at,f,-1):
    if pt[a][j]!=pt[b][j]:break
    depth+=1
   start=lag-depth+1 if depth else lag
   length=depth
   if depth:
    for j in range(lag+1,65):
     if pt[a][f+j]!=pt[b][f+j]:break
     length+=1
   hs=[sum(pt[a][f+j]==pt[b][f+j] for j in range(max(1,start-w),start)) for w in(8,16,32)]
   end=None
   for j in range(start-1,0,-1):
    if pt[a][f+j]==pt[b][f+j]:end=j;break
   gap=64 if end is None else start-end-1
   pr=0
   if end is not None:
    for j in range(end,0,-1):
     if pt[a][f+j]!=pt[b][f+j]:break
     pr+=1
   bb=sum(lag>e for e in(4,8,16,32))
   rows.append([lag,depth,length,*hs,gap,pr,pair,start,f,at,bb])
   if S is not None:bins[bb]+=int(S[a][at]==S[b][at])
 return rows,bins

def separate_ids(rows):
 out=[]
 def bucket(v,edges):return sum(v>=edge for edge in edges)
 for r in rows:
  lag=(r[0]-1)//4;d=min(24,r[1]);h8=bucket(r[3],[1,4,7,8,9]);h16=bucket(r[4],[1,4,8,12,16]);h32=bucket(r[5],[1,4,8,12,16,20,24,28,32]);gap=bucket(r[6],[1,2,3,4,5,9,17,64]);prev=bucket(r[7],[1,4,8,12,16,24])
  out.append([0,1+lag*25+d,401+(r[0]-1)%4,405+d*6+h8,555+d*6+h16,705+d*10+h32,955+gap*7+prev,1018+min(24,r[2]),1043+lag*10+h32,1203+[2,5,9,20,24].index(r[10])])
 return np.array(out,np.int32)

def rebuild_machine(folder,model):
 # Reconstruct each template census from saved raw plaintext, not template mask,
 # and every response from the two saved raw ciphertexts. Refit separately.
 cached={};xs=[];ys=[[]for _ in range(64)];alph={};raw=0
 with gzip.open(folder/'probes_I_ARC.jsonl.gz','rt')as f:
  for line in f:
   p=json.loads(line);ti=p['template'];ki=p['key_index'];alph[ki]=p['A'];raw+=1
   if ti not in cached:
    full,_=independent(p['pt'],None,[(0,1,p['fork'])]);selected=[full[j-1]for j in p['positions']]
    cached[ti]=selected;xs.extend(selected)
   ys[ki].extend(int(p['S'][0][p['fork']+j]==p['S'][1][p['fork']+j])for j in p['positions'])
 x=np.array(xs,np.int16);Y=np.array(ys,np.int8);ix=separate_ids(xs)
 expected=np.load(folder/'template_features.npy');assert np.array_equal(x,expected),'separate literal probe history'
 oldids=np.load(folder/'template_ids.npy');assert np.array_equal(ix,oldids),'separate feature encoding'
 nr,nc=ix.shape;X=coo_matrix((np.ones(ix.size),(np.repeat(np.arange(nr),nc),ix.ravel())),shape=(nr,1208)).tocsr()
 penalty=np.full(1208,4.);penalty[0]=.01;checks={}
 for A in (27,30):
  selected=[i for i in range(64)if alph[i]==A];y=Y[selected].sum(axis=0);n=np.full(nr,len(selected),float)
  def loss(b):
   scores=X.dot(b);prob=1/(1+np.exp(-scores));value=np.sum(n*np.logaddexp(0,scores)-y*scores)+np.dot(penalty*b,b)/2
   grad=np.asarray(X.transpose().dot(n*prob-y)).ravel()+penalty*b
   return value,grad
  init=np.zeros(1208);init[0]=math.log((sum(y)+.5)/(sum(n)-sum(y)+.5))
  r=minimize(loss,init,jac=True,method='L-BFGS-B',options=dict(maxiter=160,ftol=1e-11,gtol=1e-6,maxcor=15))
  original=np.array(model[str(A)]['beta']);delta=float(np.max(abs(expit(X@r.x)-expit(X@original))))
  # Floating reductions differ; the finite160-step estimator is sensitive to
  # L-BFGS roundoff. Check its predictive table to5e-4, and evaluate the original
  # coefficients' exact separately reconstructed objective as a second receipt.
  assert delta<5e-4,('separate fit predictive difference',A,delta)
  z=X@original;bucket=x[:,12]*2+(x[:,1]>=4);offset=[]
  for row in Y[selected]:
   def fn(v):
    zz=z+v[bucket];pr=expit(zz)
    return float(np.logaddexp(0,zz).sum()-np.dot(row,zz)+8*np.dot(v,v)),np.bincount(bucket,pr-row,minlength=10)+16*v
   rr=minimize(fn,np.zeros(10),jac=True,method='L-BFGS-B',options=dict(maxiter=80,ftol=1e-11));offset.append(rr.x)
  offdelta=float(np.max(abs(np.array(offset)-np.array(model[str(A)]['offsets']))));assert offdelta<1e-7
  pred=expit(z[None,:]+np.array(offset)[:,bucket]);rho=[];bounds={0};cursor=0
  for t in sorted(cached):cursor+=len(cached[t]);bounds.add(cursor)
  for b in range(5):
   pairs=[i for i in range(1,len(x))if i not in bounds and x[i,12]==b and x[i,1]>1 and x[i,9]==x[i-1,9] and x[i,0]==x[i-1,0]+1]
   ii=np.array(pairs,int);aa=Y[selected][:,ii]-pred[:,ii];bb=Y[selected][:,ii-1]-pred[:,ii-1]
   den=np.sqrt(pred[:,ii]*(1-pred[:,ii])*pred[:,ii-1]*(1-pred[:,ii-1]));corr=float(np.clip((aa*bb).sum()/max(1e-12,den.sum()),0,.95));p=float((pred[:,ii].mean()+pred[:,ii-1].mean())/2)
   nodes,ws=hermgauss(50);nodes*=2**.5;ws/=math.pi**.5;pp=float(np.clip(p,.002,.998));q=ndtri(pp);target=pp*pp+corr*pp*(1-pp)
   def eq(v):return float(np.dot(ws,ndtr((q-v**.5*nodes)/(1-v)**.5)**2))-target
   rv=0. if corr<=0 else .97 if eq(.97)<0 else float(brentq(eq,0,.97));rho.append(rv)
  rd=float(max(abs(a-b)for a,b in zip(rho,model[str(A)]['rho'])));assert rd<1e-7
  counts=np.zeros((5,6,2),int)
  for b in range(5):
   for d in range(6):
    mask=(x[:,12]==b)&(np.minimum(x[:,1],5)==d);counts[b,d]=[int(Y[selected][:,mask].sum()),int(mask.sum()*len(selected))]
  assert counts.tolist()==model[str(A)]['counts']
  checks[str(A)]=dict(fit_probability_max_difference=delta,key_offset_max_difference=offdelta,copula_max_difference=rd,counts_exact=True,objective_at_original=float(loss(original)[0]))
 return dict(machine='I_ARC',raw_probes=raw,scored_slots=int(Y.size),history_and_feature_ids_exact=True,alphabets=checks)
