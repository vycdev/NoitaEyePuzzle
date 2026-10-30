"""Numpy/scipy only; train-only preprocessing, grouped nested CV, fixed directions."""
import numpy as np
from scipy.optimize import minimize,minimize_scalar
from scipy.special import expit,logsumexp
from scipy.stats import rankdata
PENALTIES=[.01,.1,1.,10.,100.]
K_GRID=[3,7,15,31]
def auc(y,p):
 a=np.asarray(p)[np.asarray(y)==1];b=np.asarray(p)[np.asarray(y)==0]
 return float(np.mean((a[:,None]>b)+.5*(a[:,None]==b)))
def folds(g):
 unique=sorted(set(map(int,g)));counts=[0,0];mapping={}
 for k in unique:
  lang=int(k%9>=3);mapping[k]=counts[lang]%4;counts[lang]+=1
 return np.array([mapping[int(k)] for k in g])
def fit_log(X,y,penalty):
 mean=X.mean(0);scale=X.std(0);scale[scale<1e-10]=1;Z=np.c_[np.ones(len(X)),(X-mean)/scale]
 def fun(w):
  z=Z@w;p=expit(z);v=np.sum(np.logaddexp(0,z)-y*z)+penalty*.5*np.sum(w[1:]**2)
  grad=Z.T@(p-y);grad[1:]+=penalty*w[1:];return v,grad
 opt=minimize(fun,np.zeros(Z.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':300,'ftol':1e-10,'gtol':1e-6})
 if not opt.success and np.max(np.abs(opt.jac))>1e-3:raise RuntimeError(opt.message)
 return dict(kind='logistic',mean=mean,scale=scale,w=opt.x,penalty=penalty)
def rank_transform(X,reference):
 return np.array([[(np.searchsorted(r,x,'left')+np.searchsorted(r,x,'right'))/(2*len(r)) for r,x in zip(reference,row)] for row in X])
def fit_knn(X,y,k):
 ref=np.sort(X,axis=0).T
 return dict(kind='knn',ref=ref,Z=rank_transform(X,ref),y=y,k=k)
def predict(m,X):
 if m['kind']=='logistic':return expit(m['w'][0]+((X-m['mean'])/m['scale'])@m['w'][1:])
 Z=rank_transform(X,m['ref']);d=np.sum((Z[:,None,:]-m['Z'][None,:,:])**2,axis=2);k=min(m['k'],len(m['Z']))
 # Stable sorting makes tied-neighbour handling seed-free and reproducible.
 ix=np.argsort(d,axis=1,kind='stable')[:,:k];return (np.sum(m['y'][ix],axis=1)+.5)/(k+1)
def loss(y,p):return float(-np.mean(y*np.log(np.clip(p,1e-10,1))+(1-y)*np.log(np.clip(1-p,1e-10,1))))
def tune(X,y,g,kind):
 f=folds(g);grid=PENALTIES if kind=='logistic' else K_GRID;errors=[]
 for param in grid:
  p=np.zeros(len(y))
  for k in range(4):
   tr=f!=k;te=~tr;model=(fit_log if kind=='logistic' else fit_knn)(X[tr],y[tr],param);p[te]=predict(model,X[te])
  errors.append(loss(y,p))
 at=int(np.argmin(errors));return grid[at],errors
def nested(X,y,g,kind):
 f=folds(g);p=np.zeros(len(y));settings=[]
 for k in range(4):
  tr=f!=k;te=~tr;param,errors=tune(X[tr],y[tr],g[tr],kind);m=(fit_log if kind=='logistic' else fit_knn)(X[tr],y[tr],param);p[te]=predict(m,X[te]);settings.append(dict(fold=k,param=param,inner_loss=errors))
 return dict(AUC=auc(y,p),logloss=loss(y,p),folds=settings,predictions=p)
def bootstrap(y,p,g,seed=320300000,B=2000):
 # Same bootstrap weight for both arms of each source/key group; language stratified.
 unique=np.unique(g);a=np.array([p[(g==i)&(y==1)][0] for i in unique]);b=np.array([p[(g==i)&(y==0)][0] for i in unique]);M=(a[:,None]>b)+.5*(a[:,None]==b)
 rng=np.random.default_rng(seed);w=np.zeros((B,len(unique)))
 for language in [0,1]:
  inds=np.flatnonzero((unique%9>=3)==language);z=rng.multinomial(len(inds),np.ones(len(inds))/len(inds),size=B);w[:,inds]=z
 vals=np.sum((w@M)*w,axis=1)/len(unique)**2
 return dict(AUC=float(np.mean(M)),CI95=np.quantile(vals,[.025,.975]).tolist(),bootstrap_groups=len(unique),bootstrap_replicates=B)
def fit_soft(X,y,penalty):
 mean=X.mean(0);scale=X.std(0);scale[scale<1e-10]=1;Z=np.c_[np.ones(len(X)),(X-mean)/scale];K=int(max(y))+1;Y=np.eye(K)[y]
 def fun(w):
  W=w.reshape(Z.shape[1],K);a=Z@W;l=a-logsumexp(a,axis=1)[:,None];p=np.exp(l);grad=Z.T@(p-Y);grad[1:]+=penalty*W[1:]
  return -np.sum(Y*l)+.5*penalty*np.sum(W[1:]**2),grad.ravel()
 opt=minimize(fun,np.zeros(Z.shape[1]*K),jac=True,method='L-BFGS-B',options={'maxiter':400,'ftol':1e-10})
 if not opt.success and np.max(np.abs(opt.jac))>1e-3:raise RuntimeError(opt.message)
 return dict(mean=mean,scale=scale,W=opt.x.reshape(Z.shape[1],K),penalty=penalty)
def logits(m,X):return np.c_[np.ones(len(X)),(X-m['mean'])/m['scale']]@m['W']
def probability(z,T):
 q=z/T;return np.exp(q-logsumexp(q,axis=-1,keepdims=True))
def temperature(z,y):
 def objective(logT):p=probability(z,np.exp(logT));return -np.mean(np.log(np.maximum(p[np.arange(len(y)),y],1e-12)))
 return float(np.exp(minimize_scalar(objective,bounds=(-2.3,4.6),method='bounded').x))
def reliability(y,p):
 conf=p.max(1);correct=(p.argmax(1)==y).astype(float);ece=0;bins=[]
 for lo,hi in zip(np.arange(0,1,.1),np.arange(.1,1.01,.1)):
  sel=(conf>=lo)&(conf<hi if hi<.999 else conf<=1);n=int(sum(sel))
  if n:acc=float(correct[sel].mean());c=float(conf[sel].mean());ece+=n/len(y)*abs(acc-c);bins.append(dict(lower=float(lo),upper=float(hi),n=n,accuracy=acc,confidence=c))
 return dict(ECE=ece,accuracy=float(correct.mean()),bins=bins)
def typical_fit(X,ref):
 mean=X.mean(0);scale=X.std(0);scale[scale<1e-10]=1;Z=(X-mean)/scale;cov=Z.T@Z/max(len(X)-1,1);cov=.5*cov+.5*np.eye(X.shape[1]);inv=np.linalg.inv(cov)
 def d(Q):v=(Q-mean)/scale;return np.einsum('ij,jk,ik->i',v,inv,v)
 return dict(mean=mean,scale=scale,inv=inv,reference=d(ref))
def typical_distance(m,X):v=(X-m['mean'])/m['scale'];return np.einsum('ij,jk,ik->i',v,m['inv'],v)
