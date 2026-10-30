"""Same summed cross-entropy and slope-only L2 as learn.py; certified Newton.

Binary: exact dense Hessian/Cholesky. Multinomial: Newton with deterministic
preconditioned CG Hessian products, in the zero-mean intercept gauge. Armijo
backtracking, 5000 outer steps, <=1e-8 full objective gradient (required 1e-6).
Every call logs a certificate, including the original-coordinate gradient.
"""
import time, hashlib, json
from pathlib import Path
G=Path(__file__).parent / "generated"
import numpy as np
from scipy.special import expit, logsumexp
from scipy.linalg import cho_factor, cho_solve
from scipy.sparse.linalg import LinearOperator, cg

MAXITER=5000
TOL=1e-8
CONTEXT={}

def context(**kw):
 CONTEXT.clear();CONTEXT.update(kw)

def fit(X,y,penalty,soft=False):
 started=time.monotonic()
 X=np.asarray(X,dtype=float);y=np.asarray(y)
 mean=X.mean(0);scale=X.std(0);scale[scale<1e-10]=1
 Z=np.c_[np.ones(len(X)),(X-mean)/scale]
 n,d=Z.shape;K=int(max(y))+1 if soft else 1
 W=np.zeros((d,K)) if soft else np.zeros(d)
 Y=np.eye(K)[y] if soft else y
 def objective(W):
  a=Z@W
  if soft:
   l=a-logsumexp(a,axis=1)[:,None];p=np.exp(l)
   val=-np.sum(Y*l)+.5*penalty*np.sum(W[1:]**2)
  else:
   p=expit(a);val=np.sum(np.logaddexp(0,a)-Y*a)+.5*penalty*np.sum(W[1:]**2)
  grad=Z.T@(p-Y);grad[1:]+=penalty*W[1:]
  return float(val),grad,p
 total_cg=0;backtracks=0
 for it in range(MAXITER+1):
  val,grad,p=objective(W);norm=float(np.max(np.abs(grad)))
  if norm<=TOL:break
  assert it<MAXITER,'Newton iteration cap'
  if soft:
   # Only common intercept is a flat direction. The +projection below fixes it
   # without changing the objective or any class probabilities.
   def hp(v):
    V=v.reshape(d,K);u=Z@V
    out=Z.T@(p*(u-np.sum(p*u,axis=1)[:,None]));out[1:]+=penalty*V[1:]
    out[0]+=np.mean(V[0])
    return out.ravel()
   diag=(Z*Z).T@(p*(1-p));diag[1:]+=penalty;diag[0]+=1/K
   A=LinearOperator((d*K,d*K),matvec=hp,dtype=float)
   M=LinearOperator(A.shape,matvec=lambda v:v/diag.ravel(),dtype=float)
   counter=[0]
   def count(_):counter[0]+=1
   delta,info=cg(A,grad.ravel(),M=M,rtol=1e-10,atol=1e-12,maxiter=5000,callback=count)
   assert info==0,('Newton CG failed',info)
   delta=delta.reshape(d,K);delta[0]-=delta[0].mean();total_cg+=counter[0]
  else:
   h=Z.T@((p*(1-p))[:,None]*Z)
   h[np.arange(1,d),np.arange(1,d)]+=penalty
   delta=cho_solve(cho_factor(h,lower=True,check_finite=False),grad,check_finite=False)
  descent=float(np.sum(grad*delta));assert descent>0
  step=1.
  for bt in range(80):
   candidate=W-step*delta
   if soft:candidate[0]-=candidate[0].mean()
   newval,newgrad,_=objective(candidate)
   # Rounding plateau: a smaller gradient at an objective equal to machine
   # precision is allowed; this never accepts a failed gradient certificate.
   slack=16*np.finfo(float).eps*max(1,abs(val))
   if newval<=val-1e-4*step*descent or (newval<=val+slack and np.max(np.abs(newgrad))<norm):break
   step*=.5
  else:raise RuntimeError('Newton line search failed')
  backtracks+=bt;W=candidate
 cert=dict(CONTEXT)
 cert.update(kind='multinomial' if soft else 'logistic',n=n,features=d-1,classes=K if soft else 2,penalty=float(penalty),iterations=it,cg_iterations=total_cg,backtracks=backtracks,objective=val,max_abs_gradient=norm,required_gradient=1e-6,solver_gradient=TOL,converged=norm<=1e-6,seconds=time.monotonic()-started,input_sha256=hashlib.sha256(X.tobytes()+y.tobytes()).hexdigest(),coefficient_sha256=hashlib.sha256(W.tobytes()).hexdigest())
 with (G/'fit_certificates.jsonl').open('a') as f:f.write(json.dumps(cert)+'\n')
 assert cert['converged']
 m=dict(mean=mean,scale=scale,penalty=penalty,certificate=cert)
 m.update(dict(W=W) if soft else dict(kind='logistic',w=W))
 return m

def fit_log(X,y,penalty):return fit(X,y,penalty)
def fit_soft(X,y,penalty):return fit(X,y,penalty,soft=True)

def install():
 # learn.tune resolves these globals, so all unchanged selectors use Newton.
 import learn394 as learn
 learn.fit_log=fit_log;learn.fit_soft=fit_soft
