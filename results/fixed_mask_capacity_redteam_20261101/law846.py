"""Independent law/configuration/word implementations; no historical imports."""
from itertools import product, combinations
from math import comb, factorial
from functools import lru_cache

SETUP_COORDINATES = 0


@lru_cache(None)
def tables(order):
    global SETUP_COORDINATES
    rows = {v: order[i+1:]+order[:i+1] for i, v in enumerate(order)}
    inverse = {v: {label: offset for offset, label in enumerate(row)} for v, row in rows.items()}
    SETUP_COORDINATES += 2*len(order)**2
    return rows, inverse


@lru_cache(None)
def rank_table(order):
    global SETUP_COORDINATES
    SETUP_COORDINATES += len(order)
    return {v:i for i,v in enumerate(order)}


def config(n, a, forbidden, reset, order=None):
    f = sorted(forbidden)
    c = [x for x in range(n) if x not in f] if order is None else list(order)
    return dict(N=n, A=a, F=f, order=c, reset=reset)


def configs_a(scope):
    if scope == 'empty' or scope == 'copyonly':
        return []
    if scope == 'zero':
        return [config(3, 1, [0, 1, 2], None), config(3, 1, [0, 1], 2)]
    out = []
    for n in ([3] if scope == 'micro' else [3, 4, 5]):
        for bits in range(1 << n):
            f = [x for x in range(n) if bits & (1 << x)]
            c = [x for x in range(n) if x not in f]
            for a in range(1, n):
                for p in c or [None]:
                    out.append(config(n, a, f, p))
    if scope == 'full':
        for a in (27, 30):
            for size in (0, 83-a-1, 83-a):
                out.append(config(83, a, range(size), size))
    return out


def configs_b(scope):
    if scope in ('empty', 'copyonly'):
        return []
    if scope == 'zero':
        return [config(3, 1, [0, 1], 2), config(3, 1, [0, 1, 2], None)]
    out = []
    for n in ([3] if scope == 'micro' else [5, 4, 3]):
        for m in range(n, -1, -1):
            for allowed in combinations(range(n), m):
                excluded = sorted(set(range(n)).difference(allowed))
                for p in allowed or (None,):
                    for a in range(n-1, 0, -1):
                        out.append(config(n, a, excluded, p))
    if scope == 'full':
        for a in (30, 27):
            for m in (a, a+1, 83):
                out.append(config(83, a, range(83-m), 83-m))
    return out


def status(c):
    if c['reset'] is None:
        return 'NO_RESET'
    return 'FEASIBLE' if c['A'] < len(c['order']) else 'IMPOSSIBLE'


def words_a(a, depth):
    for length in range(depth+1):
        yield from (list(w) for w in product(range(a), repeat=length))


def words_b(a, depth):
    yield []
    for length in range(1, depth+1):
        for number in range(a**length):
            digits = [0]*length
            for j in range(length-1, -1, -1):
                number, digits[j] = divmod(number, a)
            yield digits


def encode_a(c, source, entering=None, mode='lawful'):
    """Materialized rotated successor tables, without modular arithmetic."""
    order = c['order']
    table = tables(tuple(order))[0]
    current = c['reset'] if entering is None else entering
    states, wire = [current], []
    for a in source:
        current = table[current][a-1 if mode == 'current' else a]
        states.append(current)
        wire.append(min(c['F']) if mode == 'forbidden' and c['F'] and current == order[0] else current)
    return wire, states


def encode_b(c, source, entering=None, mode='lawful'):
    """Cumulative rank arithmetic; no A table or A output reads."""
    order = c['order']
    i = rank_table(tuple(order))[c['reset'] if entering is None else entering]
    states, wire = [order[i]], []
    for a in source:
        i = (i+a+(mode != 'current')) % len(order)
        states.append(order[i])
        wire.append(c['F'][0] if mode == 'forbidden' and c['F'] and i == 0 else order[i])
    return wire, states


def inverse_a(c, wire, entering=None):
    order = c['order']
    previous = c['reset'] if entering is None else entering
    result = []
    for y in wire:
        offsets = tables(tuple(order))[1][previous]
        offset = offsets.get(y, c['A'])
        if offset >= c['A']:
            return None
        result.append(offset)
        previous = y
    return result


def inverse_b(c, wire, entering=None):
    order = c['order']
    ranks = rank_table(tuple(order))
    previous = ranks[c['reset'] if entering is None else entering]
    result = []
    for y in wire:
        if y not in ranks:
            return None
        displacement = (ranks[y]-previous) % len(order)
        if not 1 <= displacement <= c['A']:
            return None
        result.append(displacement-1)
        previous = ranks[y]
    return result


def choices(c):
    n, a, m = c['N'], c['A'], len(c['order'])
    return dict(mask=comb(n, len(c['F'])), order=factorial(m),
                output_names=factorial(n), source_names=factorial(a),
                reset=m, state_bits=(m-1).bit_length() if m else None,
                capacity=m-1 if m else None)


def count_formulas():
    left, right, tags = [], [], []
    for n in (3, 4, 5):
        left.append(sum(comb(n, m)*m*sum(sum(a**l for l in range(4))
                    for a in range(1, m)) for m in range(n+1)))
        right.append(n*sum(sum(comb(n-1, k) for k in range(a, n))*
                     sum(a**l for l in range(4)) for a in range(1, n)))
        tags.append((n-1)*(n*2**(n-1)+1))
    native = 2*sum(sum(a**l for l in range(3)) for a in (27, 30))
    return dict(by_allowed_size=left, by_reset_branch=right, tiny=sum(left),
                native=native, traces=sum(left)+native, tags=sum(tags)+6)
