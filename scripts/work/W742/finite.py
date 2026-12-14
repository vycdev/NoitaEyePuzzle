"""Small-book audit of multiplicity cuts by independent forward enumeration."""
from common import *
from assign import Limit
from shared import setup,trial
from cuts import resolve,Costs
from collections import Counter
import itertools
import random


def forward_pool(pool,n,a,q):
    # Literal walk. Do not use ownership constraints for the oracle.
    pos=sorted((z-a)%n for z in pool)
    return pos[q[len(pool)]]


def masks(n,A):
    parts=[tuple(tuple(i for i,v in enumerate(b) if v==x) for x in range(A))
           for b in itertools.product(range(A),repeat=n) if len(set(b))==A]
    return [(p,tuple(map(len,p))) for p in parts]


def compare_intervals(p,s,prep,x,m,tracker):
    fixed,req,free=prep[:3]
    assert fixed[x]
    raw=Costs(p,prep).values(x,m)
    groups=[]
    for extra in itertools.combinations(free,m-len(fixed[x])):
        pool=set(extra)|fixed[x]
        if all(forward_pool(pool,p.n,a,q)==(b-a)%p.n for a,b,q in req[x]):
            groups.append(set(extra))
    assert groups
    for i in range(len(free)):
        for j in range(len(free)):
            seg=set(free[i:j] if i<=j else free[i:]+free[:j])
            expected=min(len(seg&z) for z in groups)
            assert raw[i*len(free)+j]==expected
            tracker['nonzero_bounds']+=expected>0
            tracker['gaps']+=1


def main():
    before=time.process_time()
    rng=random.Random(742)
    tracker=Counter()
    for n,A in [(6,3),(7,4),(8,4)]:
        universe=masks(n,A)
        tracker['surjections']+=len(universe)
        for rep in range(600):
            length=rng.randrange(2,7)
            k=bytes(rng.randrange(n) for _ in range(length))
            rows=[]
            for v in k:
                z=rng.randrange(1,P)
                rows.append(bytes([0]+[v%m if rep%2 else ((m-1)*z+P//2)//P for m in range(1,n+1)]))
            ps=[];ss=[];allowed=[]
            for side in range(2):
                s=bytes(rng.randrange(A-1) for _ in range(length))
                # Separate random surjections, or shuffle while keeping counts.
                plant=rng.choice(universe)[0]
                if not side:base=plant
                elif rep%5==0:
                    perm=rng.sample(range(n),n)
                    plant=[tuple(perm[i] for i in g) for g in base]
                turns=[(v+prev)%n for v,prev in zip(k,b'\0'+s)]
                y=bytes(forward_pool(plant[x],n,a,q) for x,a,q in zip(s,turns,rows))
                ss.append(s)
                ps.append(Packet(n,A,k,y,b''.join(rows)))
                legal=[]
                for x in range(A):
                    options=set()
                    for m in range(1,n+2-A):
                        for sub in itertools.combinations(range(n),m):
                            if all(forward_pool(sub,n,a,q)==v for u,a,q,v in zip(s,turns,rows,y) if u==x):
                                options.add(sub)
                    legal.append(options)
                allowed.append({hist for parts,hist in universe
                                if parts[0] in legal[0] and parts[1] in legal[1]
                                and all(parts[x] in legal[x] for x in range(2,A))})
            sat=bool(allowed[0]&allowed[1])
            tracker['cases']+=1
            tracker['true']+=sat
            cfg=setup(ps,ss)
            if not cfg:
                assert not sat
                tracker['initial_rejections']+=1
                continue
            lim=Limit()
            if rep%3==0:
                for p,s,prep in zip(ps,ss,cfg[0]):
                    for x in set(s):
                        for m in cfg[1][x]:
                            compare_intervals(p,s,prep,x,m,tracker)
            code,cuts,books=resolve(ps,ss,cfg,lim)
            tracker[code]+=1
            tracker['cuts']+=len(cuts)
            if code=='complex':
                books,_=trial(ps,ss,cfg,lim,100000)
            assert books is not None or not sat
            assert bool(books)==sat
            if books:
                hist=tuple(books[0].count(x) for x in range(A))
                assert hist in allowed[0]&allowed[1]
                for p,s,book in zip(ps,ss,books):check(p,s,book)
        print(n,A,tracker,flush=True)
    save('finite.json',dict(cpu=time.process_time()-before,**tracker))


if __name__=='__main__':main()
