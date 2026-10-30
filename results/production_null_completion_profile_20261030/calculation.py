"""Exact finite counts and conditional iid binomial inference; no source access."""
import hashlib
import itertools
import math
import random
from collections import Counter
from fractions import Fraction
from functools import lru_cache

from scipy.stats import beta

FAMILY = 64*3*9 + 4*3*9 + 4*9*2  # main + excluded pilot + four dev packets, n=256/512
TAIL = Fraction(1, 40*FAMILY)  # alpha=.05; two tails, Bonferroni family
GRID = 1 << 40
MEMO_CAP = 2048
FREE_CAP = 16


def residual(source, base):
    assert len(source) == len(base)
    remain = Counter(source)
    for v in base:
        if v is not None:
            remain[v] -= 1
    assert min(remain.values(), default=0) >= 0, 'negative residual'
    pool = [v for v in sorted(remain) for _ in range(remain[v])]
    assert len(pool) == base.count(None), 'residual length'
    d = math.factorial(len(pool)) // math.prod(math.factorial(n) for n in remain.values())
    return pool, d


def legal_a(base, order):
    """Streaming fill checker, including both fixed/free boundaries."""
    it = iter(order)
    previous = None
    for v in base:
        v = next(it) if v is None else v
        if previous == v:
            return False
        previous = v
    return True


def legal_b(source, base, order):
    """Separate materialized checker: explicit position map + histograms."""
    holes = [i for i, v in enumerate(base) if v is None]
    assert len(holes) == len(order)
    word = list(base)
    for i, v in zip(holes, order):
        word[i] = v
    assert Counter(source) == Counter(word), 'fill histogram'
    assert all(v is None or word[i] == v for i, v in enumerate(base))
    return not any(word[i] == word[i+1] for i in range(len(word)-1))


def obstruction(base, pool):
    """A necessary independent-set capacity bound for each residual symbol."""
    if any(a is not None and a == b for a, b in zip(base, base[1:])):
        return dict(type='known_adjacent_double')
    for v, count in sorted(Counter(pool).items()):
        allowed = [i for i, x in enumerate(base) if x is None
                   and (i == 0 or base[i-1] != v)
                   and (i+1 == len(base) or base[i+1] != v)]
        chosen = []
        for i in allowed:
            if not chosen or i > chosen[-1]+1:
                chosen.append(i)
        if count > len(chosen):
            return dict(type='symbol_independent_set_capacity', symbol=v, required=count,
                        maximum=len(chosen), allowed_positions=allowed, greedy_maximum=chosen)
    return None


def exact_count(source, base, free_cap=FREE_CAP, memo_cap=MEMO_CAP):
    pool, d = residual(source, base)
    witness = obstruction(base, pool)
    if witness:
        return dict(status='EXACT_ZERO', c=0, d=str(d), nodes=0, proof=witness)
    # Every order legal if all residual items are distinct and none can hit an
    # equal fixed neighbor. This is a sufficient all-orders certificate.
    symbols = set(pool)
    all_legal = len(symbols) == len(pool) and all(
        (i == 0 or base[i-1] is None or base[i-1] not in symbols)
        and (i+1 == len(base) or base[i+1] is None or base[i+1] not in symbols)
        for i, x in enumerate(base) if x is None)
    if all_legal:
        return dict(status='EXACT_ALL', c=d, d=str(d), nodes=0, proof='distinct residuals; safe fixed neighbors')
    if len(pool) > free_cap:
        return dict(status='UNKNOWN_SIZE_CAP', c=None, d=str(d), nodes=0,
                    free_positions=len(pool), free_cap=free_cap)
    labels = sorted(set(pool))
    initial = tuple(pool.count(v) for v in labels)
    nodes = 0

    class Capped(Exception):
        pass

    @lru_cache(None)
    def count(pos, previous, counts):
        nonlocal nodes
        nodes += 1
        if nodes > memo_cap:
            raise Capped
        if pos == len(base):
            return int(not any(counts))
        v = base[pos]
        if v is not None:
            return 0 if v == previous else count(pos+1, v, counts)
        total = 0
        for j, v in enumerate(labels):
            if counts[j] and v != previous:
                left = list(counts)
                left[j] -= 1
                total += count(pos+1, v, tuple(left))
        return total

    try:
        c = count(0, -1, initial)
    except Capped:
        return dict(status='UNKNOWN_MEMO_CAP', c=None, d=str(d), nodes=nodes, memo_cap=memo_cap)
    assert 0 <= c <= d
    return dict(status='EXACT_DP', c=c, d=str(d), nodes=nodes)


def whole_words(source, base, alphabet):
    """Calibration only: full Cartesian words, independent of residual DP."""
    hist = Counter(source)
    return [w for w in itertools.product(range(alphabet), repeat=len(source))
            if Counter(w) == hist
            and all(v is None or w[t] == v for t, v in enumerate(base))
            and all(w[t] != w[t+1] for t in range(len(w)-1))]


class Unbiased:
    """Tagged deterministic MT words; ideal iid coverage is an assumption only."""
    def __init__(self, seed):
        assert 478000000 <= seed < 479000000
        self.rng = random.Random(seed)
        self.words = self.rejects = 0

    def below(self, n):
        assert 0 < n <= 2**32
        cutoff = 2**32-(2**32 % n)
        while True:
            word = self.rng.getrandbits(32)
            self.words += 1
            if word < cutoff:
                return word % n
            self.rejects += 1


def probes(source, base, n, seed):
    pool, d = residual(source, base)
    r = Unbiased(seed)
    successes = 0
    unique = set()
    first = None
    for _ in range(n):
        order = pool.copy()
        for j in range(len(order)-1, 0, -1):
            k = r.below(j+1)
            order[j], order[k] = order[k], order[j]
        a, b = legal_a(base, order), legal_b(source, base, order)
        assert a == b, 'two legal-fill checkers'
        if a:
            successes += 1
            unique.add(tuple(order))
            if first is None:
                first = order.copy()
    return dict(successes=successes, trials=n, seed=seed, words=r.words,
                rejected_words=r.rejects, distinct_positive_witnesses=len(unique), first_order=first)


def binomial_tail_numerator(n, k, a, denominator, upper):
    """Exact integer numerator over denominator**n (no float probability)."""
    b = denominator-a
    if a == 0:
        return int((0 >= k) if upper else (0 <= k))*denominator**n
    if b == 0:
        return int((n >= k) if upper else (n <= k))*denominator**n
    lo, hi = (k, n) if upper else (0, k)
    term = math.comb(n, lo)*a**lo*b**(n-lo)
    total = term
    for j in range(lo, hi):
        term = term*(n-j)*a // ((j+1)*b)
        total += term
    return total


@lru_cache(None)
def interval(k, n):
    """Outward dyadic Clopper-Pearson endpoints, exact tail certificates.

    scipy locates a candidate only; exact integer polynomial inequalities
    certify that both returned endpoints are conservative at TAIL.
    """
    approx_l = 0 if k == 0 else beta.ppf(float(TAIL), k, n-k+1)
    approx_u = 1 if k == n else beta.ppf(1-float(TAIL), k+1, n-k)
    a = max(0, math.floor(approx_l*GRID)-2)
    b = min(GRID, math.ceil(approx_u*GRID)+2)
    target = GRID**n*TAIL.numerator
    while k and binomial_tail_numerator(n, k, a, GRID, True)*TAIL.denominator > target:
        a -= 1
    while k < n and binomial_tail_numerator(n, k, b, GRID, False)*TAIL.denominator > target:
        b += 1
    return a, b, GRID


def bounds(exact, observation):
    d = int(exact['d'])
    lo, hi, den = interval(observation['successes'], observation['trials'])
    if exact['c'] is not None:
        c = exact['c']
        assert (c == 0 and observation['successes'] == 0) or c > 0
        assert (c == d and observation['successes'] == observation['trials']) or c < d
        lower = upper = c
    else:
        lower = max(observation['distinct_positive_witnesses'], (d*lo+den-1)//den)
        upper = max(1, d*hi//den)  # zero observations alone never become an exact-zero label
    assert 0 <= lower <= upper <= d
    return dict(q_interval=[str(Fraction(lower, d)), str(Fraction(upper, d))],
                c_interval=[str(lower), str(upper)],
                binomial_q_dyadic=[lo, hi, den], confidence_family=FAMILY,
                exact_count=exact['c'] is not None)


def cap_failure(q, cap=100000):
    if q <= 0:
        return 1.0
    if q >= 1:
        return 0.0
    return math.exp(cap*math.log1p(-q))


def cap_success(q, cap=100000):
    if q <= 0:
        return 0.0
    if q >= 1:
        return 1.0
    return -math.expm1(cap*math.log1p(-q))


def log_failure(q, cap=100000):
    if q <= 0:
        return 0.0
    if q >= 1:
        return '-inf'
    return cap*math.log1p(-q)


def aggregate(cells, cap=100000):
    lower = [int(c['bounds']['c_interval'][0]) for c in cells]
    upper = [int(c['bounds']['c_interval'][1]) for c in cells]
    loglo = '-inf' if 0 in lower else sum(math.log2(x) for x in lower)-1e-10
    loghi = '-inf' if 0 in upper else sum(math.log2(x) for x in upper)+1e-10
    def outward(q, down):
        q = Fraction(q)
        value = float(q)
        if (down and Fraction(value) > q) or (not down and Fraction(value) < q):
            value = math.nextafter(value, -math.inf if down else math.inf)
        return value
    qlo = [outward(c['bounds']['q_interval'][0], True) for c in cells]
    qhi = [outward(c['bounds']['q_interval'][1], False) for c in cells]
    flo = [cap_failure(q, cap) for q in qhi]
    fhi = [cap_failure(q, cap) for q in qlo]
    a_lo = math.prod(cap_success(q, cap) for q in qlo)
    a_hi = math.prod(cap_success(q, cap) for q in qhi)
    # Union bound retained in log space when exp underflows, never claim exact 0.
    logs = [log_failure(q, cap) for q in qlo]
    finite = [x for x in logs if x != '-inf']
    if not finite:
        log_union = '-inf'
    else:
        maximum = max(finite)
        log_union = min(0.0, maximum+math.log(sum(math.exp(x-maximum) for x in finite))+1e-8)
    return dict(log2M_interval=[loglo, loghi], A_C_interval_float=[a_lo, a_hi],
                failure_upper_float=min(1.0, sum(fhi)), log_failure_union_upper=log_union,
                cap=cap, infinite_log_bound=loglo == '-inf' or loghi == '-inf',
                log_failure_numerical_allowance=1e-8,
                probability_scope='conditional on iid uniform-index trials; no deterministic PRNG coverage')


def floor_delta(m):
    """Coupling bound for one shuffle; iid uniform 32-bit words, floor indexing."""
    return sum((Fraction((2**32 % n)*(n-2**32 % n), n*2**32)
                for n in range(2, m+1)), Fraction(0))
