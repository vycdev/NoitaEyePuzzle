"""Traversal B. Inverse impulse on raw y, simultaneous shifts, sorted forward sums."""
import numpy as np

def test(Y,coefs,laws,m=82):
    # For each output stream first use the zero-key linear inverse (no reference).
    # All possible keys translate every panel at a clock by the same arbitrary amount.
    n=max(map(len,Y))
    short=min(len(Y[0]),len(Y[6]))
    y=np.zeros((n,len(Y)),dtype='i4')
    lengths=np.array(list(map(len,Y)))
    for i,row in enumerate(Y):
        y[:len(row),i]=row
    A,B=np.array(coefs,dtype='i4').T
    # True if rank u translated by k (columns) is legal. Pack shifts for AND.
    shifts=(np.arange(m)[:,None]+np.arange(m))%m
    tables=np.packbits([np.isin(shifts,X) for X in laws.values()],axis=-1)
    answers=np.empty((len(coefs),2,len(laws)),dtype='u1')
    answers[:,0]=n
    answers[:,1]=short
    h=np.zeros((len(coefs),n+1),dtype='i4')
    h[:,0]=1
    run=np.arange(len(A))
    for t in range(n):
        if not len(run): break
        if t:
            h[run,t]=(-A[run]*h[run,t-1]-B[run]*h[run,t-2])%m
        u=(h[run,:t+1]@y[t::-1])%m
        for s,sel in enumerate((np.flatnonzero(lengths>t),[0,6])):
            if s and t>=short: continue
            idx=np.flatnonzero(np.any(answers[run,s]>t,axis=1))
            rows=u[idx][:,sel]
            for j,table in enumerate(tables):
                ok=np.bitwise_and.reduce(table[rows],axis=1).any(axis=1)
                bad=run[idx[~ok]]
                answers[bad,s,j]=np.minimum(answers[bad,s,j],t)
        run=run[(answers[run]>t+1).any(axis=(1,2))]
    return answers

def summed(x,a,b,m=82):
    v=np.asarray(x,dtype='i4')
    z=v.copy()
    z[...,1:]+=a*v[...,:-1]
    z[...,2:]+=b*v[...,:-2]
    return z%m

def records(x):
    return np.ascontiguousarray(x,dtype='u1').view('V'+str(x.shape[1])).ravel()

class Index:
    def __init__(self,x):
        self.x=x
    def join(self,Y,a,b,m=82):
        goal=(np.asarray(Y[0][:64])-np.asarray(Y[6][:64]))%m
        sums=summed(self.x[:,:20],a,b,m)
        # Index E4 forward sums, request F(E1)-dy for each E1 offset.
        right=records(sums)
        want=records((sums-goal[:20])%m)
        order=right.argsort()
        right=right[order]
        lo=right.searchsorted(want,side='left')
        hi=right.searchsorted(want,side='right')
        hits=sorted((int(i),int(j)) for i in np.flatnonzero(hi>lo) for j in order[lo[i]:hi[i]])
        out=[hits]
        for n in (40,64):
            out.append([(i,j) for i,j in out[-1] if np.array_equal(
                (summed(self.x[i,:n],a,b,m)-summed(self.x[j,:n],a,b,m))%m,goal[:n])])
        return out

def pinned(Y,X,a,b,x,z,n,m=82):
    # Subtract the E1 crib's forward equations from each physical row.
    # No key or reference translation selected.
    if not set(x[:n])<=set(X) or not set(z[:n])<=set(X):
        return False
    left=summed(x[:n],a,b,m)
    right=summed(z[:n],a,b,m)
    if np.any((left-right-Yarray(Y,0,n)+Yarray(Y,6,n))%m):
        return False
    for i,row in enumerate(Y):
        L=min(n,len(row))
        M=np.eye(L,dtype='i8')
        for t in range(1,L):
            M[t]=(M[t]-a*M[t-1]-(b*M[t-2] if t>1 else 0))%m
        if not np.isin((M@(Yarray(Y,i,L)-Yarray(Y,0,L)+left[:L]))%m,X).all():
            return False
    return True

def Yarray(Y,i,L):
    return np.asarray(Y[i][:L],dtype='i4')
