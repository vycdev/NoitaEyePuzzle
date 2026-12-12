"""Finite conditional laws for A and V with fixed inventories and supplied source."""
import math
import time
from functools import lru_cache
from collections import Counter,defaultdict
from itertools import permutations
from inventory import m,generate,LABELS,split

F=(0,0,3,6,9,12,15,20)


def pmul(a,b):
    if len(b)==1 and b[0]==1:
        return a
    z=[0.]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                z[i+j]+=x*y
    return z


def add(z,poly,p,offset):
    n=len(poly)+offset-len(z)
    if n>0:
        z.extend([0.]*n)
    for k,v in enumerate(poly):
        z[k+offset]+=p*v


@lru_cache(120000)
def recurse(seq,state):
    # Return subprobabilities for completion and cross-affinity.
    if not seq:
        return (1.,),(1.,),1.
    jump,bound=seq[0]
    u=sum(n for n,d in state if d!=1)
    v=sum(n*F[d] for n,d in state)
    if not u:
        return (),(),0.
    a,b,h=[],[],0.
    choices=Counter(state)
    for (n,d),mult in choices.items():
        if d==1:
            continue
        temp=list(state)
        temp.remove((n,d))
        entries=[(x,min(7,y+jump)) for x,y in temp]
        if n>1:
            entries.append((n-1,jump))
        pa,pv=n*mult/u,n*mult*F[d]/v
        left,right,s=recurse(seq[1:],tuple(sorted(entries)))
        if not s:
            continue
        cost=7-d if d<=bound else 0
        add(a,left,pa,cost)
        add(b,right,pv,cost)
        h+=math.sqrt(pa*pv)*s
    return tuple(a),tuple(b),h


def dist(sites,counts):
    state=tuple(sorted((n,min(7,sites[0]+1) if x==66 else 7) for x,n in counts.items()))
    seq=tuple((min(7,j-i),min(7,i-24)) for i,j in zip(sites,sites[1:]+[999]))
    return recurse(seq,state)


def path(sites,order):
    left=Counter(order)
    recent=[66]
    last=-1
    a=b=1.
    total=0
    for t,x in zip(sites,order):
        recent=[None]*min(t-last-1,7)+recent
        recent=recent[:6]
        allowed=sum(left.values())-(left[recent[0]] if recent else 0)
        if not allowed or recent[0]==x:
            return 0.,0.,0
        def weight(y):
            return 20 if y not in recent else 3*recent.index(y)
        d=recent.index(x)+1 if x in recent else 7
        a*=left[x]/allowed
        b*=left[x]*weight(x)/sum(left[y]*weight(y) for y in left if left[y])
        if t-d>=24:
            total+=7-d
        left[x]-=1
        recent.insert(0,x)
        last=t
    return a,b,total


def tiny():
    rng=m.stream('probability',0)
    error=0.
    for i in range(300):
        sites=sorted(rng.sample(range(21 if i%2 else 0,35),rng.randint(1,8)))
        counts=Counter(rng.choices([66,0,1],k=len(sites)))
        aa,bb,h=dist(sites,counts)
        left,right,s=Counter(),Counter(),0.
        for order in set(permutations(counts.elements())):
            x,y,t=path(sites,order)
            left[t]+=x
            right[t]+=y
            s+=math.sqrt(x*y)
        for obj,vec in [(left,aa),(right,bb)]:
            for k in range(50):
                error=max(error,abs(obj[k]-(vec[k] if k<len(vec) else 0.)))
        error=max(error,abs(h-s))
    assert error<1e-11
    return error


def estimate(A,V,parent):
    a=b=[1.]
    affinity=1.
    ll=[0.,0.]
    observed=[0,0]
    success=[1.,1.]
    for rows in zip(split(A),split(V)):
        sites=defaultdict(list)
        for i,x in enumerate(rows[0]):
            sites[parent[x]].append(i)
        for loc in sites.values():
            terms=[[r[j] for j in loc] for r in rows]
            counts=Counter(terms[0])
            assert counts==Counter(terms[1])
            if max(counts.values())==1 or all(y-x>6 for x,y in zip(loc,loc[1:])):
                # If only the seam is recent, it can alter likelihoods.
                if 66 not in counts or loc[0]>=6:
                    continue
            left,right,h=dist(loc,counts)
            u,v=sum(left),sum(right)
            assert 0<u<=1+1e-10 and 0<v<=1+1e-10
            a=pmul(a,[x/u for x in left])
            b=pmul(b,[y/v for y in right])
            affinity*=h/math.sqrt(u*v)
            success[0]*=u
            success[1]*=v
            for j,o in enumerate(terms):
                x,y,t=path(loc,o)
                ll[j]+=math.log(y*u/(v*x))
                observed[j]+=t
    assert all(abs(sum(p)-1)<1e-10 for p in (a,b))
    for j,r in enumerate((A,V)):
        assert observed[j]==sum(x*y for x,y in zip(m.W*2,m.events(split(r))))
    err=sum(min(x,y) for x,y in zip(a,b))/2
    lower=(1-math.sqrt(max(0.,1-affinity**2)))/2
    upper=affinity/2
    assert lower<=err+1e-10 and affinity<=sum(math.sqrt(x*y) for x,y in zip(a,b))+1e-10
    record=dict(totalError=err,lower=lower,upper=upper,Afalse=float(ll[0]>0),Vhit=float(ll[1]>0))
    for j,p in enumerate((a,b)):
        avg=sum(k*x for k,x in enumerate(p))
        var=sum((k-avg)**2*x for k,x in enumerate(p))
        suffix='AV'[j]
        record['mean'+suffix]=avg
        record['var'+suffix]=var
        record['obs'+suffix]=observed[j]
        record['success'+suffix]=success[j]
    return record


def run():
    start=time.perf_counter()
    report=dict(tiny=tiny())
    for lang in ['EN','FI']:
        meta,src=m.plants.source(lang)
        phase='inv'+lang+'fresh'
        res={k:Counter() for k in LABELS}
        log=Counter()
        for i in range(256):
            parents={}
            data=generate(phase,i,src,meta['top'],log,parents)
            for k in LABELS:
                name=k+'panel'
                assert parents[name+'A']==parents[name+'V']
                res[k].update(estimate(data[name+'A'],data[name+'V'],parents[name+'A']))
            if (i+1)%64==0:
                print(lang,i+1,recurse.cache_info(),time.perf_counter()-start,flush=True)
        for k,r in res.items():
            report[lang+k]={x:t/256 for x,t in r.items()}
            print(lang,k,report[lang+k],flush=True)
    m.save('information',report)


if __name__=='__main__':
    run()
