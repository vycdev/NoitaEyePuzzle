"""Enumerate regular rephasing schedules and count minimum common schedules."""
from functools import lru_cache
from math import comb
from time import perf_counter
from collections import Counter

from schedule import build, hit, replay, certify, popcount, bits
from run636 import eyes, prior, rng, shuffled, save
from wheels import graph, place


def count(cs, domain, k):
    terms = [(0,1)]
    for c in cs:
        terms += [(v|c,-s) for v,s in terms]
    def total(allowed):
        return sum(s*comb(popcount(allowed & ~v),k) for v,s in terms)
    n = total(domain)
    forced = [b.bit_length()-1 for b in bits(domain) if not total(domain ^ b)]

    @lru_cache(None)
    def visit(options, left, budget):
        if not budget:
            return int(not left)
        if not left:
            return comb(popcount(options),budget)
        if not options or not options & left[0]:
            return 0
        b = options & -options
        return visit(options-b,left,budget)+visit(options-b,tuple(c for c in left if not c & b),budget-1)
    assert n == visit(domain,cs,k)
    assert forced == [b.bit_length()-1 for b in bits(domain) if not visit(domain-b,cs,k)]
    visit.cache_clear()
    return n,forced


@lru_cache(None)
def menu(t):
    return [(period, r, sum(1 << j for j in range(t+1,135) if j % period == r))
            for period in range(1,136) for r in range(period)]


def assess(packet,t,full):
    cs = build(packet,t,True)
    k = popcount(hit(cs)[0])
    certify(cs,k)
    feasible = []
    cache = {}
    for period,r,mask in menu(t):
        ok = all(c & mask for c in cs)
        if full and mask not in cache:
            cuts = [i for i in range(t+1,135) if i % period == r]
            cache[mask] = not replay(packet,t,[cuts]*9)
        if full:
            assert cache[mask] == ok
        if ok:
            feasible.append((popcount(mask),period,r))
    m,p,r = min(feasible)
    assert not replay(packet,t,[list(i for i in range(t+1,135) if i % p == r)]*9)
    if not full:
        return k,m
    n,forced = count(cs,sum(1 << j for j in range(t+1,135)),k)
    return dict(k=k, minimum_count=n, forced=forced, periodic=m,
                best=[v for v in feasible if v[0]==m], longest=max(v[1] for v in feasible),
                pass_count=len(feasible), trials=len(menu(t)), distinct=len(cache))


def physical(packet,t):
    rows = [[] for _ in range(83)]
    for name,panel in zip(prior.corpus.NAMES,packet):
        lengths = prior.corpus.load()[name]['rows'][::2]
        lo = -1
        for line in lengths:
            hi = lo+(len(line)*2)//3
            for x in set(panel[max(t,lo):hi]):
                seq = [panel[j+1] for j in range(max(t,lo),min(hi,len(panel)-1)) if panel[j]==x]
                if seq:
                    rows[x].append(seq)
            lo = hi
        assert lo == len(panel)
    failures = []
    for x,lists in enumerate(rows):
        if graph(lists):
            assert place(lists,len(set(sum(lists,[])))) is None
            failures.append(x)
    return failures


def main():
    start = perf_counter()
    packet = eyes()
    for t in (0,1):
        output = assess(packet,t,True)
        output['native_fail'] = physical(packet,t)
        print(t,output)
        samplers = [prior.EulerSampler(panel[t:]) for panel in packet]
        for arm in ('N','Euler'+str(t)):
            results = []
            for i in range(99):
                rand = rng(arm,i)
                null = shuffled(packet,i) if arm=='N' else [p[:t]+s.draw(rand)
                                                            for p,s in zip(packet,samplers)]
                results.append(assess(null,t,False))
            print(arm,Counter(results))
            output[arm] = results
        save('regular'+str(t),output)
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
