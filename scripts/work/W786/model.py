"""Inputs, fixed clock menu and complete replay. No letter names on Eye traces."""
from pathlib import Path
import random
import sys
import types
from itertools import product
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W786'
sys.path.insert(0, str(ROOT / 'scripts/work/W769'))
# W721 imports NumPy for its separate matrix routines. Do not require it for list readers.
try:
    import numpy
except ModuleNotFoundError:
    sys.modules['numpy'] = types.ModuleType('numpy')
import w769lib as v
w = v.w
STOPS = (('D9', 1465118639), ('D', 278659395), ('D', 1914101305))


def rng(*path):
    return random.Random('/'.join(map(str, (786,) + path)))


def inputs():
    wires, decks = w.load_wires(), w.load_decks()
    # partitions of shared prefixes at their last common raw column
    for end, groups in [(2, ['012345678']), (5, ['012', '345678']),
                        (9, ['012', '3', '4678', '5']),
                        (20, ['012', '3', '4', '5', '678']),
                        (24, ['012', '3', '4', '5', '6', '7', '8']),
                        (25, list('012345678'))]:
        seen = {}
        for i, row in enumerate(wires):
            seen.setdefault(tuple(row[1:end+1]), []).append(str(i))
        assert set(map(''.join, seen.values())) == set(groups), (end, seen)
    for count, (name, state) in zip((9, 82, 83), STOPS):
        B, s = w.W.shuffle(count)
        assert s == state and B == decks[name] and B[74:] == [m[0] for m in wires]
    return wires, decks


def read(B, wires, rule):
    st = w.start_of(rule)
    first = B[0] if st == 1 else wires[0][2]
    # The SD library assumes there was no initial barred card hit.
    if any(m[st] == first for m in wires):
        return None
    ys = w.trace(B, wires, rule)
    # Position replay of M with a relabelled c2 (the library assumes c2=5).
    if rule[0] == 'M' and st == 3 and first != 5:
        def change(x):
            return 5 if x == first else first if x == 5 else x
        check = w.trace_indep(list(map(change, B)), [list(map(change, m)) for m in wires], rule)
    else:
        check = w.trace_indep(B, wires, rule)
    assert ys == check and ys is not None
    assert all(w.encode(B, y, rule, m[:st]) == m for m, y in zip(wires, ys))
    return ys


def inverse(p):
    return tuple(p.index(i) for i in range(len(p)))


@lru_cache(None)
def layout(stop, mixed, stride, direction, size=160):
    s = STOPS[stop][1]
    deck = list(range(81))
    if mixed:
        for i in range(80, 0, -1):
            s, k = w.R(s, i+1)
            deck[i], deck[k] = deck[k], deck[i]
    pool = tuple(i % 27 if stride else i // 3 for i in inverse(deck))
    stream = w.clock_stream(s, size)
    sig = tuple(w.sigma_of(L, direction) for L, _ in stream)
    spare = tuple(e for _, e in stream)
    assert (pool, sig, spare) == alternate(stop, mixed, stride, direction, size)
    return pool, sig, spare


def alternate(stop, mixed, stride, direction, size):
    """Build every draw directly at its exponent. Track inverse positions by transpositions."""
    p = 2147483647
    base = (9, 82, 83)[stop]

    def pick(at, last):
        state = 234899046 * pow(16807, base+at, p) % p
        return (2*last*state + p) // (2*p)

    pos = list(range(81))
    if mixed:
        for t in range(1, 81):
            a = 81-t
            b = pick(t, a)
            pos = [a if x == b else b if x == a else x for x in pos]
    pool = tuple(divmod(i, 27)[1] if stride else divmod(i, 3)[0] for i in pos)
    sig, spare = [], []
    for t in range(size):
        a = 80*mixed + 3*t
        j, k = pick(a+1, 2), pick(a+2, 1)
        order = []
        for x in range(3):
            y = j if x == 2 else 2 if x == j else x
            order.append(k if y == 1 else 1 if y == k else y)
        if direction == 'W':
            order = sorted(range(3), key=order.__getitem__)
        sig.append(tuple(order))
        spare.append(pick(a+3, 1))
    return pool, tuple(sig), tuple(spare)


def events(ys, j, late=0):
    # W769 uses 82 as its radix. Tiny rank values are below that too.
    return [(t, p, a, *divmod(z, 82)) for t, row in v.events(ys, j, late)
            for p, a, z in row]


def check(ys, j, sig, pool, mode, tags, duplicate=None, late=0):
    """Fill H independently and emit the entire suffix, preserving each legal twin choice."""
    n = len(pool)
    assert len(tags) == n+1 and sorted(tags.count(i) for i in range(3)) == [n//3, n//3, n//3+1]
    if mode != 'balanced':
        assert 0 <= duplicate < n and tags[n] == tags[duplicate]
        book = {(x, tags[r]): r for r, x in enumerate(pool)}
        assert len(book) == n
        owner = (*pool, pool[duplicate])
    idx = owner if mode == 'group' else range(n+1)
    H, new = {}, []
    for row in ys:
        out = list(row[:late+j+1])
        for t in range(late+j+1, len(row)):
            a = row[t]
            z = idx[out[t-j]], idx[out[t-j-1]]
            h = H.setdefault(z, sig[t].index(tags[a]))
            u = sig[t][h]
            assert u == tags[a]
            if mode != 'balanced':
                b = book[owner[a], u]
                if a == n and b == duplicate:
                    b = n
                assert b == a
            out.append(a)
        assert out == row
        new.append(out)
    if n == 81 and mode != 'group':
        assert v.check_witness(ys, j, list(tags), {82*a+b: h for (a, b), h in H.items()}, late)
    return new


def menus():
    return product(range(3), w.RULES, (0, 1), (0, 1), v.JS, 'WI')


def books():
    return {lang: [alpha.index(c) for c in w.normalize(Path(w.BOOKS[lang]).read_text(encoding='utf-8'), alpha)]
            for lang, alpha in w.ALPHAS.items()}
