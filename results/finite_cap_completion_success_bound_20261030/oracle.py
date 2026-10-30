"""Independent literal permutation/index-path instruments; does not import bound."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product
from math import factorial


def bin_counts(n, M):
    # Binary integer threshold search, independent of the ceiling-bin formula.
    edges = []
    for j in range(n+1):
        lo, hi = 0, M
        while lo < hi:
            mid = (lo+hi)//2
            if mid*n//M >= j:
                hi = mid
            else:
                lo = mid+1
        edges.append(lo)
    return [b-a for a, b in zip(edges, edges[1:])]


def partial(c, p):
    sites = set()
    must = set()
    for h in c['H']:
        for i, t0 in ((h['i'], h['start']), (h['j'], h['other_start'])):
            for t in range(t0, t0+h['length']):
                sites.add((i, t))
                if t <= c['OPEN'][i]:
                    must.add(c['S'][i][t])
    if any(p[x] != x for x in must):
        return None
    out = []
    for i, s in enumerate(c['S']):
        row = []
        hist = Counter(s)
        for t, x in enumerate(s):
            v = x if t <= c['OPEN'][i] else p[x] if (i, t) in sites else None
            row.append(v)
            if v is not None:
                hist[v] -= 1
        if any(v < 0 for v in hist.values()):
            return None
        if any(row[t] is not None and row[t] == row[t-1] for t in range(1, len(row))):
            return None
        out.append(tuple(row))
    return tuple(out)


def kernel(c, ideal=False):
    states = [p for p in permutations(range(c['N'])) if partial(c, p) is not None]
    ix = {p: j for j, p in enumerate(states)}
    must = {c['S'][i][t] for h in c['H']
            for i, t0 in ((h['i'], h['start']), (h['j'], h['other_start']))
            for t in range(t0, t0+h['length']) if t <= c['OPEN'][i]}
    w = [1]*c['N'] if ideal else bin_counts(c['N'], c['M'])
    rows = []
    for p in states:
        r = defaultdict(int)
        for a, b in product(range(c['N']), repeat=2):
            q = list(p)
            if a not in must and b not in must:
                q[a], q[b] = q[b], q[a]
            r[ix.get(tuple(q), ix[p])] += w[a]*w[b]
        rows.append(dict(r))
    return states, rows, sum(w)**2


@lru_cache(None)
def paths(source, row, M, ideal=False):
    r = Counter(source)
    r.subtract(x for x in row if x is not None)
    pool = [x for x in sorted(r) for _ in range(r[x])]
    bounds = list(range(len(pool), 1, -1))
    weights = {n: [F(1, n)]*n if ideal else [F(x, M) for x in bin_counts(n, M)]
               for n in bounds}
    good = defaultdict(F)
    total = F(0)
    for choices in product(*(range(n) for n in bounds)):
        arr, prob = pool[:], F(1)
        for n, j in zip(bounds, choices):
            arr[n-1], arr[j] = arr[j], arr[n-1]
            prob *= weights[n][j]
        total += prob
        it = iter(arr)
        word = tuple(next(it) if x is None else x for x in row)
        if all(word[t] != word[t-1] for t in range(1, len(word))):
            good[word] += prob
    assert total == 1
    return dict(good)


def literal_words(source, row):
    r = Counter(source)
    r.subtract(x for x in row if x is not None)
    pool = [x for x in sorted(r) for _ in range(r[x])]
    orders = set(permutations(pool))
    good = set()
    for arr in orders:
        it = iter(arr)
        word = tuple(next(it) if x is None else x for x in row)
        if all(a != b for a, b in zip(word, word[1:])):
            good.add(word)
    return good, len(orders)


def independent_bound(source, row, M):
    good, d = literal_words(source, row)
    u = F(len(good), d)
    rho, eta, loss = F(1), F(1), F(0)
    for n in range(row.count(None), 1, -1):
        b = bin_counts(n, M)
        rho *= n*F(min(b), M)
        eta *= n*F(max(b), M)
        loss += sum((abs(F(x, M)-F(1, n)) for x in b), F(0))/2
    return dict(legal=len(good), orders=d, uniform=u, rho=rho, eta=eta, loss=loss,
                lower=max(F(0), rho*u, 1-eta*(1-u), u-loss), free=row.count(None))


def repeat(attempt, C):
    pending = F(1)
    result = defaultdict(F)
    for _ in range(C):
        for word, mass in attempt.items():
            result[word] += pending*mass
        pending *= 1-sum(attempt.values(), F(0))
    return dict(result), pending
