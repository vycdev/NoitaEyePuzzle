"""B: independent full-order prefix-interval counter and inversion arithmetic."""
from math import factorial
from common828 import constants, normalize, result


def rank(p):
    n = len(p)
    assert len(set(p)) == n and set(p) == set(range(n)) and p[0] > 0
    full = sum(sum(y < x for y in p[i+1:])*factorial(n-i-1) for i, x in enumerate(p))
    return full-factorial(n-1)


def unrank(n, r):
    c, _ = constants(n)
    assert 0 <= r < c
    value = r+factorial(n-1)
    available, out = list(range(n)), []
    for size in range(n, 0, -1):
        digit, value = divmod(value, factorial(size-1))
        out.append(available[digit])
        del available[digit]
    return out


def suffix_count(fixed, position, available):
    required = [v for v in fixed[position:] if v is not None]
    if any(v not in available for v in required) or len(set(required)) != len(required):
        return 0
    free = len(available)-len(required)
    if position > 0 or fixed[0] is not None:
        return factorial(free)
    forbidden = int(0 in available and 0 not in required)
    return (free-forbidden)*factorial(free-1) if free else 0


def solve(q):
    fixed, error = normalize(q)
    if error:
        return result(q, fixed, error)
    n = q['n']
    _, t = constants(n)
    limit = factorial(n-1)+t
    def visit(i, available, base):
        if i == n:
            return int(base < limit)
        total = 0
        width = factorial(n-i-1)
        for j, v in enumerate(available):
            if (i == 0 and v == 0) or (fixed[i] is not None and fixed[i] != v):
                continue
            lower = base+j*width
            if lower >= limit:
                continue
            rest = available[:j]+available[j+1:]
            ways = suffix_count(fixed, i+1, rest)
            if not ways:
                continue
            total += ways if lower+width <= limit else visit(i+1, rest, lower)
        return total
    count = visit(0, list(range(n)), 0)
    # Independently construct the smallest fixed-slot-compatible full permutation.
    available, m = list(range(n)), []
    for i in range(n):
        choices = [fixed[i]] if fixed[i] is not None else available[:]
        chosen = None
        for v in choices:
            if v not in available or (i == 0 and v == 0):
                continue
            rest = [a for a in available if a != v]
            if suffix_count(fixed, i+1, rest):
                chosen = v
                break
        if chosen is None:
            return result(q, fixed, 'NO_FIRST_CHOICE')
        m.append(chosen)
        available.remove(chosen)
    r = rank(m)
    assert (r < t) == (count > 0)
    return result(q, fixed, None, count, suffix_count(fixed, 0, list(range(n))), m, r)
