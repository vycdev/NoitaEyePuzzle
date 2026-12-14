"""Common clocks of arbitrary order. A contradiction at a subset covers all extensions."""
from collections import Counter
from itertools import permutations
import time
import json
import signal

import model as m
from screen import Meter, packets, timeout

P = tuple(permutations(range(3)))


def closure(events, pool, d=None):
    """Online closure. For any class on either side, all neighbors of a particular
    edge color (clock) are equal. Merge adjacency lists when classes merge."""
    n = len(pool)
    k = n//3
    owners = (*pool, -1 if d is None else pool[d])
    index = list(range(n)) + [d]
    parent = list(range(n+k*k))
    adj = [{} for _ in parent]
    mask = [1 << x for x in pool] + [0]*(k*k)
    merges = 0

    def find(u):
        while u != parent[u]:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u

    for t, p, a, b, c in events:
        if d is None and (a == n or b == n or c == n):
            continue
        r = find(index[a])
        pair = find(n + k*owners[b]+owners[c])
        todo = []
        for u, v in ((r, pair), (pair, r)):
            old = adj[u].setdefault(t, v)
            if old != v:
                todo.append((old, v))
        while todo:
            u, v = map(find, todo.pop())
            if u == v:
                continue
            assert (u < n) == (v < n)
            if mask[u] & mask[v]:
                return (t*9+p, merges)
            if len(adj[u]) < len(adj[v]):
                u, v = v, u
            parent[v] = u
            mask[u] |= mask[v]
            merges += 1
            for clock, node in adj[v].items():
                other = adj[u].setdefault(clock, node)
                if node != other:
                    todo.append((node, other))
    return None, merges


def maps(ys, j, pool, d=None, late=0, stop=None):
    """Independent sweep. Each partial clock map must remain one-to-one.
    Represent classes by eager array substitution, with separate input and output maps."""
    n = len(pool)
    group = list(pool)
    if d is not None:
        group.append(pool[d])
    bytime = []
    ix = {}
    for t in range(late+j+1, max(map(len, ys))):
        points = set()
        for p, y in enumerate(ys):
            if t >= len(y) or (stop is not None and 9*t+p > stop):
                continue
            a, b, c = y[t], y[t-j], y[t-j-1]
            if d is None and n in (a, b, c):
                continue
            pair = group[c], group[b]
            points.add((a if a < n else d, ix.setdefault(pair, len(ix))))
        if len(points) > 1:
            bytime.append(points)
    tag = list(range(n))
    feature = list(range(len(ix)))
    families = [{x} for x in pool]
    while True:
        changed = False
        for points in reversed(bytime):
            fwd, back = {}, {}
            for rank, key in points:
                a, b = tag[rank], feature[key]
                i, k = fwd.setdefault(b, a), back.setdefault(a, b)
                if i != a:
                    if families[i] & families[a]:
                        return True
                    families[i].update(families[a])
                    tag = [i if x == a else x for x in tag]
                    changed = True
                    break  # discard temporary maps with stale labels
                if k != b:
                    feature = [k if x == b else x for x in feature]
                    changed = True
                    break
        if not changed:
            return False


def decide(ys, j, pool, late, meters):
    ev = m.events(ys, j, late)
    cases = [None]
    last = -1
    opened = []
    for d in cases:
        at, merges = meters[0].call(closure, ev, pool, d)
        other = meters[1].call(maps, ys, j, pool, d, late, at)
        assert other == (at is not None), (j, d, at, other)
        if at is None:
            if d is None:
                cases.extend(range(len(pool)))
            else:
                opened.append(d)
        else:
            last = max(at, last)
    return dict(last=last, common=len(cases)==1, open=len(opened))


def run(name, wires, decks, meters):
    cache = set()
    traces = {}
    cells = {}
    counts = Counter()
    for stop, rule, mix, stride, j, direction in m.menus():
        bn = m.STOPS[stop][0]
        if (bn, rule) not in traces:
            traces[bn, rule] = m.read(decks[bn], wires, rule)
        ys = traces[bn, rule]
        pool = m.layout(stop, mix, stride, direction)[0]
        ident = (bn, rule, pool, j)
        if ident in cache:
            continue
        cache.add(ident)
        for arm, late in [('full', 0), ('late', 25-m.w.start_of(rule))]:
            key = '/'.join(map(str, (arm, stop, rule[1], mix, stride, j)))
            if ys is None:
                counts[arm+'/barred'] += 1
                continue
            try:
                ans = decide(ys, j, pool, late, meters)
            except TimeoutError:
                counts[arm+'/unknown'] += 1
                continue
            status = 'open' if ans['open'] else 'common' if ans['common'] else 'split'
            counts[arm+'/'+status] += 1
            cells[key] = ans
    assert len(cache) == 360
    return dict(counts), cells


def main():
    signal.signal(signal.SIGPROF, timeout)
    meters = Meter(), Meter()
    start = time.process_time()
    stats = {}
    for name, wires, decks in packets(*m.inputs()):
        counts, cells = run(name, wires, decks, meters)
        stats[name] = counts
        print(name, counts, [x.cpu for x in meters], flush=True)
        if name == 'eyes':
            (m.OUT/'free_cells.json').write_text(json.dumps(cells, separators=(',',':'))+'\n')
        (m.OUT/'free.json').write_text(json.dumps(dict(packets=stats, solver_cpu=[x.cpu for x in meters],
                                                   cpu=time.process_time()-start), indent=1)+'\n')


if __name__ == '__main__':
    main()
