"""Enumerate all shortest words modulo rotation by two independent routes."""
from collections import Counter
from itertools import permutations, product, combinations_with_replacement
from math import prod, log2
from time import perf_counter

from overlap import direct
from run636 import eyes, lists, save


def canon(w):
    return min((w[i:]+w[:i] for i,x in enumerate(w) if x == min(w)), default=b'')


def maximal(rows):
    words = sorted(set(bytes(row) for row in rows if row), key=lambda w:(-len(w),w))
    return [w for w in words if not any(w in s for s in words if len(s)>len(w))]


def assemblies(words, k, deadline):
    if not words:
        return {b''}
    if k <= len(words[0]):
        return {canon(words[0][:k])}
    parts = {(x,y): next(x[:i] for i in range(1,len(x)+1) if y.startswith(x[i:]))
             for x in words for y in words if x != y}
    cycles = set()
    for tail in permutations(words[1:]):
        if perf_counter() > deadline:
            raise TimeoutError
        path = (words[0],)+tail+(words[0],)
        w = b''.join(parts[x,y] for x,y in zip(path,path[1:]))
        assert len(w) >= k
        if len(w)==k:
            cycles.add(canon(w))
    return cycles


def positions(words,k,deadline):
    if not words:
        return {b''}
    result = set()
    # Enumerate placements. Every slot must be covered at a minimum,
    # since any uncovered slot can be deleted.
    need = [sum(map(len,words[i:])) for i in range(len(words)+1)]
    def visit(i,w):
        if perf_counter() > deadline:
            raise TimeoutError
        blank = w.count(255)
        if blank > need[i]:
            return
        if i == len(words):
            # Canonicalize by sorting all rotations separately.
            result.add(min(w[j:]+w[:j] for j in range(k)))
            return
        row = words[i]
        for j in range(k if i else 1):
            t = bytearray(w)
            for h,x in enumerate(row):
                slot = (j+h)%k
                if t[slot] not in (255,x):
                    break
                t[slot] = x
            else:
                visit(i+1,bytes(t))
    visit(0,b'\xff'*k)
    return result


def all_words(rows,limits):
    k = direct(rows)
    words = maximal(rows)
    a = perf_counter()
    left = assemblies(words,k,a+limits[0])
    b = perf_counter()
    right = positions(words,k,b+limits[1])
    limits[0] -= b-a
    limits[1] -= perf_counter()-b
    assert left and left == right
    return left


def profile(rows,cycles):
    possible = [set() for _ in rows]
    phases = 0
    multisets = set()
    for word in cycles:
        multisets.add(bytes(sorted(word)))
        ways = 1
        for i,row in enumerate(rows):
            if not row:
                continue
            long = word*(len(row)//len(word)+3)
            found = [long[t+len(row)] for t in range(len(word))
                     if long[t:t+len(row)] == bytes(row)]
            assert found
            ways *= len(found)
            possible[i].update(found)
        phases += ways
    return dict(words=len(cycles), multisets=len(multisets), phases=phases,
                next_sets=[sorted(s) for s in possible],
                min_counts={x:min(w.count(x) for w in multisets)
                            for x in sorted(set(next(iter(cycles))))})


def main():
    start = perf_counter()
    for q,limit in [(2,3),(3,2)]:
        universe = [r for l in range(limit+1) for r in product(range(q),repeat=l)]
        for rows in combinations_with_replacement(universe,3):
            words = all_words(rows,[600,600])
            k = direct(rows)
            brute = {canon(w) for w in map(bytes,product(range(q),repeat=k))
                     if all(bytes(row) in w*(limit+1) for row in rows)}
            assert words == brute
    print('tiny',perf_counter()-start)
    for t in (0,1):
        times = [600,600]
        results = []
        for x,rows in enumerate(lists(eyes(),t)):
            words = all_words(rows,times)
            results.append(profile(rows,words))
        lengths = Counter(len(r) for a in results for r in a['next_sets'] if r)
        print(t,[600-v for v in times],sum(lengths.values()),lengths,
              [(key,sum(a[key]==1 for a in results),sum(log2(a[key]) for a in results),
                max((a[key],i) for i,a in enumerate(results)))
               for key in ('words','multisets','phases')])
        save('ambiguity'+str(t),results)
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
