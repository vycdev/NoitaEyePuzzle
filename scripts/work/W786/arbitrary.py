"""Look for ranks that cannot even have two pool mates, without specifying a book."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json
import signal
import time

import direct
import links
import model as m
from practice import plant, texts, exhaustive
from screen import Meter, timeout, packets


def build(ys, j, sig, n):
    """Collapse all observed rank pairs first. Store one representative of each pair."""
    C = links.Components(n)
    pairs = {}
    for t, p, a, b, c in m.events(ys, j):
        z, s = pairs.setdefault((b, c), (a, sig[t]))
        u = C.link(z, a, links.STEP[s, sig[t]], ())
        assert C.domain[u]
    return C, pairs


def compatible(C, pairs, n, x, y):
    """Test raw equations after requiring x,y equivalent in both H positions.
    Ignore tag totals and triple constraints. A negative is already conclusive."""
    D = links.Components(n)
    D.parent = C.parent.copy()
    D.transform = C.transform.copy()
    D.domain = C.domain.copy()
    D.size = C.size.copy()
    for b in range(n):
        for k, l in [((b, x), (b, y)), ((x, b), (y, b))]:
            if k in pairs and l in pairs:
                a, s = pairs[k]
                z, t = pairs[l]
                u = D.link(a, z, links.STEP[s, t], ())
                if not D.domain[u]:
                    return False
    # Substituting x for y can join diagonal and off-diagonal cells even
    # when neither intermediate cell was observed.
    square = [pairs[k] for k in product((x,y), repeat=2) if k in pairs]
    for (a, s), (z, t) in zip(square, square[1:]):
        u = D.link(a, z, links.STEP[s, t], ())
        if not D.domain[u]:
            return False
    return True


def graph(ys, j, sig, n):
    C, pairs = build(ys, j, sig, n)
    adj = [set() for _ in range(n)]
    for x, y in combinations(range(n), 2):
        if compatible(C, pairs, n, x, y):
            adj[x].add(y)
            adj[y].add(x)
    return adj


def recheck(ys, j, sig, n, r):
    """Independent literal H-table merge plus exact tag totals for every possible mate."""
    mates = set()
    for other in range(n):
        if other == r:
            continue
        H = defaultdict(set)
        for y in ys:
            for t in range(j+1, len(y)):
                a, b = y[t-j], y[t-j-1]
                key = (r if a == other else a, r if b == other else b)
                H[key].add((y[t], sig[t]))
        seen = {key: values for key, values in H.items() if len(values) > 1}
        if direct.balanced(seen, n-1, {'branches':0}) is not None:
            mates.add(other)
    return mates


def test(ys, j, sig, meters):
    adj = meters[0].call(graph, ys, j, sig, 82)
    dist = Counter(map(len, adj))
    r = min(range(82), key=lambda x:len(adj[x]))
    result = dict(edges=sum(map(len, adj))//2, degree=sorted(dist.items()), rank=r)
    second = meters[1].call(recheck, ys, j, sig, 82, r)
    assert second <= adj[r]
    result.update(rechecked_degree=len(second), excluded=len(adj[r])<2)
    return result


def controls():
    counts = Counter()
    for i in range(60):
        g = m.rng('anytiny', i)
        sig = [g.choice(direct.PERMS) for _ in range(10)]
        j = i%2+1
        xs = [[g.randrange(2) for _ in range(8)] for _ in range(3)]
        pool = g.sample([0,0,0,1,1,1], 6)
        ys, tags, d = plant(g, xs, j, sig, pool, False)
        adj = graph(ys, j, sig, 7)
        alt = [recheck(ys, j, sig, 7, r) for r in range(7)]
        assert all(b <= a for b, a in zip(alt, adj))
        for triple in combinations(range(1,6), 2):
            part = [int(x not in (0, *triple)) for x in range(6)]
            for choice in range(6):
                owners = part+[part[choice]]
                if exhaustive(ys, j, sig, part, 'group', choice):
                    assert all(b in alt[a] for a, b in combinations(range(7), 2) if owners[a] == owners[b])
                    counts['tiny_possible'] += 1
                counts['tiny'] += 1
    wires, decks = m.inputs()
    for lang, book in m.books().items():
        for i, (name, rule, j) in enumerate(product(decks, m.w.RULES, m.v.JS)):
            g = m.rng('anyfull', lang, i)
            pool = g.sample(list(range(27))*3, 81)
            sig = m.layout(0 if name=='D9' else 1+i%2, i//2%2, 0, 'WI'[i//4%2])[1]
            xs = texts(g, book, wires, m.w.start_of(rule))
            ys, tags, d = plant(g, xs, j, sig, pool, True)
            # Relabel all 82 ranks, including the duplicate.
            move = g.sample(range(82), 82)
            owners = [None]*82
            for r, x in enumerate(pool + [pool[d]]):
                owners[move[r]] = x
            yy = [[move[r] for r in y] for y in ys]
            C, pairs = build(yy, j, sig, 82)
            for x, y in combinations(range(82), 2):
                if owners[x] == owners[y]:
                    assert compatible(C, pairs, 82, x, y)
                    counts[lang+'/pairs'] += 1
            r = move[d]
            assert {x for x in range(82) if x != r and owners[x] == owners[r]} <= recheck(yy, j, sig, 82, r)
            counts[lang+'/packets'] += 1
    return counts


def main():
    before = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    meters = Meter(), Meter()
    data = dict(controls=controls(), tests={})
    print(data['controls'], flush=True)
    ref = json.loads((m.OUT/'screen.json').read_text())['packets']
    for name, wires, decks in packets(*m.inputs()):
        rows = {}
        cache = {}
        for stop, rule, mix, stride, j, direction in m.menus():
            if stride:
                continue
            bn = m.STOPS[stop][0]
            if (bn, rule) not in cache:
                cache[bn, rule] = m.read(decks[bn], wires, rule)
            ys = cache[bn, rule]
            if ys is None:
                continue
            pool, sig, _ = m.layout(stop, mix, stride, direction)
            if meters[0].call(links.solve, m.events(ys,j), sig, pool, 'balanced')[0] is None:
                continue
            key = '/'.join(map(str, (stop, rule[1], mix, j, direction)))
            rows[key] = test(ys, j, sig, meters)
        assert len(rows) == ref[name].get('balanced/yes', 0)
        data['tests'][name] = rows
        data.update(cpu=time.process_time()-before, solver_cpu=[x.cpu for x in meters])
        print(name, len(rows), sum(row['excluded'] for row in rows.values()), data['solver_cpu'], flush=True)
        (m.OUT/'arbitrary.json').write_text(json.dumps(data, indent=1)+'\n')


if __name__ == '__main__':
    main()
