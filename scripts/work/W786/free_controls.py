"""Independent free-clock controls. Check the necessity of the implication proof."""
from itertools import product
from collections import Counter
import json
import time
import model as m
from free import P, closure, maps
from practice import plant, texts
import links
import direct


def enumerate_free(ys, j, pool, d):
    n = len(pool)
    own = (*pool, pool[d])
    k = n//3
    for table in product(range(3), repeat=k*k):
        for tags in product(P, repeat=k):
            T = [tags[x][pool[:r].count(x)] for r, x in enumerate(pool)]
            T.append(T[d])
            for t in range(j+1, max(map(len, ys))):
                pairs = [(table[k*own[y[t-j]]+own[y[t-j-1]]], T[y[t]]) for y in ys if t < len(y)]
                if not any(all(s[h] == a for h, a in pairs) for s in P):
                    break
            else:
                return True
    return False


def main():
    before = time.process_time()
    counts = Counter()
    for size in (1, 2):
        for i in range(120):
            g = m.rng('free-tiny', size, i)
            j = g.randint(1,2)
            pool = g.sample(list(range(size))*3, 3*size)
            ys = [[g.randrange(3*size+1) for _ in range(7)] for p in range(4)]
            if i%2:
                xs = [[g.randrange(size) for _ in range(7)] for p in range(4)]
                ys, _, _ = plant(g, xs, j, [g.choice(P) for _ in range(7)], pool, False)
            ev = m.events(ys, j)
            for d in range(3*size):
                sat = enumerate_free(ys, j, pool, d)
                at, _ = closure(ev, pool, d)
                assert maps(ys, j, pool, d, 0, at) == (at is not None)
                assert not sat or at is None
                if at is not None:
                    assert not maps(ys, j, pool, d, 0, at-1)
                counts[f'tiny/{size}/' + ('sat' if sat else 'proof' if at is not None else 'open')] += 1
    print(counts, flush=True)
    wires, decks = m.inputs()
    for lang, book in m.books().items():
        for i, (name, rule, j) in enumerate(product(decks, m.w.RULES, m.v.JS)):
            g = m.rng('free-full', lang, i)
            B, st = decks[name], m.w.start_of(rule)
            pool = m.layout(0 if name=='D9' else 1+i%2, (i//2)%2, (i//3)%2, 'W')[0]
            sig = [g.choice(P) for _ in range(160)]
            xs = texts(g, book, wires, st)
            ys, tags, d = plant(g, xs, j, sig, pool, True)
            assert m.read(B, [m.w.encode(B, y, rule, row[:st]) for row, y in zip(wires, ys)], rule) == ys
            m.check(ys, j, sig, pool, 'group', tags, d)
            for late in [0, 25-st]:
                ev = m.events(ys, j, late)
                for choice in [None, d]:
                    assert closure(ev, pool, choice)[0] is None
                    assert not maps(ys, j, pool, choice, late)
                counts[lang+'/true'] += 1
                # Check supplied-clock solvers at the cut as well.
                for mode in ('group', 'middle', 'balanced'):
                    dup = None if mode == 'balanced' else d
                    a = links.solve(ev, sig, pool, mode, dup)[0]
                    b = direct.solve(ys, j, sig, pool, mode, dup, late)[0]
                    for assignment in (a, b):
                        assert assignment is not None
                        m.check(ys, j, sig, pool, mode, assignment, dup, late)
    print(counts, time.process_time()-before, flush=True)
    (m.OUT/'free_controls.json').write_text(json.dumps(dict(counts=counts, cpu=time.process_time()-before),
                                                       indent=1)+'\n')


if __name__ == '__main__':
    main()
