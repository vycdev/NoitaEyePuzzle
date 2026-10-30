"""Independent two-axis moment gathers, rational and float, step 521."""
import numpy as np
from fractions import Fraction
import gmpy2

def operators(U, counts, exact=False):
    n=U.shape[1]; a=len(counts)
    if exact:
        w=[gmpy2.mpz(x) for x in counts]; total=sum(w); den=total*total-sum(x*x for x in w)
    else:
        w=np.array(counts,dtype=float)/sum(counts); total=1.; den=1.-sum(w*w)
    if not den: raise ValueError('undefined unequal distribution')
    ix=[np.ix_(v,v) for v in U]
    def C(h):
        out=np.zeros((n,n),dtype=object if exact else float)
        for x,z in zip(w,ix): out += x*h[z]
        return out
    def B(h):
        tmp=np.zeros((n,n),dtype=object if exact else float)
        out=np.zeros((n,n),dtype=object if exact else float)
        for x,v in zip(w,U): tmp += x*h[v,:]
        for x,v in zip(w,U): out += x*tmp[:,v]
        for x,z in zip(w,ix): out -= (x*x)*h[z]
        return out if exact else out/den
    return C,B,w,total,den

def compute(U,r,counts,hist,L=64,exact=False):
    C,B,w,T,d=operators(U,counts,exact); N=U.shape[1]; H=sum(hist)
    D=B(np.eye(N,dtype=object if exact else float)); S=D*hist[1] if exact else D*(hist[1]/H)
    dp=d;tp=1; cum=hist[1]; out=[]
    for lag in range(1,L+1):
        same=sum(w[a]*S[r[a],r[a]] for a in range(len(w)))
        diff=sum(w[a]*w[b]*D[r[a],r[b]] for a in range(len(w)) for b in range(len(w)) if a!=b)
        if exact:
            val=Fraction(int(same),int(H*dp*tp*T))+Fraction(int(diff*(H-cum)),int(H*dp*d));out.append(val)
        else: out.append(float(same+(1-cum/H)*diff/d))
        if lag==L: break
        D=B(D);S=C(S)
        if exact:
            S=S*d+D*(gmpy2.mpz(hist[lag+1])*tp*T);dp*=d;tp*=T
        else: S+=D*(hist[lag+1]/H)
        cum+=hist[lag+1]
    return out
