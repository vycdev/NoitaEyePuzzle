"""Fix triple-bearing positions and enumerate depth differences by matching polynomials."""
from primary import *
from math import comb,factorial
from functools import lru_cache
from itertools import permutations

@lru_cache(None)
def pairs(n,k):
    return comb(n,2*k)*factorial(2*k)//(2**k*factorial(k)) if k>=0 and 2*k<=n else 0

def forbidden(I):
    # Number of matchings of each size in a disjoint union of paths
    prior,now=[1],[1]
    for i in sorted(I):
        nxt=now.copy()
        if i-1 in I:
            if len(nxt)==len(prior): nxt.append(0)
            for k,v in enumerate(prior): nxt[k+1]+=v
        prior,now=now,nxt
    return now

def inside(I,K,sign):
    # inclusion-exclusion for r forbidden pairs, s marked extra interior pairs:
    # each forced edge has weight z, each marked edge (z-1).
    A=Counter()
    for r,f in enumerate(forbidden(I)):
        for s in range(min(K,len(I)//2)-r+1):
            v=f*pairs(len(I)-2*r,s)
            for t in range(s+1):
                A[r+s,sign*(r+t)]+=v*comb(s,t)*(-1)**(r+s-t)
    return A

def spectrum(I,J,L,K):
    n=len(I)+len(J)+len(L)
    F=forbidden(L)
    M=[sum((-1)**r*f*pairs(n-2*d-2*r,K-d-r) for r,f in enumerate(F)) for d in range(K+1)]
    A,B=inside(I,K,1),inside(J,K,-1)
    H=Counter()
    for (a,i),v in A.items():
        for (b,j),w in B.items():
            if a+b<=K: H[i+j]+=v*w*M[a+b]
    assert min(H.values())>=0
    return +H

def exact(m,a,b,t):
    _,_,i,j,k,_,_=t
    c=Counter(m[a:b])
    S=sum(v==1 for v in c.values())
    K=sum(v==2 for v in c.values())
    U={q for q in range(a,b) if c[m[q]]<3}
    I=U.intersection(range(i+1,j))
    J=U.intersection(range(j+1,k))
    L=U-I-J
    d=len(I)+len(set(m[q] for q in range(i+1,j) if q not in U))
    e=len(J)+len(set(m[q] for q in range(j+1,k) if q not in U))
    assert b==len(m) or not c[m[b]] or c[m[b]]>=3
    assert a==0 or c[m[a-1]]!=2
    H=spectrum(I,J,L,K)
    H=Counter({k:v*factorial(S)*factorial(K) for k,v in H.items()})
    if a and a in U and c[m[a-1]]==1:
        assert a in L
        for k,v in spectrum(I,J,L-{a},K).items():
            H[k]-=v*factorial(S-1)*factorial(K)
    assert min(H.values())>=0
    return dict(sorted((d-e-z,v) for z,v in H.items() if v))

def toy():
    for seq in ([0,1,2,1,2,3,4,1,3],[1,2,3,1,4,2,1,3,5,4],[0,2,1,2,3,1,4,3,1,4,1]):
        for left in [99,next(v for v in seq if seq.count(v)==1)]:
            m=[left]+list(seq)
            a,b=1,len(m)
            C=Counter(seq)
            I=[i for i in range(a,b) if C[m[i]]<3]
            T=direct([m],[(0,a,b)])[0]
            counters=[Counter() for t in T]
            for w in set(permutations(m[i] for i in I)):
                y=m[:]
                for i,v in zip(I,w): y[i]=v
                if prev.legal(y):
                    for h,t in zip(counters,stack([y],[(0,a,b)])[0]):
                        h[t[-2]-t[-1]]+=1
            for t,h in zip(T,counters):
                assert exact(m,a,b,t)==h

def main():
    start=time.perf_counter()
    toy()
    x,R=prev.load()
    T=audit(x,R)[0]
    rows=[]
    for t in T:
        p,v,i,j,k,d,e=t
        a,b=next((a,b) for q,a,b in R if q==p and a<=i<b)
        H=exact(x[p],a,b,t)
        assert d-e in H
        prob=H.get(0,0)/sum(H.values())
        print(names[p],v,i,j,k,min(H),max(H),prob,flush=True)
        rows.append(dict(t=t,difference=H,p=prob,eligible=j-i!=k-j))
    out=dict(exact=rows)
    for arm in ['anchors','spans']:
        B=[]
        for p,a,b in R:
            C=Counter(x[p][a:b])
            B.append((p,[i for i in range(a,b) if arm=='spans' or C[x[p][i]]<=2]))
        hist=Counter()
        freq=Counter()
        for u in range(9999):
            y=prev.shuffle(x,B,rng(arm,u))
            U,_,H=audit(y,R)
            if arm=='anchors':
                assert [t[:5] for t in T]==[t[:5] for t in U]
                freq.update(i for i,t in enumerate(U) if t[-1]==t[-2])
            hist[len(H)]+=1
        print(arm,hist,freq,flush=True)
        out[arm]=dict(hist=hist,frequencies=freq)
    out['seconds']=time.perf_counter()-start
    (OUT/'conditional.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__': main()
