"""Recompute the finite block tails with replacement deltas and packed polynomials."""
from verify import read,audit
from itertools import permutations
from collections import Counter
import main as m
import time


def pattern(seq):
    last={}
    a=b=hits=0
    prod=1
    for i,x in enumerate(seq):
        if x<0:
            last.clear()
            continue
        d=i-last.get(x,-10)
        if d==2:
            a+=1
        if 3<=d<=6:
            b+=7-d
            hits+=1
            prod*=3*d-3
        last[x]=i
    return a,b,hits,prod


def block(row,free,left,right):
    l=max(left-6,24)
    r=min(right+6,len(row))
    window=row[l:r]
    movable=[k-l for k in range(left,right) if k in free]
    allowed=[k+l in free for k in range(len(window))]
    def stat():
        return pattern([x if ok else -1 for x,ok in zip(window,allowed)])
    orig=stat()
    opts=Counter()
    for perm in set(permutations(window[i] for i in movable)):
        for i,x in zip(movable,perm):
            window[i]=x
        if (l==24 and window[0]==row[23]) or any(x==y for x,y in zip(window,window[1:])):
            continue
        opts[stat()]+=1
    lo=min(x[0] for x in opts)
    base=min(x[1] for x in opts)
    degree=max(x[2] for x in opts)
    u,v=Counter(),Counter()
    for (x,y,h,r),n in opts.items():
        u[x-lo,y-base]+=n
        v[x-lo,y-base]+=n*r*20**(degree-h)
    return orig[0]-lo,orig[1]-base,u,v


def tails(terms,a,b,reverse):
    # Coefficients in z are packed into a large integer. The number of
    # bits per coefficient bounds the product of total masses.
    bits=sum(sum(t.values()).bit_length() for t in terms)+1
    mask=(1<<bits)-1
    acc=[1]+[0]*a
    for t in terms:
        nxt=[0]*(a+1)
        for (lag,score),coef in t.items():
            for i in range(a+1-lag):
                nxt[i+lag]+=(coef*acc[i])<<(score*bits)
        acc=nxt
    z=acc[a]
    total=tail=0
    i=0
    while z:
        v=z&mask
        total+=v
        if (i>=b if reverse else i<=b):
            tail+=v
        z>>=bits
        i+=1
    return tail/total


def run():
    start=time.perf_counter()
    rows=m.eye()
    sizes,allowed,*_=audit.layout()
    saved=read('exact')
    errors=[]
    for view in saved:
        for phase in range(12):
            a=b=0
            u,v=[],[]
            for row,valid in zip(rows,allowed):
                free=set(valid if view=='masked' else range(24,len(row)))
                for pos in range(12+phase,len(row),12):
                    l=max(24,pos)
                    r=min(pos+6,len(row))
                    if r<=l:
                        continue
                    x,y,one,two=block(row,free,l,r)
                    if len(one)==1:
                        assert x==y==0
                        continue
                    a+=x
                    b+=y
                    u.append(one)
                    v.append(two)
            old=saved[view][phase]
            for label,terms in zip('UR',[u,v]):
                val=tails(terms,a,b,label=='R')
                errors.append(abs(val-old[label]['p']))
                assert errors[-1]<1e-14
        print(view,time.perf_counter()-start,flush=True)
    m.save('poly',dict(checked=len(errors),error=max(errors)))


if __name__=='__main__':
    run()
