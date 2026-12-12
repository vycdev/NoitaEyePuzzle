"""Sharp bounds for arbitrary repeated words. No alphabet assignments to Eye symbols."""
from screen import eye, save, ties
from functools import lru_cache
from itertools import combinations
from collections import Counter
import time


def partitions(n):
    if n == 0:
        yield ()
        return
    for blocks in partitions(n-1):
        for j in range(len(blocks)):
            yield blocks[:j]+(blocks[j]+(n-1,),)+blocks[j+1:]
        yield blocks+((n-1,),)


def subsets(mask):
    low = mask & -mask
    s = mask
    while s:
        if low & s:
            yield s
        s = (s-1)&mask


def solve(g, periods):
    wires = ties(g)
    leg = {p for p in wires if p[1]<9}
    assert all((9<=i<28)==(9<=j<28) for i,j in wires)
    base = sum(not 9<=i<28 for i,j in wires)
    # Differences relative to predicting no ties. For each letter there
    # are m first, b middle and m final occurrences in temporal order.
    @lru_cache(None)
    def cost(block):
        m = len(block)
        ends = block+tuple(i+28 for i in block)
        best = (10000,)
        shapes = set()
        for k in periods:
            shapes.add(frozenset((i,j) for a,i in enumerate(block)
                                 for j in block[a+k::k]))
            for b in range(min(k,20)):
                phase = [a%k for a in range(m)]+[(m+b+a)%k for a in range(m)]
                v = sum(1-2*((ends[i],ends[j]) in wires)
                        for i,j in combinations(range(2*m),2) if phase[i]==phase[j])
                v += sum(phase.count(a%k) for a in range(m,m+b))
                best = min(best,(v,b,k))
        # Is the projected leg pattern exact on all edges touching this block?
        return best, frozenset((i,j) for i,j in leg if i in block or j in block) in shapes

    hist = Counter()
    compatible = 0
    for blocks in partitions(9):
        hist[base+sum(cost(b)[0][0] for b in blocks)] += 1
        compatible += all(cost(b)[1] for b in blocks)
    assert sum(hist.values()) == 21147
    # Independent route using actual list of occurrences, counting every
    # k-th successor including bridge-to-endpoint but no bridge-only edges.
    @lru_cache(None)
    def component(mask):
        pos = [i for i in range(9) if mask>>i&1]
        best = (10000,)
        for k in periods:
            for n in range(min(20,k)):
                occ = pos+[-1]*n+[i+28 for i in pos]
                delta = 0
                for a,i in enumerate(occ):
                    for j in occ[a+k::k]:
                        if i==j==-1:
                            continue
                        delta += -1 if i>=0 and j>=0 and g[i]==g[j] else 1
                best = min(best,(delta,n,k))
        return best

    @lru_cache(None)
    def dp(mask):
        if not mask:
            return 0,0,[]
        def options():
            for s in subsets(mask):
                d,n,k = component(s)
                t,b,rest = dp(mask^s)
                yield d+t,b+n,[(s,n,k)]+rest
        return min(options())
    value,middle,parts = dp(511)
    assert base+value == min(hist)
    for mask in range(1,512):
        assert component(mask) == cost(tuple(i for i in range(9) if mask>>i&1))[0]
    # Two distinct bridge letters can realize the middle pairs independently.
    assert middle == 0
    word = [None]*9
    schedule = {}
    for c,(s,n,k) in enumerate(parts):
        for i in range(9):
            if s>>i&1:
                word[i] = c
        schedule[c] = k
    k = max(2,min(periods))
    mid = list(range(10,29))
    for a,z,free in [(0,10,[1,2]),(3,16,[4,5])]:
        mid[z] = mid[a]
        for i in free[:k-1]:
            mid[i] = mid[a]
    text = word+mid+word
    tags = [(c,text[:i].count(c)%schedule.get(c,k)) for i,c in enumerate(text)]
    errors = sorted(ties(tags)^wires)
    assert len(errors)==min(hist)
    assert sum(schedule.get(c,k) for c in set(text)) <= 83
    return dict(bound=min(hist),minimizers=hist[min(hist)],first_leg=compatible,
                abstract_word=word,bridge=mid,word_periods=schedule,bridge_period=k,
                error_pairs=errors,induced_ties=sorted(ties(tags)))


if __name__ == '__main__':
    start = time.monotonic()
    g = eye()
    out = {}
    for name,p in [('two',[2]),('three',[3]),('mixed',[2,3]),('free',range(1,38))]:
        out[name] = solve(g,p)
        print(name,out[name],flush=True)
    out['seconds'] = time.monotonic()-start
    save('bounds.json',out)
