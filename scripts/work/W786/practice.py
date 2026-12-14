"""Small exhaustive oracles, full W769-style plants and fork experiment."""
from collections import Counter, defaultdict
from itertools import product, permutations
import json
import time

import direct
import links
import model as m

P = tuple(permutations(range(3)))


def exhaustive(ys, j, sig, pool, mode, d=None):
    """Enumerate full books, including all unused entries of T. H is forced on its support."""
    n = len(pool)
    if mode == 'balanced':
        candidates = product(range(3), repeat=n+1)
    else:
        def orders():
            for perm in product(P, repeat=n//3):
                order = [perm[x][pool[:r].count(x)] for r, x in enumerate(pool)]
                yield order + [order[d]]
        candidates = orders()
    ok = 0
    for tags in candidates:
        if mode == 'balanced' and sorted(tags.count(c) for c in range(3)) != [n//3, n//3, n//3+1]:
            continue
        table = {}
        owner = (*pool, pool[d]) if mode == 'group' else range(n+1)
        good = True
        for row in ys:
            for t in range(j+1, len(row)):
                z = owner[row[t-j]], owner[row[t-j-1]]
                if sig[t][table.setdefault(z, sig[t].index(tags[row[t]]))] != tags[row[t]]:
                    good = False
                    break
            if not good:
                break
        ok += good
    return ok


def compare(ys, j, sig, pool, mode, d, expected=None):
    a, sa = links.solve(m.events(ys, j), sig, pool, mode, d)
    b, sb = direct.solve(ys, j, sig, pool, mode, d)
    assert (a is None) == (b is None), (ys, j, sig, pool, mode, d, a, b)
    if expected is not None:
        assert bool(expected) == (a is not None)
    if a is not None and (d is not None or mode == 'balanced'):
        for tags in (a, b):
            m.check(ys, j, sig, pool, mode, tags, d)
    return sa['why']


def random_book(g, pool):
    perm = [g.choice(P) for _ in range(len(pool)//3)]
    order = [perm[x][pool[:r].count(x)] for r, x in enumerate(pool)]
    book = {(x, order[r]): r for r, x in enumerate(pool)}
    return order, book


def plant(g, xs, j, sig, pool, full):
    n = len(pool)
    tags, book = random_book(g, pool)
    H = {(x, y): g.randrange(3) for x in set(pool) for y in set(pool)}
    ys = []
    for row in xs:
        out = []
        for t, x in enumerate(row):
            h = H[row[t-j], row[t-j-1]] if t > j else g.randrange(3)
            out.append(book[x, sig[t][h]])
        ys.append(out)
    if full:
        freq = Counter(r for y in ys for r in y[j+1:])
        d = g.choice(sorted(r for r in freq if freq[r] >= 3))
    else:
        d = g.randrange(n)
    while True:
        ranks = [[n if a == d and g.randrange(2) else a for a in row] for row in ys]
        seen = {r for y in ranks for r in y[j+1:]}
        if not full or {d, n} <= seen:
            break
    return ranks, tags+[tags[d]], d


def tiny():
    counts = Counter()
    for size in (1, 2, 3):
        g = m.rng('tiny', size)
        n = 3*size
        for trial in range(160):
            j = g.randint(1, 2)
            pool = list(range(size))*3
            g.shuffle(pool)
            sig = [g.choice(P) for _ in range(10)]
            if trial % 2:
                xs = [[g.randrange(size) for _ in range(g.randint(5, 10))] for p in range(3)]
                ys, tags, true = plant(g, xs, j, sig, pool, False)
                m.check(ys, j, sig, pool, 'group', tags, true)
            else:
                ys = [[g.randrange(n+1) for _ in range(g.randint(5, 10))] for p in range(3)]
            for mode in ('group', 'middle', 'balanced'):
                if mode == 'balanced' and size == 3:
                    continue
                any_ok = False
                for d in ([None] if mode == 'balanced' else range(n)):
                    count = exhaustive(ys, j, sig, pool, mode, d)
                    why = compare(ys, j, sig, pool, mode, d, count)
                    counts[f'{size}/{mode}/{why}'] += 1
                    any_ok |= bool(count)
                assert not trial % 2 or any_ok
                if mode != 'balanced':
                    why = compare(ys, j, sig, pool, mode, None)
                    assert not any_ok or why == 'ok'
    # A self-loop requiring a 3-cycle, two transpositions with disjoint fixed
    # sets, and a length-three cycle with no self-loop. One pool suffices.
    I, f, g, q = (0,1,2), (1,0,2), (0,2,1), (1,2,0)
    for row, tail in [([0,0], [I,q]), ([0,0,0], [I,f,g])]:
        ys, sig = [[1,2]+row], [I,I]+tail
        for d in range(3):
            assert compare(ys, 1, sig, [0]*3, 'group', d, False) == 'cycle'
    # Three contexts form a directed cycle on ranks 0,1,2. The last
    # context recurs one clock later and imposes a three-cycle on tags.
    ys = [[3*k, 3*k, k] for k in range(3)] + [[9, 3*k, 3*k, (k+1)%3] for k in range(3)]
    # Only the last edge needs a nonidentity transform, so put the first
    # two second visits in short panels as well.
    ys[3:5] = [row[1:] for row in ys[3:5]]
    for d in range(12):
        assert compare(ys, 1, [I,I,I,q], [i//3 for i in range(12)], 'group', d, False) == 'cycle'
    return dict(counts)


def texts(g, book, wires, st):
    xs = []
    for row in wires:
        length = len(row)-st
        k = g.randrange(len(book)-length+1)
        xs.append(book[k:k+length])
    for src, dsts, end in [(0, range(1,9), 2), (3, range(4,9), 5), (4, (6,7,8), 9),
                           (6, (7,8), 20), (0, (1,2), 24)]:
        k = end+1-st
        for dst in dsts:
            xs[dst][:k] = xs[src][:k]
    for a, b, u, v in [(0,1,37,49), (6,8,38,40)]:
        xs[b][u-st:v+1-st] = xs[a][u-st:v+1-st]
    return xs


def full():
    wires, decks = m.inputs()
    out = []
    for lang, text in m.books().items():
        for i, (name, rule, j) in enumerate(product(decks, m.w.RULES, m.v.JS)):
            g = m.rng('full', lang, i)
            s = (1+i%2) if name == 'D' else 0
            mixed, stride, direction = (i//2)%2, i%2, 'WI'[(i//4)%2]
            pool, sig, spare = m.layout(s, mixed, stride, direction)
            st, B = m.w.start_of(rule), decks[name]
            order = g.sample(range(27), 27)
            xs = [[order[c] for c in row] for row in texts(g, text, wires, st)]
            ys, tags, d = plant(g, xs, j, sig, pool, True)
            glyph = [m.w.encode(B, y, rule, row[:st]) for row, y in zip(wires, ys)]
            assert m.read(B, glyph, rule) == ys
            owner = (*pool, pool[d])
            pairs = defaultdict(set)
            for t, p, a, b, c in m.events(ys, j):
                pairs[owner[b],owner[c]].add((b, c))
            both = sum(any(a != c and b != e for (a,b), (c,e) in product(S, repeat=2)) for S in pairs.values())
            assert both
            for mode in ('group', 'middle', 'balanced'):
                dup = None if mode == 'balanced' else d
                m.check(ys, j, sig, pool, mode, tags, dup)
                compare(ys, j, sig, pool, mode, dup, True)
                if dup is not None:
                    compare(ys, j, sig, pool, mode, None, True)
            # Deliberately advance one whole clock, using the same planted duplicate.
            wrong = compare(ys, j, sig[1:], pool, 'group', d)
            out.append([lang, i, d, sum(y[j+1:].count(81) for y in ys), both, wrong])
    return out


if __name__ == '__main__':
    a = time.process_time()
    small = tiny()
    print(small, flush=True)
    fullrows = full()
    result = dict(tiny=small, full=fullrows, cpu=time.process_time()-a)
    print(len(fullrows), Counter(row[-1] for row in fullrows), result['cpu'])
    (m.OUT/'controls.json').write_text(json.dumps(result, indent=1)+'\n')
