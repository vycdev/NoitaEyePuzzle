"""Finite conditional randomization sensitivity, conditional on the same M population."""
from trial663 import Counter, inputs, math, time, save, old, rng, detail
from exact663 import distribution
from itertools import combinations, combinations_with_replacement
from functools import lru_cache


def average(hist,k,limit):
    # Assign k draws to the plant pool. With best t, exactly ge-j references
    # are >= t when j plants are equal to t and all other plants are below.
    N=sum(hist.values())
    ge=0
    win=0
    for m in (hist[t] for t in sorted(hist,reverse=True)):
        if ge>=limit: break
        ge+=m
        for j in range(max(1,ge-limit+1),min(m,k)+1):
            win+=math.comb(m,j)*math.comb(N-ge,k-j)
    return win/math.comb(N,k)


def audit():
    checks=0
    for s in combinations_with_replacement(range(4),8):
        for k in (1,3,5):
            for limit in (1,2,3):
                good=0
                for a in combinations(range(8),k):
                    best=max(s[i] for i in a)
                    good+=sum(t>=best for i,t in enumerate(s) if i not in a)<limit
                assert average(Counter(s),k,limit)==good/math.comb(8,k)
                checks+=1
    return checks


def short_law(s):
    # Rank renaming preserves both support and gap values.
    d={}
    return local(tuple(d.setdefault(x,len(d)) for x in s))


@lru_cache(maxsize=30000)
def local(s):
    # Same cut DP using a coefficient width bounded via independent exit orders.
    import support
    size=support.count(s)
    h,count=distribution(s,size)
    assert sum(h.values())==size
    if size<=100:
        from trial663 import gaps
        assert h==Counter(map(gaps, support.trails(s)))
    return h


def bin_tail(p):
    return sum(math.comb(24,j)*p**j*(1-p)**(24-j) for j in range(18,25))


def oracle(q):
    return min(1,sum(math.comb(199,j)*q**j*(1-q)**(199-j) for j in range(10)))


def bound(draw,n):
    start=time.monotonic()
    categories=Counter()
    ceiling=0
    exact=0
    for i in range(n):
        seq=draw('incidence',i)
        active=[s for s in seq if detail(s)]
        if not active:
            categories['empty']+=1
            continue
        if max(map(len,active))>46:
            categories['long']+=1
            ceiling+=1
            exact+=1
            continue
        try:
            laws=list(map(short_law,active))
        except OverflowError:
            categories['cap']+=1
            ceiling+=1
            exact+=1
            continue
        # The maximum of a sum of independent components has mass equal
        # to the product of their individual top masses.
        num=math.prod(h[max(h)] for h in laws)
        den=math.prod(sum(h.values()) for h in laws)
        exact+=20*num<=den
        ceiling+=oracle(num/den)
        categories['constant' if num==den else 'highTie' if 20*num>den else 'lowTie']+=1
    ub=min(1,ceiling/n+math.sqrt(math.log(100)/(2*n)))
    return dict(n=n,groups=categories,exact_ceiling=exact/n,ceiling=ceiling/n,upper=ub,
                tail=bin_tail(ub),seconds=time.monotonic()-start)


def simulate(draw,n):
    start=time.monotonic()
    rows={}
    checks=audit()
    totals=Counter()
    for i in range(n):
        seq=draw('population',i)
        active=[s for s in seq if detail(s)]
        g=rng('bank',i)
        group='empty' if not active else 'long' if max(map(len,active))>46 else 'short'
        out=rows.setdefault(group,Counter())
        out['n']+=1
        if not active: continue
        den=math.lcm(*(len(s)-1 for s in active))
        scores=[0]*455
        for s in active:
            sam=old.EulerSampler(s)
            weight=den//(len(s)-1)
            for j in range(455):
                t=sam.draw(g)
                scores[j]+=weight*sum(k[-1]-k[0] for _,_,k in detail(t))
        hist=Counter(scores)
        neg=Counter([scores[0]]+scores[256:])
        out['positive']+=average(hist,256,10)
        out['negative']+=average(neg,1,10)
        best=max(scores[:256])
        out['actualPositive']+=sum(t>=best for t in scores[256:])<10
        out['actualNegative']+=sum(t>=scores[0] for t in scores[256:])<10
        out['constantBank']+=len(hist)==1
    for row in rows.values(): totals.update(row)
    delta=math.sqrt(math.log(200)/(2*n))
    rates={}
    for key in ('positive','negative'):
        m=totals[key]/n
        lo,hi=max(0,m-delta),min(1,m+delta)
        rates[key]=dict(mean=m,interval=[lo,hi],probability=[bin_tail(q) if key=='positive'
                        else sum(math.comb(24,j)*q**j*(1-q)**(24-j) for j in range(3))
                        for q in (lo,m,hi)])
    return dict(audit=checks,rates=rates,groups=rows,totals=totals,seconds=time.monotonic()-start)


if __name__=='__main__':
    draw=inputs()[1]
    result=bound(draw,19999)
    print(result,flush=True)
    save('bound',result)
    result=simulate(draw,4096)
    save('power',result)
    print(result)
