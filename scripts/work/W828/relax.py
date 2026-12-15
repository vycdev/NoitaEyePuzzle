"""L, G, F. A uses cached row edges, B builds a map by scanning prefixes."""
from collections import Counter
import itertools as it
import time
from functools import lru_cache
import model as m
from practice import sample_packets


def first(rows, n, lo, hi):
    @lru_cache(maxsize=40000)
    def edge(i, p, b):
        row = rows[i]
        t = row.find(bytes([b]), p)
        if t < 0:
            t = len(row)
        if not lo <= t-p <= hi:
            return None
        mask = 0
        for z in row[p:t]:
            mask |= 1 << ((z-b) % n)
        return t+1, (sum(row[p:t])-b*(t-p)) % n, mask
    return edge


def ends(rows, n, lo, hi):
    @lru_cache(maxsize=5000)
    def scan(i, p):
        row = rows[i]
        prefix = []
        table = {}
        for j in range(p, min(len(row), p+hi+1)):
            x = row[j]
            if j-p >= lo and x not in prefix:
                delta = [(u-x) % n for u in prefix]
                table[x] = (j+1, sum(delta) % n, frozenset(delta))
            prefix.append(x)
        if lo <= len(row)-p <= hi:
            for x in set(range(n))-set(prefix):
                delta = [(u-x) % n for u in prefix]
                table[x] = (len(row)+1, sum(delta) % n, frozenset(delta))
        return table
    return scan


def search_a(rows, n, edge, a, cap, fresh, deadline):
    branches = deepest = 0

    def go(at, used, w):
        nonlocal branches, deepest
        if not at:
            return True
        deepest = max(deepest, w)
        if time.process_time() >= deadline:
            raise m.Cap
        for d in range(n):
            if branches >= m.LIMIT:
                raise m.Cap
            branches += 1
            new = []
            support = 0 if fresh else used
            for i, t, prev in at:
                q = edge(i, t, (d+a*prev) % n)
                if q is None:
                    break
                j, h, mask = q
                support |= mask
                if support.bit_count() > cap:
                    break
                if j < len(rows[i]):
                    new.append((i, j, h))
            else:
                if go(new, support, w+1):
                    return True
        return False

    try:
        ok = go([(i, 0, 0) for i in range(len(rows))], 0, 0)
    except m.Cap:
        ok = None
    return ok, branches, deepest


def search_b(rows, n, scan, a, cap, fresh, deadline):
    branches = deepest = 0
    stack = [(0, {i:(0, 0) for i in range(len(rows))}, frozenset())]
    while stack:
        depth, state, old = stack.pop()
        if not state:
            return True, branches, deepest
        if branches+n > m.LIMIT or time.process_time() >= deadline:
            return None, branches, deepest
        deepest = max(deepest, depth)
        branches += n
        candidates = set(range(n))
        transitions = []
        for i, (p, h) in state.items():
            table = scan(i, p)
            choices = {(b-h*a) % n:q for b, q in table.items() if len(q[2] | old) <= cap}
            candidates.intersection_update(choices)
            if not candidates:
                break
            transitions.append((i, choices))
        for d in sorted(candidates, reverse=True):
            support = old.union(*(opts[d][2] for i, opts in transitions))
            if len(support) <= cap:
                new = {i:opts[d][:2] for i, opts in transitions if opts[d][0] < len(rows[i])}
                stack.append((depth+1, new, frozenset() if fresh else support))
    return False, branches, deepest


def decision(rows, n, lo, hi, cap, fresh, aa, deadline, times):
    outputs = []
    for r, (func, make) in enumerate(((search_a, first), (search_b, ends))):
        t = time.process_time()
        inp = make(rows, n, lo, hi)
        outputs.append([func(rows, n, inp, a, cap, fresh, deadline) for a in aa])
        times[r] += time.process_time()-t
    checks = []
    for p, q in zip(*outputs):
        if p[0] is not None and q[0] is not None:
            assert p[0] == q[0]
            if p[0] is False:
                assert p == q
        checks.append([p[0], q[0], p[1], q[1], p[2], q[2]])
    return checks


def controls():
    t = time.process_time()
    times = [0, 0]
    c = Counter()
    # Enumerate literal forward packets on a ternary alphabet. A singleton
    # nonspace code can be fixed or chosen afresh at each word.
    n = 3
    for fresh, lo, cap in [(True, 0, 1), (False, 0, 1), (False, 1, 2)]:
        def words():
            for word in it.product(range(cap+1), repeat=3):
                if lo and (not word[0] or word[1:] == (0, 0)):
                    continue
                yield word
        for a in range(n):
            good = set()
            for pair in it.product(words(), repeat=2):
                count = max(1+w[:-1].count(0) for w in pair)
                charts = [(0,)+s for s in it.permutations(range(1, n), cap)]
                for seq in it.product(charts, repeat=count if fresh else 1):
                    for key in it.product(range(n), repeat=count):
                        def encode(word):
                            h = run = i = 0
                            out = []
                            for ch in word:
                                v = seq[i % len(seq)][ch]
                                out.append((v+key[i]+a*h) % n)
                                run += v
                                if not ch:
                                    h, run, i = run, 0, i+1
                            return bytes(out)
                        good.add(tuple(map(encode, pair)))
            for packet in it.product(map(bytes, it.product(range(n), repeat=3)), repeat=2):
                z, = decision(packet, n, lo, 3, cap, fresh, [a], t+600, times)
                assert z[:2] == [packet in good]*2
                c["tiny_yes" if packet in good else "tiny_no"] += 1
    for frame, texts, code, digits, a, lang in sample_packets():
        for label, lo, hi, cap, fresh in laws:
            ts = texts if lo else ["  "+"A"*34+" "+s for s in texts]
            rows = [m.encode(s, code, digits, a) for s in ts]
            z, = decision(rows, 82, lo, hi, cap, fresh, [a], t+600, times)
            assert z[:2] == [True, True], z
            c[label] += 1
    c["cpu"] = time.process_time()-t
    return c


laws = [("L", 1, 32, 81, False), ("G", 0, 999, 36, False), ("F", 0, 999, 36, True)]


def main():
    c = controls()
    print(c, flush=True)
    t = time.process_time()
    _, packets = m.inputs()
    for label, lo, hi, cap, fresh in laws:
        results = {}
        times = [0, 0]
        for name, (_, rows) in packets.items():
            results[name] = decision(rows, 82, lo, hi, cap, fresh, range(82), t+1400, times)
        flat = [v for group in results.values() for v in group]
        print(label, times, Counter((v[0], v[1]) for v in flat), Counter(v[4] for v in flat),
              sum(v[2] for v in flat), max(v[2] for v in flat), flush=True)
        m.save(label+".json", dict(practice=c, times=times, cells=results))


if __name__ == "__main__":
    main()
