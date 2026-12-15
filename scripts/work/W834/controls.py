"""Small truth tables, practice texts and late-cycle errors."""
import sys
from itertools import product
from time import monotonic
from graph import values, checked, bits
from model834 import Packet, base, cell, P, L, prepare, rng, Counter, save


def tiny():
    counts = {}
    square = [(0, 0), (0, 1), (1, 0), (1, 1)]
    for m in (4, 6):
        for graph, name in [(square, 'square'), ([(0, 0), (1, 1)], 'forest'),
                            (square+[(0, 2), (1, 2)], 'three')]:
            # Truth table includes all digits and both table entries, no anchoring.
            n = max(i for p, i in graph)+1
            allow = [[0]*m for e in graph]
            for k, point in enumerate(product(range(m), repeat=n+2)):
                for j, (p, i) in enumerate(graph):
                    allow[j][(point[p+n]+point[i]) % m] |= 1 << k
            masks = [[sum(col[x] for x in values(a)) for a in range(1 << m)]
                     for col in allow]
            poses = range(1 << m) if name == 'forest' or (m == 4 and name == 'square') else [1 << x for x in range(m)]
            r = rng('masks', m, name)
            tally = Counter()
            def test(row):
                good = -1
                for support, s in zip(masks, row):
                    good &= support[s]
                left = dict(zip(graph, row))
                right = {e: set(values(s)) for e, s in left.items()}
                z, _ = checked(m, left, right)
                assert z['status'] != 'cap' and (z['status'] == 'yes') == bool(good)
                tally[z['status']] += 1
                tally['split'] += int(max(z['splits']) > 0)
            for row in product(poses, repeat=len(graph)):
                test(row)
            if name == 'three':
                for i in range(2000):
                    test([r.randrange(1, 1 << m) for _ in graph])
            counts[str(m)+name] = tally
    # Pairwise differences all admit zero. The triple intersection is empty.
    left = {(0, i): a for i, a in enumerate([3, 6, 5])}
    left.update({(1, i): 1 for i in range(3)})
    right = {e: set(values(s)) for e, s in left.items()}
    assert checked(6, left, right)[0]['status'] == 'cycle'
    left = dict.fromkeys(square, 15)
    assert checked(4, left, dict.fromkeys(square, set(range(4))), cap=0)[0]['caps'] == [True, True]
    return counts


def plant(cid, variant='main'):
    c = cell(cid)
    r = rng(variant, cid)
    m, f = c.A, c.frame
    word = L.KEYS[(cid//2+cid//8) % 8]
    sign = (-1)**(cid//2)
    alpha, table = P.M.key(c, word)
    literal = variant == 'main' and cid % 2 == (cid//2) % 2
    if literal:
        first = m
        H = {(g, h): (table[g]+sign*table[h]) % m for g in c.B for h in c.B}
        digits = [ord(ch) % m for ch in word]
    else:
        first = r.randrange(m+1)
        H = {(g, h): r.randrange(m) for g in c.B for h in c.B}
        length = 5 if variant == 'corners' else 2+(cid//2) % 11
        digits = [r.randrange(m) for _ in range(length)]
    book = base.book(c.lang)
    js = []
    for length in P.lengths:
        n = length+1-f
        start = r.randrange(len(book)-n+1)
        js.append([alpha.index(ch) for ch in book[start:start+n]])
    for p0, i in ((0, 25), (6, 21)):
        for p in (p0+1, p0+2):
            js[p][:i-f] = js[p0][:i-f]
        for j, v in enumerate(r.sample(range(m), 3)):
            js[p0+j][i-f] = v
    if f == 1:
        for j in js[1:]:
            j[:2] = js[0][:2]
    wires = []
    for p, seq in enumerate(js):
        w = [base.C0[p], 66, 5][:f]
        g, h = c.first_prev(), None
        for t, j in enumerate(seq):
            a = first if not t else (H[g,h]+c.tape[t]+digits[t % len(digits)]) % m
            deck = list(c.B)
            deck.remove(g)
            h, g = g, deck[c.Q[a][c.C[j]]]
            w.append(g)
        wires.append(w)
    return Packet(c, wires), first, digits, H, (word, sign) if literal else None, [
        ''.join(alpha[j] for j in seq) for seq in js]


def practice():
    rows = []
    for cid in range(48):
        d, first, digits, H, lit, texts = plant(cid)
        L0, m = len(digits), d.c.A
        d.physical(first, digits, H, L0)
        if lit:
            assert d.literal(*lit) == texts
        assert d.split_ok and first in d.reset
        a, b = d.graph(L0)
        assert all((H[k]+digits[i]) % m in s for (k,i), s in b.items())
        counts = Counter(k for k,i in a)
        assert max(counts.values()) >= 2
        # A disconnected subgraph with two independent multi-visit stars when available.
        parts = []
        used = set()
        for k, n in counts.most_common():
            phases = [i for key, i in a if key == k and i not in used]
            if phases:
                take = phases[:min(2, L0//2)]
                used.update(take)
                parts.extend((k,i) for i in take)
                if len({x for x,y in parts}) == 2:
                    break
        assert len({x for x,y in parts}) == 2
        assert checked(m, {e:a[e] for e in parts}, {e:b[e] for e in parts})[0]['status'] == 'yes'
        tests = [d.solve(L0, digits), d.solve(L0), d.solve(None)]
        assert all(z['status'] == 'yes' for z in tests)
        rows.append(dict(cid=cid, literal=lit, first=first, length=L0, multi=sum(n>1 for n in counts.values()),
                         most=max(counts.values()), tests=tests))
    return rows


def corners(cid):
    """Adapt W816 cycles.py to a pair by phase square, joined by actual printed paths."""
    d, reset, digits, H, _, _ = plant(cid, 'corners')
    c, wires = d.c, d.wires
    f, m = c.frame, c.A
    r = rng('last', cid)
    old = {key for _, _, key, _ in d.raw}
    def outputs(g, h, t):
        return d.lists[g][(H[g,h]+c.tape[t]+digits[t % 5]) % m]
    def support(g, t, z):
        return {(a-c.tape[t]) % m for a in range(m) if z in d.lists[g][a]}
    def bridge(w, g, h):
        t = len(w)-f
        for a in outputs(w[-1], w[-2], t):
            for b in outputs(a, w[-1], t+1):
                if h in outputs(b, a, t+2) and g in outputs(h, b, t+3):
                    return [a, b, h, g]
    b = (len(wires[3])-1-f) % 5
    a = (b+2) % 5
    for attempt in range(1, 501):
        x, y, u, v = r.sample(range(83), 4)
        if (x,y) in old or (u,v) in old:
            continue
        keys = [((x,y),a), ((x,y),b), ((u,v),a), ((u,v),b)]
        pos = [w[:] for w in wires]
        for p, ((g,h), phase) in enumerate(keys):
            n = len(pos[p])
            end = n-1 - ((n-f-1-phase) % 5)
            w = pos[p][:end+1-(20 if p != 3 else 5)]
            possible = set(range(m))
            while len(w) <= end:
                step = bridge(w, g, h)
                if step is None:
                    break
                w.extend(step)
                t = len(w)-f
                z = min(outputs(g,h,t), key=lambda card:len(possible & support(g,t,card)))
                possible &= support(g,t,z)
                w.append(z)
            if len(w) != end+1 or (p < 3 and len(possible) != 1):
                break
            while len(w) < n:
                w.append(r.choice(outputs(w[-1],w[-2],len(w)-f)))
            pos[p] = w
        else:
            if sum(w[i-2:i] == [v,u] and (i-f) % 5 == b for w in pos
                   for i in range(f+2,len(w))) != 1:
                continue
            t = len(pos[3])-1-f
            candidates = [z for z in c.B if z != u and z not in outputs(u,v,t) and support(u,t,z)]
            if not candidates:
                continue
            bad = [w[:] for w in pos]
            bad[3][-1] = r.choice(candidates)
            report = dict(cid=cid, corners=keys, attempts=attempt)
            for label, stream in [('good',pos), ('bad',bad)]:
                q = Packet(c, stream)
                left, right = q.graph(5)
                assert q.split_ok and reset in q.reset and all(left.values())
                sets = [sorted(right[k]) for k in keys]
                assert [len(z) for z in sets[:3]] == [1,1,1]
                target = (sets[1][0]+sets[2][0]-sets[0][0]) % m
                assert (target in sets[3]) == (label == 'good')
                if label == 'good':
                    q.physical(reset, digits, H, 5)
                else:
                    report.update(required=target, sets=sets)
                report[label] = q.solve(5)
                assert report[label]['status'] == ('yes' if label == 'good' else 'cycle')
            return report
    raise AssertionError(cid)


if __name__ == '__main__':
    start = monotonic()
    prepare()
    name = sys.argv[1]
    result = [corners(i) for i in range(48)] if name == 'corners' else globals()[name]()
    elapsed = monotonic()-start
    save(name, dict(wall=elapsed, rows=result))
    print(name, elapsed, result if name == 'tiny' else result[0])
