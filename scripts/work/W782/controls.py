"""Brute-force, plant, and adversarial checks before any target scoring."""
import time
from types import SimpleNamespace
from collections import Counter
from itertools import permutations, product
from shared import IDS, base, book, cell, L, plants, rng, save, validate_deal
from screen import Source, run_cell, physical
from constraints import join, masks, forward, forward_table, graph


def brute(c, xs, ys, arm):
    # Directly enumerate every reset, order and (in F) every digit word.
    n = c.A
    depth = max(map(len, xs))
    for first in range(n+1):
        if any(c.Q[first][c.C[x[0]]] != y[0] for x, y in zip(xs, ys)):
            continue
        for pi in permutations(range(n)):
            streams = [c.tape[1:depth]] if arm == 'S' else product(range(n), repeat=depth-1)
            for ks in streams:
                if all(c.Q[(pi[x[t-1]] + ks[t-1]) % n][c.C[x[t]]] == y[t]
                       for x, y in zip(xs, ys) for t in range(1, len(x))):
                    return True
    return False


def tiny():
    r = rng('tiny')
    stats = {a: Counter() for a in 'SF'}
    for i in range(2400):
        n = r.randrange(2, 5)
        m = n+r.randrange(3)
        q = [r.sample(range(m), m) for _ in range(n+1)]
        col = r.sample(range(m), n)
        dec = [[col.index(row.index(y)) if row.index(y) in col else -1
                for y in range(m)] for row in q]
        c = SimpleNamespace(A=n, Q=q, C=col, D=dec, tape=r.choices(range(n), k=4))
        xs = [r.choices(range(n), k=r.randint(1, 4)) for _ in range(2)]
        if i % 7 == 0:
            xs[1] = xs[0][:]
        first = r.randrange(n+1)
        pi = r.sample(range(n), n)
        for arm in 'SF':
            k = c.tape if arm == 'S' else r.choices(range(n), k=4)
            ys = [L.emit_y(c, first, pi, k, x) for x in xs]
            if i % 3 == 1:
                b = r.randrange(2)
                t = r.randrange(len(ys[b]))
                ys[b][t] = (ys[b][t]+1) % m
            if i % 3 == 2:
                ys = [r.choices(range(m), k=len(x)) for x in xs]
            actual = brute(c, xs, ys, arm)
            w, reason = join(c, masks(c), xs, ys, arm)
            z = forward(c, forward_table(c), xs, ys, arm)
            assert actual == (w is not None) == (z is not None)
            if actual:
                for v in (w, z):
                    physical(c, xs, ys, arm, v)
            stats[arm][reason] += 1
    # In Z4, distance 2 on one edge leaves distance 2 on the remaining
    # two images. Translating two adjacent pairs independently can succeed.
    assert graph(4, {(0,1):4, (2,3):2}) is None
    assert graph(4, {(0,1):2, (2,3):2}) is not None
    # Exhaust all nonempty difference domains on each edge of K4. Include
    # the unconstrained value (=all nonzero differences) as a missing edge.
    edges = [(i,j) for i in range(4) for j in range(i+1, 4)]
    valid = [[1 << ((p[j]-p[i]) % 4) for i,j in edges] for p in permutations(range(4))]
    good = 0
    for ds in product(range(2, 16, 2), repeat=6):
        E = {e:d for e,d in zip(edges, ds) if d != 14}
        ok = any(all(u & v for u,v in zip(ds, vals)) for vals in valid)
        assert ok == (graph(4, E) is not None)
        good += ok
    return dict(pairs=stats, graph_total=7**6, graph_yes=good)


def plants64():
    txt = book()
    words = [i for i in range(len(txt)-63) if i == 0 or txt[i-1] == 29]
    result = []
    for cid in IDS:
        c = cell(cid)
        M, table = masks(c), forward_table(c)
        heads = [[base.C0[p], 66, 5][:c.frame] for p in (0, 6)]
        for arm in 'SF':
            for dup in (False, True):
                r = rng('plants', cid, arm, dup)
                k = c.tape if arm == 'S' else r.choices(range(c.A), k=160)
                pi = r.sample(range(30), 30)
                first = 30 if dup else r.randrange(30)
                a, b = r.sample(words, 2)
                left = txt[a:a+64]
                right = left if dup else txt[b:b+64]
                xs = [left, right]
                # Two occurrences of left, one right, plus distractors. For
                # duplicates all 3 x 3 source offset choices must survive.
                pool = b'\x1d'.join([left, right, left, txt[b:b+160]])
                expected = 9 if dup else 2
                wires = [L.encode_wire(c, h, first, pi, k, x) for h,x in zip(heads, xs)]
                ys = [L.trace(c, z) for z in wires]
                for x,z in zip(xs, wires):
                    assert L.decode_forward(c, z, first, pi, k) == (list(x), None)
                report = run_cell(c, Source(pool), ys, wires, [0., 0.])
                assert min(report[arm][-1]['pairs']) >= expected
                # Join-only conflict. The same first two supplied letters
                # emit different t=1 glyphs under two independent alphabets.
                other = pi[:]
                i = left[0]
                j = next(j for j in range(30)
                         if c.Q[(pi[j]+k[1])%30][c.C[left[1]]] != ys[0][1])
                other[i], other[j] = other[j], other[i]
                neg = [ys[0], L.emit_y(c, first, other, k, left)]
                for y in neg:
                    w, _ = join(c, M, [left], [y], arm)
                    z = forward(c, table, [left], [y], arm)
                    for sol in (w, z):
                        physical(c, [left], [y], arm, sol)
                assert join(c, M, [left]*2, neg, arm) == (None, 'equal')
                assert forward(c, table, [left]*2, neg, arm) is None
                # W756 triple-opening construction, independently supplied
                # full-size shared-prefix panels beyond the source-pool test.
                panels = plants.texts(r, base.book('FI30'), c)
                pair = [panels[i][:64] for i in (0,6)]
                ypair = [L.emit_y(c, first, pi, k, x) for x in pair]
                w, _ = join(c, M, pair, ypair, arm)
                z = forward(c, table, pair, ypair, arm)
                for sol in (w,z):
                    physical(c, pair, ypair, arm, sol)
                result.append(dict(cid=cid, arm=arm, duplicate=dup, row30=first==30,
                                   through64=report[arm][-1]['pairs'], join_only_conflict=True,
                                   shared_prefix_generator=True))
    return result


if __name__ == '__main__':
    validate_deal()
    start = time.process_time()
    tiny_stats = tiny()
    print(tiny_stats, flush=True)
    pos = plants64()
    elapsed = time.process_time()-start
    print(len(pos), elapsed)
    save('controls', dict(tiny=tiny_stats, plants=pos, cpu=elapsed))
