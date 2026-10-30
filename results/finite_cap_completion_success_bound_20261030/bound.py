"""Exact residual-word counting and certified iid success bounds. No random data."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations
from math import factorial, prod


def bins(n, M):
    return [((j+1)*M+n-1)//n-(j*M+n-1)//n for j in range(n)]


def delta(n, M):
    return F((M % n)*(n-M % n), n*M)


def epsilon(n, M):
    b = bins(n, M)
    return sum((abs(F(x*y, M*M)-F(1, n*n)) for x in b for y in b), F(0))/2


def all_output(n, M, h, C, free):
    return min(F(1), h*epsilon(n, M)+C*sum(
        (delta(j, M) for m in free for j in range(2, m+1)), F(0)))


def setup(c):
    B = [set() for _ in c['S']]
    for h in c['H']:
        for i, start in ((h['i'], h['start']), (h['j'], h['other_start'])):
            B[i].update(range(start, start+h['length']))
    U = sorted({c['S'][i][t] for i, b in enumerate(B) for t in b})
    A = {c['S'][i][t] for i, b in enumerate(B) for t in b if t <= c['OPEN'][i]}
    return B, U, A


def base(c, p):
    B, _, A = setup(c)
    if any(p[a] != a for a in A):
        return None
    rows = []
    for i, s in enumerate(c['S']):
        row = tuple(x if t <= c['OPEN'][i] else p[x] if t in B[i] else None
                    for t, x in enumerate(s))
        r = Counter(s)
        r.subtract(x for x in row if x is not None)
        if min(r.values(), default=0) < 0 or any(
                a is not None and a == b for a, b in zip(row, row[1:])):
            return None
        rows.append(row)
    return tuple(rows)


@lru_cache(None)
def count_words(source, row):
    residual = Counter(source)
    residual.subtract(x for x in row if x is not None)
    labels = tuple(sorted(residual))
    initial = tuple(residual[x] for x in labels)
    if min(initial, default=0) < 0:
        return 0, 0, 0

    @lru_cache(None)
    def dp(t, counts, last):
        if t == len(row):
            return int(not any(counts))
        if row[t] is not None:
            return 0 if row[t] == last else dp(t+1, counts, row[t])
        total = 0
        for j, x in enumerate(labels):
            if counts[j] and x != last:
                rem = list(counts)
                rem[j] -= 1
                total += dp(t+1, tuple(rem), x)
        return total

    legal = dp(0, initial, -1)
    orders = factorial(sum(initial))//prod(factorial(x) for x in initial)
    return legal, orders, dp.cache_info().currsize


def body_bound(source, row, M):
    k, d, visits = count_words(tuple(source), tuple(row))
    m = row.count(None)
    uniform = F(k, d) if d else F(0)
    rho = prod((F(j*(M//j), M) for j in range(2, m+1)), start=F(1))
    eta = prod((F(j*((M+j-1)//j), M) for j in range(2, m+1)), start=F(1))
    loss = sum((delta(j, M) for j in range(2, m+1)), F(0))
    lower = max(F(0), rho*uniform, 1-eta*(1-uniform), uniform-loss)
    return dict(legal=k, orders=d, states=visits, uniform=uniform,
                rho=rho, eta=eta, loss=loss, lower=lower, free=m)


@lru_cache(None)
def attempt(source, row, M, ideal=False):
    residual = Counter(source)
    residual.subtract(x for x in row if x is not None)
    pool = tuple(x for x in sorted(residual) for _ in range(residual[x]))
    law = {pool: F(1)}
    for n in range(len(pool), 1, -1):
        w = [F(1, n)]*n if ideal else [F(x, M) for x in bins(n, M)]
        nxt = defaultdict(F)
        for arr, mass in law.items():
            for j, prob in enumerate(w):
                a = list(arr)
                a[n-1], a[j] = a[j], a[n-1]
                nxt[tuple(a)] += mass*prob
        law = nxt
    good = {}
    for arr, mass in law.items():
        it = iter(arr)
        word = tuple(next(it) if x is None else x for x in row)
        if all(a != b for a, b in zip(word, word[1:])):
            good[word] = mass
    return good


def graph(c, ideal=False):
    n, M = c['N'], c['M']
    states = [p for p in permutations(range(n)) if base(c, p) is not None]
    ix = {p: j for j, p in enumerate(states)}
    _, _, A = setup(c)
    w = [1]*n if ideal else bins(n, M)
    den = n*n if ideal else M*M
    rows = []
    for i, p in enumerate(states):
        r = defaultdict(int)
        for a in range(n):
            for b in range(a+1, n):
                if a in A or b in A:
                    continue
                z = list(p)
                z[a], z[b] = z[b], z[a]
                j = ix.get(tuple(z), i)
                if j != i:
                    r[j] += 2*w[a]*w[b]
        r[i] += den-sum(r.values())
        rows.append(dict(r))
    return states, rows, den


def cap_mass(p, C):
    return 1-(1-p)**C


def old_lower(c, h, free):
    # Original-order first attempt, all-self proposals; valid no-double originals.
    return F(1, c['N']**h)*prod(
        (F(c['M']//j, c['M']) for m in free for j in range(2, m+1)), start=F(1))


def certify(actual, lower):
    if lower < 0 or lower > actual:
        raise ValueError('OVERCLAIM: success lower exceeds exact success')


def conditional(B, alpha):
    return min(F(1), B/alpha) if alpha else F(1)
