"""A: inclusive lex-bound sum and greedy minimum. No permutations iterator."""
from math import factorial
from common828 import constants, normalize, result


def unrank(n, r):
    c, _ = constants(n)
    assert 0 <= r < c
    f = factorial(n-1)
    a, r = divmod(r, f)
    out = [a+1]
    pool = [v for v in range(n) if v != a+1]
    while pool:
        f = factorial(len(pool)-1)
        a, r = divmod(r, f)
        out.append(pool.pop(a))
    return out


def rank(p):
    n = len(p)
    assert sorted(p) == list(range(n)) and p[0] != 0
    r = (p[0]-1)*factorial(n-1)
    pool = [v for v in range(n) if v != p[0]]
    for x in p[1:]:
        r += pool.index(x)*factorial(len(pool)-1)
        pool.remove(x)
    return r


def minimum(fixed):
    pool = set(range(len(fixed)))
    reserved = {v for v in fixed if v is not None}
    out = []
    for i, v in enumerate(fixed):
        if v is None:
            opts = pool-reserved-({0} if i == 0 else set())
            if not opts:
                return None
            v = min(opts)
        else:
            reserved.remove(v)
        out.append(v)
        pool.remove(v)
    return out


def solve(q):
    fixed, error = normalize(q)
    if error:
        return result(q, fixed, error)
    n = q['n']
    _, t = constants(n)
    m = minimum(fixed)
    if m is None:
        return result(q, fixed, 'NO_FIRST_CHOICE')
    r = rank(m)
    free = fixed.count(None)
    broad = factorial(free) if fixed[0] is not None else (
        (free-int(0 not in fixed))*factorial(free-1))
    bound = unrank(n, t-1)
    used = set()
    count = 0
    for i, b in enumerate(bound):
        future = {v for v in fixed[i+1:] if v is not None}
        f = fixed[i+1:].count(None)
        candidates = [v for v in range(b) if v not in used and v not in future
                      and (fixed[i] is None or fixed[i] == v) and (i != 0 or v != 0)]
        count += len(candidates)*factorial(f)
        if b in used or b in future or (fixed[i] is not None and fixed[i] != b):
            break
        used.add(b)
    else:
        count += 1
    assert (count > 0) == (r < t) and 0 <= count <= broad
    return result(q, fixed, None, count, broad, m, r)
