"""Rational proposal/algorithm bounds; no production input or random tag."""
from fractions import Fraction as F
from collections import Counter
from decimal import Decimal, localcontext, ROUND_CEILING


def one(n, m):
    r = m % n
    return F(r*(n-r), n*m)


def pair(n, m):
    k, r = divmod(m, n)
    groups = [(k, n-r), (k+1, r)]
    return sum((a*b*abs(F(x*y, m*m)-F(1, n*n))
                for x, a in groups for y, b in groups), F(0))/2


def path_bound(n, m, h):
    return min(F(1), h*pair(n, m))


def fill_bound(c, h, cap, free):
    m = c['word_modulus'] if c['law'] == 'floor' else sum(c['word_counts'])
    if c['law'] != 'floor':
        a = c['word_counts']
        e = sum((abs(F(x*y, m*m)-F(1, c['N']**2)) for x in a for y in a), F(0))/2
    else:
        e = pair(c['N'], m)
    return min(F(1), h*e+cap*sum((one(n, m) for size in free for n in range(2, size+1)), F(0)))


def conditional_bound(epsilon, p, q):
    if not p or not q:
        return None
    return min(F(1), epsilon/max(p, q))



def identity_success_lower(c, h, free):
    # All-self proposal event has probability >= N^(-h). A specified legal
    # original residual ordering has at least one Fisher-Yates choice path.
    m = c['word_modulus'] if c['law'] == 'floor' else sum(c['word_counts'])
    lower = F(1, c['N']**h)
    for size in free:
        for n in range(2, size+1):
            lower *= F(m//n, m)
    return lower

def upper_decimal(x, places=18):
    with localcontext() as ctx:
        ctx.prec = 100
        ctx.rounding = ROUND_CEILING
        return str((Decimal(x.numerator)/Decimal(x.denominator)).quantize(Decimal(10)**-places))


def production():
    n, m = 83, 2**32
    d, e = one(n, m), pair(n, m)
    return dict(N=n, M=m, k=m//n, r=m % n, one_index_TV=str(d), ordered_pair_TV=str(e),
                one_index_upper=upper_decimal(d), ordered_pair_upper=upper_decimal(e),
                horizons=[dict(h=h, rational_upper=str(path_bound(n, m, h)),
                               decimal_upper=upper_decimal(path_bound(n, m, h))) for h in (2048, 8192)],
                successful_production_conditioning='Only a symbolic worst-case success lower bound is supplied; its conditional TV upper is 1 (vacuous).',
                generic_common_success_lower='83^(-h) * (floor(2^32/1027)/2^32)^1027, assuming valid original no-double source of total length <=1027 and C>=1',
                generic_lower_bin_count=m//1027,
                literal_PRNG_probability_claim=False)


def validate_bound(c, h, actual, claimed):
    if claimed < actual:
        raise ValueError('TV bound below exactly distinguishable finite-horizon law')
    if c['law'] == 'floor':
        assert claimed <= path_bound(c['N'], c['word_modulus'], h)


def independent_checks():
    rows = []
    for n in range(2, 8):
        for m in range(1, 20):
            raw = Counter(w*n//m for w in range(m))
            d = sum((abs(F(raw[i], m)-F(1, n)) for i in range(n)), F(0))/2
            e = sum((abs(F(raw[i]*raw[j], m*m)-F(1, n*n))
                     for i in range(n) for j in range(n)), F(0))/2
            assert d == one(n, m) and e == pair(n, m)
            assert e <= 2*d-d*d
            rows.append([n, m, str(d), str(e)])
    # Large-word check uses independent endpoint inequalities, no word enumeration.
    n, m = 83, 2**32
    a = []
    for i in range(n):
        lo = -(-i*m//n)
        hi = -(-(i+1)*m//n)
        assert 0 <= lo <= hi <= m
        assert lo*n >= i*m and (lo == 0 or (lo-1)*n < i*m)
        assert hi*n >= (i+1)*m and (hi-1)*n < (i+1)*m
        a.append(hi-lo)
    assert sum(a) == m
    assert sum((abs(F(x, m)-F(1, n)) for x in a), F(0))/2 == one(n, m)
    assert sum((abs(F(x*y, m*m)-F(1, n*n)) for x in a for y in a), F(0))/2 == pair(n, m)
    return dict(small_bin_cases=len(rows), production_counts=a, production=production())
