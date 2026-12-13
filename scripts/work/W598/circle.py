"""Exact anonymous pair compatibility. Run with -B from the repository root."""
import hashlib
import itertools
import json
import math
import random
import sys
import time
from pathlib import Path

sys.path.append('scripts/work/W575')
from screen import eyes, LENS

names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
sizes = [n-1 for n in LENS]
out = Path('results/work/W598')


def code(xs):
    ids = {}
    return tuple(ids.setdefault(x, len(ids)) for x in xs)


def partitions(n, prefix=(), count=0):
    if n == len(prefix):
        yield prefix
    else:
        for i in range(count+1):
            yield from partitions(n, prefix+(i,), max(i+1, count))


def jump(n, d):
    return [(i+d) % n for i in range(n)]


def endpoints(packet):
    """Union on sign ends. Return classes and first duplicate, if any."""
    parent = {}
    def root(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for tape, route in packet:
        for a, j in zip(tape, route, strict=True):
            parent[root(2*a+1)] = root(2*tape[j])
    signs = sorted({a for tape, _ in packet for a in tape})
    ends = [root(x) for a in signs for x in (2*a, 2*a+1)]
    classes = code(ends)
    used = {}
    dup = None
    for a, pair in zip(signs, zip(classes[::2], classes[1::2])):
        if pair in used and dup is None:
            dup = [used[pair], a]
        used[pair] = a
    return classes, dup


def positions(packet):
    """Independent graph on individual letter sites, including cross-panel repeats."""
    graph, first = {}, {}
    for k, (tape, route) in enumerate(packet):
        for i, a in enumerate(tape):
            pair = ((k, i), (k, route[i]))
            for v, w in zip(first.setdefault(a, pair), pair):
                graph.setdefault(v, []).append(w)
                graph.setdefault(w, []).append(v)
    label = {}
    for source in graph:
        if source in label:
            continue
        stack = [source]
        while stack:
            v = stack.pop()
            if v not in label:
                label[v] = source
                stack.extend(graph[v])
    pairs = {a: tuple(label[v] for v in first[a]) for a in first}
    return code(v for a in sorted(first) for v in pairs[a]), len(set(pairs.values())) == len(first)


def check(packet):
    classes, dup = endpoints(packet)
    replay, legal = positions(packet)
    assert classes == replay and legal == (dup is None)
    return classes, dup


def crt(domains):
    """Prune all future domains against each chosen congruence."""
    def visit(rest, x, m):
        if not rest:
            yield x
            return
        n, vals = min(rest, key=lambda row: len(row[1]))
        if not vals:
            return
        g = math.gcd(m, n)
        for v in vals:
            assert (v-x) % g == 0
            k = ((v-x)//g * pow(m//g, -1, n//g)) % (n//g)
            tail = []
            for h, opts in rest:
                common = math.gcd(n, h)
                if h == n:
                    if v not in opts:
                        break
                else:
                    keep = [r for r in opts if (v-r) % common == 0]
                    if not keep:
                        break
                    tail.append((h, keep))
            else:
                yield from visit(tail, x+m*k, m*(n//g))
    yield from visit(domains, 0, 1)


def controls():
    small = positive = 0
    for n in range(1, 8):
        patterns = list(partitions(n))
        for d in range(n):
            route = jump(n, d)
            possible = {code(zip(x, x[d:]+x[:d])) for x in patterns}
            for tape in patterns:
                legal = check([(tape, route)])[1] is None
                assert legal == (tape in possible)
                small += 1
                positive += legal
    assert check([([0,x,1], [1,2,0]) for x in (2,3)])[1] == [2,3]
    assert all(check([([0,x,1], [1,2,0])])[1] is None for x in (2,3))
    tests = 0
    for ns in [(3,4,6), (2,2,4), (2,3,5)]:
        for masks in itertools.product(*(range(1<<n) for n in ns)):
            dom = [(n,[r for r in range(n) if mask>>r & 1]) for n,mask in zip(ns,masks)]
            assert sorted(crt(dom)) == [x for x in range(math.lcm(*ns))
                                        if all(x%n in rs for n,rs in dom)]
            tests += 1
    plants = []
    m = math.lcm(*sizes)
    for rep in range(1,25):
        rng = random.Random(int.from_bytes(hashlib.sha256(f'W598|legal|{rep}'.encode()).digest(),'big'))
        d = rng.randrange(m)
        while math.gcd(d,m) != 1:
            d = rng.randrange(m)
        packet = []
        for n in sizes:
            x = [rng.randrange(9) for _ in range(n)]
            route = jump(n,d)
            tape = [9*x[i]+x[j] for i,j in enumerate(route)]
            assert check([(tape,route)])[1] is None
            packet.append((tape,route))
        assert check(packet)[1] is None
        assert list(crt([(n,[d%n]) for n in sizes])) == [d]
        n = sizes[(rep-1)%9]
        bad = list(range(n))
        for i, a in enumerate([0,2,1,0,3,1]):
            bad[i*d%n] = n+a
        assert check([(bad,jump(n,d))])[1] is not None
        plants.append(d)
    return dict(tiny=small, legal=positive, crt=tests, shared_plants=plants,
                collisions=len(plants), shared_only_conflict=1)


def decide(tapes, allow):
    rows, domains = {}, []
    for name,tape in zip(names,tapes,strict=True):
        n = len(tape)
        passed, failed = [], {}
        for d in range(n):
            if allow(n,d):
                _, dup = check([(tape,jump(n,d))])
                if dup is None:
                    passed.append(d)
                else:
                    failed[d] = dup
        domains.append((n,passed))
        rows[name] = dict(n=n, passed=passed, collisions=failed)
        print(name,n,len(failed),passed)
    hits = {}
    for d in crt(domains):
        assert all(d%n in rs for n,rs in domains)
        packet = [(t,jump(len(t),d)) for t in tapes]
        classes, dup = check(packet)
        hits[d] = dict(shared_collision=dup, shared_classes=classes if dup is None else None)
        if len(hits)==1:
            hits[d]['local_classes'] = [check([p])[0] for p in packet]
    print('common',len(hits))
    return dict(period=math.lcm(*map(len,tapes)), panels=rows, common=hits)


if __name__ == '__main__':
    start = time.perf_counter()
    tests = controls()
    print(tests)
    result = decide(eyes(),lambda n,d: math.gcd(n,d)==1)
    result['controls'] = tests
    (out/'units.json').write_text(json.dumps(result,indent=1)+'\n')
    print(time.perf_counter()-start)
