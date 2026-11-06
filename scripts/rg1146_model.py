"""Rebuilt paid-wheel puzzle mechanics. No original runtime imports.

Arithmetic definitions were recovered through the disclosed specification gaps.
The puzzle consumer in rg1146_sat uses forward emission clauses, not the old
inverse-domain consumer. All positions are zero based; death counts are one based.
"""
from functools import lru_cache
from math import gcd

NAMES = ('DENSITY_QUAD DENSITY_CARRY DENSITY_MIRROR SUTURE_CUBE '
         'SUTURE_EUCLID SUTURE_FOLD NODE_BEAT NODE_CHIRP NODE_RETURN '
         'XYLEM_BRANCH XYLEM_INTERLEAVE XYLEM_RECOVER EXINE_DIVISOR '
         'EXINE_LACUNA EXINE_APERTURE EXINE_RETURN').split()
ALIGN = (54, 57, 60, 50, 52, 54, 56, 58, 60)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LABELS = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '
CHAIN = 'CHAIN_DENSITY_QUAD'


@lru_cache(None)
def bank(recipe, n=83, a=27):
    j = recipe + 1
    scores = []
    for x in range(n):
        kind = recipe % 5
        if kind == 0:
            score = ((x*x+j*x+7*(x % 5)) % n, (x*j) % n, x)
        elif kind == 1:
            score = ((x**3+j*x*x+11*(x % 7)) % n, x)
        elif kind == 2:
            score = (((x ^ (x >> 1))*(j+2)+x*x) % n, x)
        elif kind == 3:
            score = ((x*x+3*j*(x//3)+5*(x % 3)**2) % n, x)
        else:
            score = ((sum(x % d for d in (2, 3, 5, 7))*(j+1)+x**3) % n, x)
        scores.append((score, x))
    return tuple(x for _, x in sorted(scores)[:a])


@lru_cache(None)
def chart(body, n=83):
    if body == 0:
        return tuple(range(n))
    exponent = 2*body+1
    while gcd(exponent, n-1) != 1:
        exponent += 1
    return tuple((pow((x+3*body) % n, exponent, n)+body*body) % n
                 for x in range(n))


def spec(name, n=83, a=27, period=None, switch=49):
    i = 0 if name == CHAIN else NAMES.index(name)
    return dict(id=name, n=n, A=a, P=period or 49+i, recipe=i,
                mode=i % 4, switch=switch, chained=name == CHAIN)


def slot(d, b, t):
    p = d['P']
    if t < d['switch']:
        return t % p
    turns, pos = divmod(t-ALIGN[b], p)
    if d['mode'] == 0:
        return pos
    if d['mode'] == 1:
        return (pos+turns) % p
    if d['mode'] == 2:
        return pos if turns % 2 == 0 else p-1-pos
    return (pos+turns*(turns+1)//2) % p


@lru_cache(None)
def emissions(recipe, b, active_chart, n=83, a=27):
    """Forward wheel: dial value -> ordered emissions for source ranks."""
    public = bank(recipe, n, a)
    face = chart(b, n) if active_chart else tuple(range(n))
    return tuple(tuple(face[(site+k) % n] for site in public) for k in range(n))


def encode(d, key, plaintext):
    assert len(key) == d['P'] and all(0 <= k < d['n'] for k in key)
    result = []
    for b, word in enumerate(plaintext):
        carry = result[-1][-1] if d['chained'] and b else 0
        out = []
        for t, rank in enumerate(word):
            assert 0 <= rank < d['A']
            late = t >= d['switch']
            value = emissions(d['recipe'], b, late, d['n'], d['A'])[key[slot(d,b,t)]][rank]
            out.append((value+(carry if late else 0)) % d['n'])
        result.append(out)
    return result


def literal_encode(d, key, plaintext):
    """Separate list wheel and explicit permutation lookup for certificates."""
    result = []
    public = bank(d['recipe'], d['n'], d['A'])
    for b, word in enumerate(plaintext):
        out = []
        for t, rank in enumerate(word):
            wheel = list(range(d['n']))
            for _ in range(key[slot(d,b,t)]):
                wheel.append(wheel.pop(0))
            value = wheel[public[rank]]
            if t >= d['switch']:
                value = chart(b, d['n'])[value]
                if d['chained'] and b:
                    value = (value+result[-1][-1]) % d['n']
            out.append(value)
        result.append(out)
    return result


def observations(d, ciphertext, horizon=None):
    count = 0
    for b, row in enumerate(ciphertext):
        carry = ciphertext[b-1][-1] if d['chained'] and b else 0
        for t, glyph in enumerate(row):
            count += 1
            if horizon is not None and count > horizon:
                return
            late = t >= d['switch']
            yield dict(body=b, clock=t, glyph=glyph, flat=count,
                       phase=slot(d,b,t), carry=carry if late else 0)


def rank_for(d, key, cell):
    e = emissions(d['recipe'], cell['body'], cell['clock'] >= d['switch'], d['n'], d['A'])
    row = tuple((x+cell['carry']) % d['n'] for x in e[key[cell['phase']]])
    return row.index(cell['glyph']) if cell['glyph'] in row else None


def decode(d, key, ciphertext):
    result = [[] for _ in ciphertext]
    for cell in observations(d, ciphertext):
        rank = rank_for(d, key, cell)
        if rank is None:
            return None
        result[cell['body']].append(rank)
    return result
