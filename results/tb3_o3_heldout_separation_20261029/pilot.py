#!/usr/bin/env python3
"""Frozen synthetic-only capability pilot for the proposed categorical menu."""
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import itertools,json,time
import numpy as np
from scipy.sparse import csr_matrix
MENU=sorted([(i,) for i in range(19)]+list(itertools.combinations(range(19),2)))
def cuts(x):
 return [np.quantile(v[~np.isnan(v)],[.25,.5,.75],method='inverted_cdf') if np.any(~np.isnan(v)) else np.array([-np.inf]*3) for v in x.T]
def bins(x,cut):
 return np.column_stack([np.where(np.isnan(v),4,np.searchsorted(c,v,side='left')) for v,c in zip(x.T,cut)]).astype(int)
def encode(x):
 return np.column_stack([x[:,a[0]] if len(a)==1 else x[:,a[0]]*5+x[:,a[1]] for a in MENU])
def sparse(z):
 sizes=np.array([5 if len(a)==1 else 25 for a in MENU]);starts=np.r_[0,np.cumsum(sizes)[:-1]]
 X=csr_matrix((np.ones(z.size),(np.repeat(np.arange(len(z)),len(MENU)),(z+starts).ravel())),shape=(len(z),sum(sizes)))
 return X,starts,sizes
def statistics(z,y,perms):
 X,starts,sizes=sparse(z);tot=np.asarray(X.sum(axis=0)).ravel();n=len(y); n1=y.sum()
 Y=np.column_stack([y]+[y[p] for p in perms]); a=(X.T @ Y).astype(float)
 diff=a-tot[:,None]*n1/n
 term=np.divide(diff*diff,tot[:,None],out=np.zeros_like(diff),where=tot[:,None]!=0)*(n*n/(n1*(n-n1)))
 stats=np.add.reduceat(term,starts,axis=0)
 mx=stats[:,1:].max(axis=0);return stats[:,0],mx

def choose(z,y):
 n=len(y);best=(-1,None)
 for j,a in enumerate(MENU):
  k=5 if len(a)==1 else 25
  counts=np.array([np.bincount(z[y==c,j],minlength=k) for c in (0,1)])
  n0=(y==0).sum();n1=(y==1).sum()
  p0=(counts[0,z[:,j]]-(y==0)+1)/(n0-(y==0)+k)
  p1=(counts[1,z[:,j]]-(y==1)+1)/(n1-(y==1)+k)
  pred=p1>=p0; ba=((pred[y==1].mean())+(~pred[y==0]).mean())/2
  if ba>best[0]+1e-12:best=(ba,j)
 return best

def predict(train,y,test,j):
 k=5 if len(MENU[j])==1 else 25
 counts=np.array([np.bincount(train[y==c,j],minlength=k) for c in (0,1)])
 p0=(counts[0,test[:,j]]+1)/((y==0).sum()+k);p1=(counts[1,test[:,j]]+1)/((y==1).sum()+k)
 return p1>=p0

def run():
 start=time.monotonic();rng=np.random.default_rng(211000000);null=shift=good=0;records=[]
 # Planned sample sizes: 128/group dev and held-out, singleton groups; nine fixed strata.
 for case in range(64):
  effect=case>=32
  x=rng.standard_normal((512,19));
  for j in range(1,19):x[:,j]=.3*x[:,j-1]+np.sqrt(1-.3**2)*x[:,j]
  y=np.tile(np.repeat([0,1],128),2);x[y==1,0]+=float(effect)
  z=bins(x,cuts(x[:256]));z=encode(z)
  # same approximate block sizes in each class, stable within each class
  block=np.tile(np.tile(np.arange(128)%9,2),2);held=y[256:]; blocks=block[256:]
  perms=[]
  for _ in range(999):
   p=np.arange(256)
   for b in range(9):
    idx=np.flatnonzero(blocks==b);p[idx]=rng.permutation(idx)
   perms.append(p)
  obs,mx=statistics(z[256:],held,perms);p=(1+np.count_nonzero(mx>=obs.max()-1e-12))/1000
  devba,j=choose(z[:256],y[:256]);pred=predict(z[:256],y[:256],z[256:],j)
  ba=(pred[held==1].mean()+(~pred[held==0]).mean())/2
  if effect:shift+=p<=.01;good+=ba>=.65
  else:null+=p<=.01
  records.append(dict(case=case,shift=effect,p=p,BA=ba,dev_BA=devba,selected=MENU[j]))
 print(json.dumps(dict(seed=211000000,null_detections=null,shift_detections=shift,shift_BA_ge_065=good,pass_gate=null<=2 and shift>=26 and good>=26,seconds=time.monotonic()-start,cases=records),indent=2,default=lambda x:x.item()))
if __name__=='__main__':run()
