"""Small-ring exhaustive control with a separate direct support counter."""
import math
from itertools import product
import numpy as np
from model import events,endpoints,det,invert,rng
from decision import restore,replay

def structure(m):
    # Test bijection by mapping all pairs, without relying on determinants.
    pairs=list(product(range(m),repeat=2))
    legal=[]
    bad={}
    for M in product(range(m),repeat=4):
        a,b,c,d=M
        out=[((a*x+b*y)%m,(c*x+d*y)%m) for x,y in pairs]
        divisor=math.gcd(det(M),m)
        assert (len(set(out))==m*m)==(divisor==1)
        if divisor==1:
            legal.append((a*m+b,c*m+d))
            e,f,g,h=invert(M,m)
            assert [((e*x+f*y)%m,(g*x+h*y)%m) for x,y in out]==pairs
        else:
            bad[divisor]=bad.get(divisor,0)+1
            try: invert(M,m)
            except ValueError: pass
            else: raise AssertionError
    return legal,bad

def all_lifts(m,zs,legal):
    # No normalizing or deduplicating. Enumerate all m^3 choices of
    # (previous coefficients, intercept) at each raw current row.
    single=sum(1<<int(i) for i in set(endpoints(zs)))
    rows=np.arange(m*m)[:,None]
    t=np.arange(m**3)
    masks=np.full((m*m,m**3),single,np.int32)
    for seq in zs:
        u=v=0
        for x,y in zip(seq[::2],seq[1::2]):
            vals=(x*(rows//m)+y*(rows%m)+u*(t//m**2)+v*(t//m%m)+t%m)%m
            masks|=1<<vals
            u,v=x,y
    weights=np.array([i.bit_count() for i in range(1<<m)])
    if m==6:
        # Visit every legal pair of lifted rows explicitly.
        hist=np.zeros(m+1,np.int64)
        for i,j in legal:
            unions=masks[i,:,None]|masks[j,None,:]
            hist+=np.bincount(weights[unions].ravel(),minlength=m+1)
    else:
        # For each possible support, multiply legal row counts contained
        # in it, then use subset inversion to count exact unions.
        counts=np.array([np.bincount(a,minlength=1<<m) for a in masks])
        for k in range(m):
            view=counts.reshape(m*m,-1,2,1<<k)
            view[:,:,1]+=view[:,:,0]
        histmask=sum(counts[i]*counts[j] for i,j in legal)
        for k in range(m):
            view=histmask.reshape(-1,2,1<<k)
            view[:,1]-=view[:,0]
        assert histmask.min()>=0
        hist=np.array([histmask[weights==k].sum() for k in range(m+1)])
    assert hist.sum()==len(legal)*m**6
    return hist.tolist()

def reduced(m,zs):
    fields=(2,m//2)
    def line(p):
        return [(1,i) for i in range(p)]+[(0,1)]
    def lift(x,y):
        return next(i for i in range(m) if i%2==x and i%(m//2)==y)
    out=[]
    for lo,hi in product(*map(line,fields)):
        a,b=map(lift,lo,hi)
        for c,d in product(range(m),repeat=2):
            values={(a*x+b*y+c*u+d*v)%m for x,y,u,v in events(zs)}
            out.append((a,b,c,d,values))
    return out

def tiny(m):
    legal,bad=structure(m)
    r=rng(f'tiny/{m}')
    banks=[[[1,2,1,2,1],[1,2,3],[0]],
           [[0,0,0,0],[0,0,0],[m-1],[1]],
           [[x,1] for x in range(m)],
           [[r.randrange(m) for _ in range(k)] for k in (7,2,5,8,1)],
           [[r.randrange(m) for _ in range(k)] for k in (12,11,8,7,5)]]
    results=[]
    for zs in banks:
        hist=all_lifts(m,zs,legal)
        rows=reduced(m,zs)
        for k in range(1,m+1):
            w=restore(rows,endpoints(zs),m,k)
            assert bool(w)==(sum(hist[:k+1])>0)
            if w: replay(zs,w,m,k)
        results.append(hist)
    assert results[1][3]>0 and not sum(results[1][:3])
    return dict(m=m,legal=len(legal),nonunits=bad,rows=len(rows),unions=results)
