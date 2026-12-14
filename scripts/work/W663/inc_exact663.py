"""Average exact no-repeat probabilities over the free rank allocations."""
from trial663 import Counter, Fraction, math, old, save, time, OUT, json
from itertools import product
from functools import lru_cache
import hub663 as hub


@lru_cache(None)
def legal(profile,L,R,same):
    # Choose the first rank from multiplicity classes. Track separately
    # whether the rank forbidden at the end is also forbidden at the start.
    if not profile: return 1
    if len(profile)==1:return int(L+R==0 and profile[0]==1)
    sizes=Counter(profile)
    total=0
    for c,n in sizes.items():
        p=list(profile)
        p.remove(c)
        if c>1:p.append(c-1)
        p=tuple(sorted(p,reverse=True))
        if c==R and not same:
            total+=legal(p,c-1,c-1,c>1)
        other=n-(c==R)-(c==L and not same)
        if other:
            total+=other*legal(p,c-1,R,False)
    return total


def allocations(counts,runs):
    n=len(runs)
    if n==1:
        _,a,b=runs[0]
        yield ((tuple(sorted(counts.values(),reverse=True)),counts[a],counts[b],a==b and a in counts),),1
        return
    lengths=tuple(k for k,a,b in runs)
    fixed={x for k,a,b in runs for x in (a,b)}
    labels=sorted(counts,key=lambda x:(-counts[x],x))
    # Aggregate ordinary rank allocations; singleton labels fill deficits.
    remaining=sum(counts[x]==1 and x not in fixed for x in labels)
    dp={(tuple(() for _ in runs),((0,0),)*n):1}
    for x in labels:
        if counts[x]==1 and x not in fixed: continue
        choices=[v for v in product(range(counts[x]+1),repeat=n) if sum(v)==counts[x]]
        nd=Counter()
        for (ps,sides),m in dp.items():
            free=[k-sum(p) for k,p in zip(lengths,ps)]
            for v in choices:
                if any(q>t for q,t in zip(v,free)):continue
                profiles=tuple(tuple(sorted(p+(q,),reverse=True)) if q else p for p,q in zip(ps,v))
                ends=sides
                if x in fixed:
                    ends=tuple((q if a==x else L,q if b==x else R)
                               for q,(_,a,b),(L,R) in zip(v,runs,sides))
                nd[profiles,ends]+=m
        dp=nd
    for (ps,sides),m in dp.items():
        z=[k-sum(p) for k,p in zip(lengths,ps)]
        assert sum(z)==remaining
        weight=m*math.factorial(remaining)//math.prod(map(math.factorial,z))
        yield tuple((p+(1,)*q,L,R,a==b and L>0)
                    for p,q,(L,R),(_,a,b) in zip(ps,z,sides,runs)),weight


def panel(counts,runs):
    den=num=cases=0
    for cells,factor in allocations(counts,runs):
        cases+=1
        m=factor*math.prod(legal(*info) for info in cells)
        den+=m
        if not m:continue
        v=factor*math.prod(hub.clean(*info) for info in cells)
        assert 0<=v<=m
        num+=v
    return dict(cases=cases,den=den,empty=num,q=1-num/den if den else None)


def audits():
    import fragments663 as fr
    checks=0
    for s in ('001122','0000112','00112233','00011122'):
        for split in range(1,len(s)):
            for a,b in ((None,None),('0','1'),('1','1'),('2','0')):
                r=[(split,a,b),(len(s)-split,b,None)]
                h=fr.literal(s,r)
                t=panel(Counter(s),r)
                assert t['den']==sum(h.values()) and t['empty']==h[0],(s,r,h,t)
                checks+=1
    return checks


def main():
    start=time.process_time()
    wall=time.monotonic()
    checks=dict(single=hub.audit(),split=audits())
    print(checks,flush=True)
    x,h,r=old.load()
    bound=json.loads((OUT/'proof.json').read_text())
    rows=[]
    hist=Counter({(0,0):1})
    for p,m in enumerate(x):
        counts=Counter(v for i,v in enumerate(m) if i not in h[p])
        runs=[(b-a,m[a-1],m[b] if b<len(m) else None) for j,a,b in r if j==p]
        row=panel(counts,runs)
        assert row['den']==bound['panels'][p]['denominator']
        assert row['den']-row['empty']<=bound['panels'][p]['numerator']
        if len(runs)==1:
            a,b,c=bound['panels'][p]['moments']
            assert a-b<=row['den']-row['empty']
        row.update(panel=old.names[p],cpu=time.process_time()-start)
        print(row['panel'],row['cases'],row['q'],row['cpu'],flush=True)
        rows.append(row)
        fresh=Counter()
        for (j,k),v in hist.items():
            fresh[j,k]+=v*row['empty']
            fresh[j+1,k+(len(runs)==1)]+=v*(row['den']-row['empty'])
        hist=fresh
    n=sum(hist.values())
    q=1-Fraction(hist[0,0],n)
    tail=sum(math.comb(24,j)*q**j*(1-q)**(24-j) for j in range(18,25))
    result=dict(checks=checks,panels=rows,rate=float(q),fraction=str(q),tail=float(tail),
                only_short=sum(v for (j,k),v in hist.items() if j and not k)/n,
                distribution=[[j,k,v/n] for (j,k),v in sorted(hist.items())],
                cpu=time.process_time()-start,seconds=time.monotonic()-wall)
    print(result['rate'],result['tail'],result['only_short'],flush=True)
    save('exact_incidence',result)


if __name__=='__main__': main()
