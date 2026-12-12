"""Count legal multiset permutations with pins and invert the event moments."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from math import comb, exp, lgamma, log, log1p
from time import perf_counter
from exact import joint
from screen import seed, write, tails, load, OUT
from support import witness, verify


def count(row, free, pins):
    """Distinguish only names needed on a boundary. Group others by remaining count."""
    fixed = dict(enumerate(row))
    bag = Counter(fixed.pop(t) for t in free)
    for t,x in pins.items():
        assert t in free
        if not bag[x]:
            return 0
        bag[x] -= 1
        fixed[t] = x
    if any(fixed.get(t+1)==x for t,x in fixed.items()):
        return 0
    slots = sorted(set(free)-pins.keys())
    named = sorted({fixed[u] for t in slots for u in [t-1,t+1] if u in fixed and bag[fixed[u]]})
    names = {x:i for i,x in enumerate(named)}
    bounds = [(names.get(fixed.get(t-1),-1), names.get(fixed.get(t+1),-1),
               t+1 not in fixed) for t in slots]
    counts = tuple(bag.pop(x) for x in named)
    freq = Counter(bag.values())
    bins = tuple(freq[k] for k in range(1,max(freq,default=0)+1))

    @lru_cache(None)
    def visit(i, fixed_counts, anon, prev_named, prev_count):
        if i==len(slots):
            return 1
        left,right,same = bounds[i]
        total = 0
        for j,k in enumerate(fixed_counts):
            if k and j not in (left,right,prev_named):
                new = fixed_counts[:j]+(k-1,)+fixed_counts[j+1:]
                total += visit(i+1,new,anon,j if same else -1,0)
        for k,m in enumerate(anon,1):
            choices = m-(k==prev_count)
            if choices:
                assert choices>0
                other = list(anon)
                other[k-1] -= 1
                if k>1:
                    other[k-2] += 1
                total += choices*visit(i+1,fixed_counts,tuple(other),-1,k-1 if same else 0)
        return total
    result = visit(0,counts,bins,-1,0)
    visit.cache_clear()
    return result


def tiny():
    rng = seed('tiny',0)
    for trial in range(300):
        row = [rng.randrange(4) for _ in range(8)]
        free = sorted(rng.sample(range(8),rng.randrange(1,8)))
        pins = {t:rng.randrange(4) for t in rng.sample(free,rng.randrange(min(3,len(free))+1))}
        total = 0
        for values in set(permutations(row[t] for t in free)):
            w = row.copy()
            for t,x in zip(free,values):
                w[t]=x
            total += all(w[t]==x for t,x in pins.items()) and all(x!=y for x,y in zip(w,w[1:]))
        assert count(row,free,pins)==total
    return 300


def population(w,free,g,ts):
    bags = [Counter(w[i][j] for j in free[i]) for i in g]
    a,b,c = bags
    shared = list((a&b&c).elements())
    moments = []
    raw = []
    for k in range(1+len(shared)):
        mass = 0
        for locs in combinations(ts,k):
            for vals in sorted(set(permutations(shared,k))):
                pins = dict(zip(locs,vals))
                counts = [count(w[i],free[i],pins) for i in g]
                raw.append([locs,vals,counts])
                mass += counts[0]*counts[1]*counts[2]
        moments.append(mass)
    # E[choose(T,k)] counts k-event subsets, including on packets with more ties.
    law = [sum((-1)**(k-r)*comb(k,r)*moments[k] for k in range(r,len(moments)))
           for r in range(len(moments))]
    assert min(law)>=0 and sum(law)==moments[0]
    certs = []
    for k in range(1,len(law)):
        cert = witness(w,free,g,ts,bags,k*3,k)
        verify(w,g,free,ts,cert)
        certs.append(cert)
    return dict(raw=raw,paths=law,prob=[v/moments[0] for v in law],certs=certs)


def frontier(dist,law):
    rows = []
    for p,t in sorted(dist):
        if t<2:
            continue
        a = tails(dist,p,t)[0]
        b = Fraction(sum(law[t:]),sum(law))
        if a<=Fraction(1,20):
            rows.append(dict(P=p,T=t,chain=float(a),N=float(b),
                             population_pass=(t<len(law) and law[t]>0 and b<=Fraction(1,20)
                                              and min(a,b)<=Fraction(1,40))))
    return rows


def check(w,free,groups,clocks,results):
    n = 100000
    rng = seed('checkN',0)
    rows = [a.copy() for a in w]
    bags = [[a[u] for u in idx] for a,idx in zip(rows,free)]
    hist = Counter()
    for _ in range(n):
        hits = []
        for g,ts in zip(groups,clocks):
            for i in g:
                a = rows[i]
                while True:
                    vals = rng.sample(bags[i],len(bags[i]))
                    for t,v in zip(free[i],vals):
                        a[t] = v
                    if not any(map(int.__eq__,a,a[1:])):
                        break
            a,b,c = (rows[i] for i in g)
            hits.append(sum(a[u]==b[u]==c[u] for u in ts))
        hist[tuple(hits)] += 1
    audit = []
    for j,res in enumerate(results):
        p = sum(res['prob'][1:])
        x = sum(v for k,v in hist.items() if k[j])
        def pmf(k):
            return exp(lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)+k*log(p)+(n-k)*log1p(-p))
        small = min(sum(pmf(i) for i in range(x+1)),sum(pmf(i) for i in range(x,n+1)))
        audit.append([x,n*p,min(1,2*small)])
        assert small>=.0005
    return dict(n=n,hist=[[t,u,v] for (t,u),v in sorted(hist.items())],audit=audit)


def main():
    start = perf_counter()
    trials = tiny()
    w,groups,free,clocks,info = load()
    results = [population(w,free,g,ts) for g,ts in zip(groups,clocks)]
    pooled = [0]*4
    for t,a in enumerate(results[0]['paths']):
        for u,b in enumerate(results[1]['paths']):
            pooled[t+u]+=a*b
    prob = [x/sum(pooled) for x in pooled]
    assert all(len(set(w[i][24] for i in g))==3 for g in groups[:1])
    assert info['runs']==[[4,2],[8,3]]
    dist = joint(83,[4,2,8,3])
    # Force first group distinct at 24. By symmetry this equals conditioning
    # on the old partition 012 instead of using a uniform restart at 25.
    from exact import edges, PART, COST
    dp = {(0,0,0):1}
    for _ in range(3):
        nex = Counter()
        for (prev,p,t),v in dp.items():
            for j,m in edges(83,PART[prev]).items():
                a,b = COST[j]
                nex[j,p+a,t+b]+=v*m
        dp = nex
    alt = Counter()
    other = joint(83,[2,8,3])
    for (_,p,t),v in dp.items():
        for (r,u),m in other.items():
            alt[p+r,t+u]+=v*m
    rows = frontier(dist,pooled)
    restricted = frontier(alt,pooled)
    print(prob,rows,restricted,flush=True)
    audit = check(w,free,groups,clocks,results)
    print(audit)
    write('population',dict(tiny=trials,groups=results,pooled=prob,frontier=rows,
                            distinct24=restricted,restricted_upper_at_two=float(tails(alt,8,2)[0]),
                            audit=audit,seconds=perf_counter()-start))


if __name__=='__main__':
    main()
