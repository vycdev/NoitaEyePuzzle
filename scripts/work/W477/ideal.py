"""Enumerate every remaining vector-permutation test in the coherent support."""
import math,time,json
from collections import defaultdict, Counter
from itertools import product, permutations
from fractions import Fraction
import numpy as np
from ceiling import candidates
from replay import (inputs,build,cuts,shifts,folder,code,value,log_lower,unit,primes,
                    ratio,table,power)

def orders(m):
    strata=defaultdict(list)
    for i in range(9): strata[tuple(m[s,d,i] for s in shifts for d in cuts)].append(i)
    order=np.array([sum(v,()) for v in product(*(permutations(g) for g in strata.values()))])
    order=order[:,np.argsort(order[0])]
    assert len(order)==5040 and (order[0]==np.arange(9)).all()
    return order

def contrib(x,digits,m,order):
    parts=[]
    for d,variants in zip(cuts,digits):
        central=np.flatnonzero([m[0,d,i] for i in range(9)])
        after=np.flatnonzero([m[1,d,i] for i in range(9)])
        fixed=np.array([b[d-1] for b in x])//5%5
        plus=np.array([b[d+1] for b in x])//5%5
        def hist(v):
            h=np.zeros((len(order),25),np.int8)
            np.add.at(h,(np.arange(len(order))[:,None],v),1)
            return h
        parts.append(np.array([np.stack((hist(5*fixed[central]+z[order[:,central]]),
                     hist(5*z[after]+plus[order[:,after]])),axis=1) for z in variants]))
    return parts

def solve(x,p,m,digits,rows,w,t,matches,res):
    order=orders(m)
    parts=contrib(x,digits,m,order)
    n=[len(table(p,m,s)) for s in shifts]
    l=math.lcm(*n)
    # A conservative fixed point filter. For counts <=45, the sum of
    # exponents for c**c is <=5c. Each MI contains four such sums of mass n.
    # Each log floor is within two units. Use full vectors on close comparisons.
    scale=2**36
    logs=np.array([log_lower(k)*scale//unit for k in primes],dtype=np.int64)
    ex=np.array([code(Fraction(k**k),1) for k in range(46)],dtype=np.int64)
    lk=ex@logs
    base=[]
    for s,k in zip(shifts,n):
        z=table(p,m,s)
        joint=power(Counter(z).values())
        base.append(np.array(code(ratio(z)/joint,l//k),dtype=np.int64))
    minus=np.array([code(ratio(table(p,m,-1,r)),l//n[0]) for r in order])
    low=minus@logs
    margin=200*l
    # Every observed left shift wins on these margins. Check it below.
    def full(h,i):
        return base[i]+ex[h].sum(axis=-2)*(l//n[i])
    def bit(h,i):
        return base[i]@logs+lk[h].sum(axis=-1)*(l//n[i])
    checked=0; unequal=0; minimum=len(order); passed=0
    tails=Counter()
    for j in range(0,len(rows),16):
        batch=rows[j:j+16]
        h=sum(z[k] for z,k in zip(parts,batch.T))
        a=h[:,:,0]; b=h[:,:,1]
        center=bit(a,1); plus=bit(b,2)
        assert np.all(low[0]>plus[:,0]+margin)
        obs=center[:,0]-low[0]
        assert np.max(np.abs(obs/(l*scale*math.log(2))-t[j:j+len(batch)]))<1e-8
        good=np.ones_like(center,bool)
        for rhs,two in ((low,False),(plus,True)):
            delta=center-rhs-obs[:,None]
            ok=delta>=0
            u,v=np.where(np.abs(delta)<=margin)
            checked+=len(u)
            exact=full(a[u,v],1)-(full(b[u,v],2) if two else minus[v])-full(a[u,0],1)+minus[0]
            nz=exact.any(axis=1)
            ok[u,v]=True
            for r,s,vec in zip(u[nz],v[nz],exact[nz]):
                key=tuple(map(int,vec))
                assert abs(value(key))>2*sum(map(abs,key))
                ok[r,s]=value(key)>0
                unequal+=1
            good &= ok
        assert good[:,0].all()
        for i,k in enumerate(good.sum(axis=1),j):
            minimum=min(minimum,int(k))
            tails[int(k)]+=int(w[i])
            if 20*k<=len(order):
                passed+=int(w[i])
                res['by_matches'][int(matches[i])][2]+=int(w[i])
    res.update(passed=passed,rate=passed/sum(v[0] for v in res['by_matches'].values()),
               min_A_tail=minimum,exact_comparisons=checked,close_unequal=unequal,
               tail_hist=dict(tails))
    assert sum(tails.values())==res['weight']

if __name__=='__main__':
    start=time.perf_counter()
    strings=inputs()
    p,m,c,_=build(strings)
    x=[tuple(int(z,5) for z in b) for b in strings]
    res,digits,rows,w,t,matches=candidates(x,p,m,c)
    solve(x,p,m,digits,rows,w,t,matches,res)
    res['seconds']=time.perf_counter()-start
    print({k:v for k,v in res.items() if k!='tail_hist'})
    (folder/'ideal.json').write_text(json.dumps(res,indent=1)+'\n')
