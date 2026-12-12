"""Enumerate the two-score threshold envelope under a continuum of column weights."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import lcm
from time import perf_counter
from run import build,ARMS,LANG,rng,dump
from replay import tables


def lines(train,test,groups):
    """Integer-scaled intercept and slope in each margin. Drop additive constants."""
    n = len(train)
    mu = {a:[sum(col)/(n//3) for col in zip(*(v for b,v in train if a==b))] for a in ARMS}
    var = [sum(x*x for x in col)/n-(sum(col)/n)**2 for col in zip(*(v for a,v in train))]
    result = []
    for arm in 'OA':
        w = [2*(x-y)/s if s else Q(0) for x,y,s in zip(mu['D'],mu[arm],var)]
        scores = [tuple(sum(w[j]*v[j] for j in indices) for indices in groups) for v in test]
        scale = lcm(*(x.denominator for pair in scores for x in pair))
        result.append([(int(x*scale),int((y-x)*scale)) for x,y in scores])
    return result


def events_for(lines):
    changes = defaultdict(lambda:[set(),set()])
    for axis,ls in enumerate(lines):
        for i,j in combinations(range(len(ls)),2):
            a,b = ls[i]
            c,d = ls[j]
            if (a-c)*(a+b-c-d)<0:
                t = Q(c-a,b-d)
                changes[t][axis].update((i,j))
    return changes


def optimize(order,ends,arms,budget):
    u,v = order
    eu,ev = ends
    n = len(arms)
    pos = [0]*n
    for j,item in enumerate(v):
        pos[item] = j
    taken = [False]*n
    count = [0]*3
    best = (0,0,0)
    end = n
    for i,item in enumerate(u,1):
        taken[item] = True
        if pos[item]<end:
            count[arms[item]] += 1
        if not eu[i]:
            continue
        while count[1]>budget or count[2]>budget or not ev[end]:
            end -= 1
            q = v[end]
            if taken[q]:
                count[arms[q]] -= 1
        if count[0]>best[0]:
            best = (count[0],i,end)
    return best


def brute(order,ends,arms,budget):
    def prefixes(seq,ok):
        p = 0
        yield p
        for j,i in enumerate(seq,1):
            p |= 1<<i
            if ok[j]:
                yield p
    def pop(x):
        return bin(x).count('1')
    d,o,a = [sum(1<<j for j,x in enumerate(arms) if x==b) for b in range(3)]
    p,q = [list(prefixes(x,y)) for x,y in zip(order,ends)]
    return max(pop(d&x&y) for x in p for y in q if
               pop(o&x&y)<=budget and pop(a&x&y)<=budget)


def at(lines,t):
    return [[a*t.denominator+b*t.numerator for a,b in axis] for axis in lines]


def sweep(lines,arms,budget=6,tiny=False):
    changes = events_for(lines)
    n = len(arms)
    order = [sorted(range(n),key=lambda i:axis[i],reverse=True) for axis in lines]
    lo = Q(0)
    best = (-1,None)
    checks = 0
    for step,hi in enumerate(sorted(changes)+[Q(1)]):
        ends = [[True]+[vals[i]!=vals[j] for i,j in zip(seq,seq[1:])]+[True]
                for vals,seq in zip(lines,order)]
        hit,u,v = optimize(order,ends,arms,budget)
        if tiny or step in [0,len(changes)//2,len(changes)] or step%2000==0:
            checks+=1
            exact = at(lines,(lo+hi)/2)
            for vals,seq in zip(exact,order):
                assert [vals[j] for j in seq]==sorted(vals,reverse=True)
            assert brute(order,ends,arms,budget)==hit
        if hit>best[0]:
            best = hit,(lo,hi,u,v,[s[:] for s in order])
        if hi!=1:
            for axis,items in enumerate(changes[hi]):
                seq = order[axis]
                # All lines in a crossing cluster are contiguous and reverse by slope.
                slots = [j for j,i in enumerate(seq) if i in items]
                def key(i):
                    a,b = lines[axis][i]
                    return a*hi.denominator+b*hi.numerator,b,-i
                for j,i in zip(slots,sorted(items,key=key,reverse=True)):
                    seq[j] = i
        lo = hi
    hit,(lo,hi,u,v,seqs) = best
    # Prefer a short rational witness strictly inside the winning interval.
    t = (lo+hi)/2
    for limit in [100,10000,100000000]:
        r = t.limit_denominator(limit)
        if lo<r<hi:
            t = r
            break
    exact = at(lines,t)
    calls = set(range(n))
    for vals,k,seq in zip(exact,[u,v],seqs):
        cut = vals[seq[k-1]] if k else max(vals)+1
        selected = {i for i,x in enumerate(vals) if x>=cut}
        assert selected==set(seq[:k])
        calls &= selected
    counts = [sum(arms[i]==b for i in calls) for b in range(3)]
    assert counts[0]==hit and max(counts[1:])<=budget
    return dict(intervals=len(changes)+1,checked=checks,t=str(t),prefix=[u,v],counts=counts)


def test():
    # Include coincident lines, simultaneous crossings and endpoint ties.
    for i in range(120):
        g = rng('continuous',i)
        n = g.randrange(4,17)
        lines = [[(g.randrange(5),g.randrange(-5,6)) for j in range(n)] for _ in range(2)]
        if i%2==0:
            lines[0] = [(x,-2*x) for x,y in lines[0]]
        arms = [g.randrange(3) for j in range(n)]
        b = g.randrange(4)
        result = sweep(lines,arms,b,True)
        values = [Q(0)]+sorted(events_for(lines))+[Q(1)]
        for t in values:
            s = at(lines,t)
            orders = [sorted(range(n),key=lambda i:v[i],reverse=True) for v in s]
            ends = [[True]+[v[i]!=v[j] for i,j in zip(o,o[1:])]+[True] for o,v in zip(orders,s)]
            assert brute(orders,ends,arms,b)<=result['counts'][0]


if __name__=='__main__':
    start = perf_counter()
    test()
    packets,truth,_ = build()
    results = {}
    support = [0,1,8,9]
    neighborhood = [j for j in range(16) if j not in support]
    freq = [7,15]
    for lang in LANG:
        tr,te = packets[lang]
        train = [(a,tables(obs)) for a,obs in tr]
        test_vectors = [tables(obs) for obs,twin in te]
        arms = [ARMS.index(t[1]) for t in truth[lang][1]]
        for name,groups in [('support',[neighborhood,support]),
                            ('frequency',[[j for j in neighborhood if j not in freq],freq])]:
            result = sweep(lines(train,test_vectors,groups),arms)
            results[lang+'_'+name] = result
            print(lang,name,result,flush=True)
    dump('envelope.json',results)
    print(perf_counter()-start)
