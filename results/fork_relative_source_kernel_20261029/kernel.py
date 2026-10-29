"""Small source-only return hazard. No state or output input in the forecast API."""
from common import *
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
from itertools import combinations
def history(pt):
    out=[]
    for i,j in combinations(range(len(pt)),2):
        a,b=pt[i],pt[j];end=min(len(a),len(b));d=next((t for t in range(end) if a[t]!=b[t]),end)
        if not 0<d<end:continue
        count=1;last=d
        for t in range(d+1,min(end,d+33)):
            agree=a[t]==b[t];gap=t-last if agree else 0
            out.append(dict(i=i,j=j,t=t,d=d,lag=t-d,agree=int(agree),j_pre=count,j_current=count+int(not agree),gap=gap))
            if not agree:count+=1;last=t
    return out
def design(rs):
    return np.array([[r['agree'],r['j_pre']-1,math.log1p(r['gap']),math.log(r['lag'])] for r in rs],dtype=float)
def probability(X,beta,derivative=False):
    a,j,g,l=X.T;b=np.asarray(beta);qd=expit(b[0]);q=expit(b[1]);decay=np.exp(b[3]);v=expit(b[2]-decay*j+b[4]*g+b[5]*l)
    p=(1-a)*qd+a*(q+(1-q)*v)
    if not derivative:return p
    D=np.zeros((len(X),6));D[:,0]=(1-a)*qd*(1-qd);D[:,1]=a*q*(1-q)*(1-v)
    dv=a*(1-q)*v*(1-v);D[:,2]=dv;D[:,3]=-dv*decay*j;D[:,4]=dv*g;D[:,5]=dv*l
    return p,D
def fit(rs):
    X=design(rs);y=np.array([r['return'] for r in rs]);proto=read('PROTOCOL.json');pen=np.array([0,0,.01,.01,.01,.01])
    def fun(b):
        p,D=probability(X,b,True);p=np.clip(p,1e-12,1-1e-12)
        loss=-np.sum(y*np.log(p)+(1-y)*np.log1p(-p))+.5*np.sum(pen*b*b)
        grad=D.T@((p-y)/(p*(1-p)))+pen*b
        return loss,grad
    result=minimize(fun,np.array(proto['initial']),jac=True,bounds=proto['bounds'],method='L-BFGS-B',options=dict(ftol=1e-9,gtol=1e-6,maxiter=1000))
    assert result.success,repr(result)
    return dict(coefficients=result.x.tolist(),success=bool(result.success),message=str(result.message),iterations=int(result.nit),negative_penalized_log_likelihood=float(result.fun),training_opportunities=len(rs),training_groups=len(set(r['group'] for r in rs)),ridge=pen.tolist(),effective=dict(disagree_floor=float(expit(result.x[0])),agree_floor=float(expit(result.x[1])),disagreement_decay=float(np.exp(result.x[3]))))
def forecast(pt,beta):
    rs=history(pt);p=probability(design(rs),beta);bins=[float(sum(v for v,r in zip(p,rs) if lo<=r['lag']<=hi)) for lo,hi in [(1,4),(5,8),(9,16),(17,32)]]
    total=sum(bins)
    return dict(S2=total,E8=(bins[0]+bins[1])/total if total else None,bins=bins,opportunities=len(rs))
