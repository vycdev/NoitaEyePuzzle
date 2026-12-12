"""Exact shared-name matching distributions via left-state symmetries."""
from collections import Counter
from itertools import permutations, combinations, product
from math import factorial, prod
import time
from replay import rebuild, parse
from margins import substring
from screen import holm, save


def distribution(a,b):
    shared = bytes(sorted(set(a)&set(b)))
    d = set()
    k = 0
    for i in range(len(a)):
        if a[k:i+1] not in d:
            d.add(a[k:i+1])
            k = i+1
    marked = set(a[k:])|set(b''.join(w for w in d if len(w)>1))
    fixed = bytes(x for x in shared if x in marked)
    single = bytes(x for x in shared if x not in marked and bytes([x]) in d)
    absent = bytes(x for x in shared if x not in marked and x not in single)
    mult = factorial(len(single))*factorial(len(absent))
    size = factorial(len(shared))
    assert size//mult<=2000000
    base = parse(a)+parse(b)
    result = Counter()
    dest = fixed+single+absent
    for order in permutations(shared,len(fixed)):
        rest = bytes(x for x in shared if x not in order)
        for group in combinations(rest,len(single)):
            src = bytes(order)+bytes(group)+bytes(x for x in rest if x not in group)
            v = base-parse(a+b.translate(bytes.maketrans(src,dest)))
            # Equivalent under applying inverse relabeling to the entire stream.
            assert v==base-substring(a.translate(bytes.maketrans(dest,src))+b)
            result[v] += mult
    assert sum(result.values())==size
    if len(shared)<=7:
        brute = Counter(base-parse(a+b.translate(bytes.maketrans(shared,bytes(order))))
                        for order in permutations(shared))
        assert brute==result
    return dict(n=size,representatives=size//mult,hist=result,actual=base-parse(a+b))


if __name__=='__main__':
    t = time.perf_counter()
    tests = 0
    for s in product(range(3),repeat=8):
        distribution(bytes(s[:4]),bytes(s[4:]))
        tests += 1
    rows = rebuild()
    cases = [distribution(a[-32:],b[:32]) for a,b in zip(rows,rows[1:])]
    hist = {0:1}
    for r in cases:
        nxt = Counter()
        for x,m in hist.items():
            for y,n in r['hist'].items():
                nxt[x+y] += n*m
        hist = nxt
    size = prod(r['n'] for r in cases)
    assert sum(hist.values())==size
    total = sum(r['actual'] for r in cases)
    # Independent Cartesian product over the finite supports.
    alt = Counter()
    for vals in product(*(r['hist'].items() for r in cases)):
        alt[sum(v for v,n in vals)] += prod(n for v,n in vals)
    assert alt==hist
    raw = [sum(n for v,n in hist.items() if z*v<=z*total)/size for z in [1,-1]]
    out = dict(cases=cases,total=total,mean=sum(n*v for v,n in hist.items())/size,
               hist=hist,p=raw,holm=holm(raw),ternary=tests)
    print(out)
    save('conditional',out,t)
