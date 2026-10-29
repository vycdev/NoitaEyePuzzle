#!/usr/bin/env python3
"""Step 276 independent source-clock and likelihood preparation; synthetic only."""
import itertools, json, math, os, hashlib, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import beta

ROOT=Path(__file__).resolve().parent
BOUNDS=[(-9,-2),(-9,-1),(-8,8),(-5,2),(-2,2),(-2,2)]
START=np.array([-4.4,-4.4,0.,-.5,0.,0.])
def clocks(a,b):
    n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),None)
    if d is None or d==0 or d+1>=n:return []
    result=[]; prior=1; last=d
    for t in range(d+1,min(n,d+33)):
        agree=int(a[t]==b[t]); gap=t-last if agree else 0
        result.append((t-d,agree,prior,prior+1-agree,gap,t))
        if not agree: prior+=1;last=t
    return result

def features(rows):
    return np.asarray([[a,j,g,l] for l,a,j,jc,g,t in rows],dtype=float).reshape(-1,4)

def prob(x, b):
    # The public predictor accepts only plaintext-derived clock features and coefficients.
    if x.ndim!=2 or x.shape[1]!=4:raise ValueError('plaintext clock feature schema')
    a,j,g,l=x.T
    if np.any((a!=0)&(a!=1)) or np.any(j<1) or np.any(l<1) or np.any(l>32) or np.any(g<0):raise ValueError('invalid clock')
    q=expit(b[1]); s=expit(b[2]-np.exp(b[3])*(j-1)+b[4]*np.log1p(g)+b[5]*np.log(l))
    return np.where(a==1,q+(1-q)*s,expit(b[0]))

def objective(b,x,y):
    a,j,g,l=x.T; q=expit(b[1]); z=b[2]-np.exp(b[3])*(j-1)+b[4]*np.log1p(g)+b[5]*np.log(l); s=expit(z); p=np.where(a==1,q+(1-q)*s,expit(b[0])); p=np.clip(p,1e-15,1-1e-15)
    f=-np.sum(y*np.log(p)+(1-y)*np.log1p(-p))+.005*np.dot(b[2:],b[2:]); scale=(p-y)/(p*(1-p)); ds=(1-q)*s*(1-s); yes=(a==1); no=~yes
    grad=np.empty(6);grad[0]=np.sum(scale[no]*p[no]*(1-p[no]));grad[1]=np.sum(scale[yes]*q*(1-q)*(1-s[yes]));v=scale[yes]*ds[yes];grad[2]=np.sum(v);grad[3]=np.sum(v*(-np.exp(b[3])*(j[yes]-1)));grad[4]=np.dot(v,np.log1p(g[yes]));grad[5]=np.dot(v,np.log(l[yes]));grad[2:]+=.01*b[2:]
    return f,grad

def fit(x,y):return minimize(objective,START,args=(x,y),jac=True,bounds=BOUNDS,method='L-BFGS-B',tol=1e-9,options={'maxiter':1000})

def scalar(b,row,y):
    l,a,j,jc,g,t=row; p=1/(1+math.exp(-b[0])) if not a else 1/(1+math.exp(-b[1]))+(1-1/(1+math.exp(-b[1])))/(1+math.exp(-(b[2]-math.exp(b[3])*(j-1)+b[4]*math.log1p(g)+b[5]*math.log(l))))
    return -(math.log(p) if y else math.log1p(-p))

def prep():
    checks={}; count=0
    for n in range(2,10):
        for bits in itertools.product((0,1),repeat=n):
            a=[0]*(n+1);b=[0]+list(bits); c=clocks(a,b)
            d=next((i for i in range(1,n+1) if b[i]),None)
            expected=[]
            if d is not None and d+1<len(b):
                for t in range(d+1,len(b)):
                    hist=[i for i in range(d,t) if b[i]]
                    expected.append((t-d,int(not b[t]),len(hist),len(hist)+b[t],t-hist[-1] if not b[t] else 0,t))
            assert c==expected;count+=1
    checks['exhaustive_histories']=count
    assert not clocks([0,0],[0,0]) and not clocks([0,0],[1,0]) and not clocks([0,0],[0,1])
    c=clocks([0]*50,[0,1]+[0]*48);assert len(c)==32 and [c[i-1][0] for i in (1,4,8,16,32)]==[1,4,8,16,32]
    checks['boundary_zero_clipping']=True
    rng=np.random.default_rng(27601); rows=[]
    for _ in range(100):
        a=[0]*42;b=[0,1]+rng.integers(0,2,40).tolist();rows.extend(clocks(a,b))
    x=features(rows);y=rng.integers(0,2,len(rows));b=np.array([-4.,-3.,.4,-.3,.4,-.4]);f,g=objective(b,x,y)
    eps=1e-5; finite=np.array([(objective(b+np.eye(6)[i]*eps,x,y)[0]-objective(b-np.eye(6)[i]*eps,x,y)[0])/(2*eps) for i in range(6)])
    checks['gradient_max_abs']=float(np.max(abs(finite-g)));assert checks['gradient_max_abs']<1e-5
    scalar_sum=sum(scalar(b,r,int(v)) for r,v in zip(rows,y))+.005*np.dot(b[2:],b[2:]); checks['scalar_likelihood_difference']=abs(scalar_sum-f);assert checks['scalar_likelihood_difference']<1e-8
    for b0 in (np.array([z[k] for z in BOUNDS]) for k in (0,1)):
        assert np.all(np.isfinite(prob(x,b0))) and np.isfinite(objective(b0,x,y)[0])
    checks['bound_stability']=True
    return checks
if __name__=='__main__': print(json.dumps(prep(),indent=2))
