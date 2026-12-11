"""Finite-population envelope for true-sign transfer."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
import json
from math import comb
from time import perf_counter
from audit import chance, ROOT


def probability(counts, n, train, panels, minimum, maximum):
    # Choose the training subset of labeled balls. Aggregate on total drawn
    # and qualifying balls left. Unmarked balls fill the other training slots.
    states = {(0,0):1}
    for size in counts:
        new = Counter()
        for (used,k),ways in states.items():
            for t in range(min(train-used,size)+1):
                add = size-t if t>=minimum and size<=maximum else 0
                new[used+t,k+add] += ways*comb(size,t)
        states = new
    weights = Counter()
    for (used,k),ways in states.items():
        weights[k] += ways*comb(n-sum(counts),train-used)
    denom = comb(n,train)
    assert sum(weights.values())==denom
    outside = n-train-sum(panels)
    result = Fraction()
    for k,w in weights.items():
        if not w:
            continue
        total = comb(n-train,k)
        fail = sum(comb(outside+h,k) for h in panels)-(len(panels)-1)*comb(outside,k)
        result += Fraction(w*(total-fail),total)
    return result/denom


def verify():
    for m in range(1,21):
        assert float(probability([m],1027,341,[39,14,17],4,99))==chance(m)
    for counts in ([2,2],[3,1],[1,1,1,1]):
        sites = list(permutations(range(8),4))
        for lo,hi in [(0,4),(1,2),(1,4),(2,3)]:
            hit = 0
            for placement in sites:
                offset = 0
                covered = set()
                for size in counts:
                    slots = placement[offset:offset+size]
                    offset += size
                    if size<=hi and sum(i<2 for i in slots)>=lo:
                        covered.update(x for x,group in enumerate([[2,3],[4],[5,6]])
                                       if set(group)&set(slots))
                hit += len(covered)>=2
            assert probability(counts,8,2,[2,1,2],lo,hi)==Fraction(hit,len(sites))


if __name__ == '__main__':
    start = perf_counter()
    verify()
    meta = json.loads((ROOT/'plants.json').read_text())
    out = {}
    for lang,group in meta.items():
        for label,spec in [('primary',(341,[39,14,17],4,12)),
                           ('any_rate',(341,[39,14,17],4,99)),
                           ('all',(341,[39,14,17],0,99)),
                           ('unmasked',(665,[116,117,111],0,99))]:
            vals = [float(probability(t['counts'],1027,*spec)) for t in group['trials']]
            out[lang+label] = dict(mean=sum(vals)/24,values=vals)
            print(lang,label,sum(vals)/24)
    (ROOT/'opportunity.json').write_text(json.dumps(out))
    print(perf_counter()-start)
