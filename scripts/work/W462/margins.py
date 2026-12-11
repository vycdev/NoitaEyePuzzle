"""Common injection count and exact reconstruction from per-place support margins."""
from collections import Counter
from itertools import combinations, product
from math import comb
from time import perf_counter
import json
from extend import A, load, OUT

T = list(product(range(5),repeat=3))


def orbit():
    keys = Counter()
    direct = set()
    for lo in range(43):
        images = {frozenset(a[lo:lo+83]) for a in A}
        direct.update(images)
        keys[min(tuple(sorted(x)) for x in images),len(images)] += 1
    inverse = {frozenset(x for x,v in enumerate(a) if lo<=v<=lo+82)
               for a in A for lo in range(43)}
    assert inverse==direct
    assert sum(n for k,n in keys)==len(inverse)
    zero = {frozenset(a[:83]) for a in A}
    assert zero=={frozenset(x for x,v in enumerate(a) if v<83) for a in A}
    return dict(possible=comb(125,83),zero=len(zero),any_interval=len(direct),
                orbit_counts=Counter(n for k,n in keys),
                intervals_per_orbit=Counter(keys.values()))


def margins(S):
    return [[sum(T[x][axis]==k for x in S) for k in range(5)] for axis in range(3)]


def solve(m):
    # Assign lines of constant first two digits. Each has capacity five.
    def visit(step,left,chosen):
        if step==25:
            if not any(map(sum,left)):
                yield frozenset(chosen)
            return
        i,j = divmod(step,5)
        a,b,c = left
        eligible = [k for k in range(5) if c[k]]
        lo = max(0,a[i]-5*(4-j),b[j]-5*(4-i))
        hi = min(len(eligible),a[i],b[j])
        for n in range(lo,hi+1):
            for cells in combinations(eligible,n):
                u,v,w = a[:],b[:],c[:]
                u[i] -= n
                v[j] -= n
                for k in cells:
                    w[k] -= 1
                if any(w[k]>sum(min(5,x) for x in u) for k in range(5)):
                    continue
                # A digit at this place occurs at most once per available line.
                if max(w)>sum(min(x,4-j if t==i else 5) for t,x in enumerate(u)):
                    continue
                if any(z>sum(min(5,x) for x in v) for z in u):
                    continue
                yield from visit(step+1,(u,v,w),chosen+[5*step+k for k in cells])
    return set(visit(0,m,[]))


def complete(m):
    # A full plane contributes five to each remaining margin. With one
    # hole in an otherwise full plane, subtract its contribution explicitly.
    full = {25*i+x for i,n in enumerate(m[0]) if n==25 for x in range(25)}
    nearly = {25*i+x for i,n in enumerate(m[0]) if n==24 for x in range(25)}
    partial, = [i for i,n in enumerate(m[0]) if 0<n<24]
    need = {}
    for h in nearly or [None]:
        fixed = full|(nearly-{h})
        mm = margins(fixed)
        target = tuple(a-b for row,old in zip(m[1:],mm[1:]) for a,b in zip(row,old))
        need.setdefault(target,[]).append(fixed)
    result = set()
    for cells in combinations(range(25),m[0][partial]):
        cnt = [0]*10
        for x in cells:
            cnt[x//5] += 1
            cnt[5+x%5] += 1
        for fixed in need.get(tuple(cnt),()):
            result.add(frozenset(fixed|{25*partial+x for x in cells}))
    return result


if __name__=="__main__":
    start = perf_counter()
    data = load()
    result = dict(orbit=orbit())
    seen = {}
    for b,f in enumerate(("raw","body")):
        for i,k in enumerate(("up","down")):
            S = frozenset(x for p in data.values() for s,x in p[b:] if i==s)
            if S not in seen:
                m = margins(S)
                solutions = solve(m)
                assert solutions==complete(m) and S in solutions
                seen[S] = dict(margins=m,count=len(solutions),
                               alternatives=[dict(add=sorted(r-S),remove=sorted(S-r))
                                             for r in sorted(solutions,key=sorted) if r!=S][:5])
            result[f+"_"+k] = seen[S]
    print(result)
    (OUT/"margins.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("seconds",perf_counter()-start)
