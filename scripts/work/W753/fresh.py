"""Follow-up 1. Independent charts by word ordinal, exact boundary probes."""
from collections import Counter
import itertools as it
import random
import time

from decision import Cap, LIMIT
import frames as F


class First:
    def __init__(self, rows, n=82):
        self.rows = rows
        self.n = n
        self.ends = tuple(map(len, rows))
        self.info = []
        for row in rows:
            tables = []
            for t in range(len(row)):
                # For an absent space the entire suffix is mandatory.
                hits, mask = {}, 0
                for j in range(t, len(row)):
                    v = row[j]
                    if v not in hits:
                        hits[v] = (j-t, j+1, mask)
                        mask |= 1 << v
                nohit = (len(row)-t, len(row), mask)
                tables.append([hits.get(x, nohit) for x in range(n)])
            self.info.append(tables)

    def visit(self, a, lo, hi, cap, deadline):
        dead = set()
        states = 0

        def walk(at):
            nonlocal states
            if at == self.ends:
                return True
            if at in dead:
                return False
            if states >= cap or (states % 128 == 0 and time.process_time() >= deadline):
                raise Cap
            states += 1
            active = [(i, self.info[i][t]) for i, t in enumerate(at) if t != self.ends[i]]
            for b in range(self.n):
                after = list(at)
                mask = 0
                for i, table in active:
                    length, after[i], prefix = table[b]
                    if length < lo or length > hi:
                        break
                    mask |= prefix
                    if mask.bit_count() >= a:
                        break
                else:
                    if walk(tuple(after)):
                        return True
            dead.add(at)
            return False

        try:
            ok = walk((0,)*len(self.rows))
        except Cap:
            ok = None
        return ok, states


def scan(rows, n, a, lo, hi, cap, deadline):
    """DFS by remaining suffix, visiting alternate space values in reverse order."""
    frontier = [tuple(rows)]
    expanded = set()
    while frontier:
        active = frontier.pop()
        if not active:
            return True, len(expanded)
        if active in expanded:
            continue
        if len(expanded) >= cap or time.process_time() >= deadline:
            return None, len(expanded)
        expanded.add(active)
        for space in range(n):
            seen, more = set(), []
            for row in active:
                for j, v in enumerate(row):
                    if v == space:
                        if j < lo:
                            break
                        if j+1 < len(row):
                            more.append(row[j+1:])
                        break
                    seen.add(v)
                    if j >= hi or len(seen) == a:
                        break
                else:
                    continue
                if v != space or j < lo:
                    break
            else:
                # Duplicate suffixes impose identical future obligations.
                frontier.append(tuple(sorted(set(more), key=lambda s: (-len(s), s))))
    return False, len(expanded)


def threshold(rows, variant, deadline):
    first = First(rows)
    h = max(map(len, rows))
    upper = h if variant == "length" else 82
    bottom = 0
    best = upper+1
    probes = []
    remaining = [LIMIT, LIMIT]

    def probe(x):
        nonlocal bottom, best
        a, hi = (82, x) if variant == "length" else (x, h)
        lo = int(variant != "empty")
        ok, count = first.visit(a, lo, hi, remaining[0], deadline)
        ok2, check = scan(rows, 82, a, lo, hi, remaining[1], deadline)
        remaining[0] -= count
        remaining[1] -= check
        probes.append([x, ok, count, ok2, check])
        if ok is None or ok2 is None:
            raise Cap
        assert ok == ok2
        if ok:
            best = min(best, x)
        else:
            bottom = max(bottom, x)

    try:
        probe(32 if variant == "length" else 37)
        while best > bottom+1:
            probe((best+bottom)//2)
    except Cap:
        pass
    return dict(lb=bottom+1, ub=best, probes=probes)


def controls():
    n = 3
    tests = Counter()
    for a in (2, 3):
        for lo, hi in [(0, 3), (1, 1), (1, 3)]:
            # Enumerate texts first. For each ordinal independently assign
            # every possible injection and take the Cartesian product.
            allowed = set()
            for u, v in it.product(it.product(range(a), repeat=3), it.product(range(a), repeat=2)):
                indices = {}
                for i, text in enumerate((u, v)):
                    ordinal = length = 0
                    for t, ch in enumerate(text):
                        indices.setdefault(ordinal, []).append((i,t,ch))
                        if ch == 0:
                            if length < lo:
                                break
                            ordinal += 1
                            length = 0
                        else:
                            length += 1
                            if length > hi:
                                break
                    else:
                        continue
                    break
                else:
                    for charts in it.product(it.permutations(range(n), a), repeat=len(indices)):
                        packet = [bytearray(3), bytearray(2)]
                        for w, events in indices.items():
                            for i, j, x in events:
                                packet[i][j] = charts[w][x]
                        allowed.add(tuple(map(bytes, packet)))
            for packet in it.product(map(bytes, it.product(range(n), repeat=3)),
                                     map(bytes, it.product(range(n), repeat=2))):
                exp = packet in allowed
                assert First(packet, n).visit(a, lo, hi, LIMIT, 1e9)[0] == exp
                assert scan(packet, n, a, lo, hi, LIMIT, 1e9)[0] == exp
                tests["tiny_yes" if exp else "tiny_no"] += 1
    rng = random.Random(753)
    for lang, path in enumerate(F.BOOKS):
        alphabet = F.K.ALPHA[lang]
        book = F.K.normalize_text(path.read_text(), alphabet)
        for _ in range(24):
            charts = [dict(zip(alphabet, rng.sample(range(82),len(alphabet)))) for j in range(80)]
            rows = []
            for i in range(9):
                k = book.index(" ",rng.randrange(len(book)-180))+1
                text = book[k:k+rng.randrange(75,135)]
                assert max(map(len,text.split())) <= 32
                rows.append(bytes(charts[text[:t].count(" ")][ch] for t,ch in enumerate(text)))
            a = len(alphabet)
            assert First(rows).visit(a, 1, 32, LIMIT, 1e9)[0]
            assert scan(rows, 82, a, 1, 32, LIMIT, 1e9)[0]
            tests["plants"] += 1
    return tests


if __name__ == "__main__":
    start = time.process_time()
    checks = controls()
    print(checks, flush=True)
    wires = F.eyes()
    out = {}
    for frame in F.frames(max(map(len, wires))-1):
        packet = F.unmask(frame, wires)
        item = {variant: threshold(packet, variant, start+1500)
                for variant in ["length", "nonempty", "empty"]}
        out[frame[0]] = item
        print(frame[0], [(v["lb"],v["ub"]) for v in item.values()],
              round(time.process_time()-start, 3), flush=True)
        if time.process_time() >= start+1500:
            break
    F.save("fresh.json", dict(tests=checks, answers=out, cpu_s=time.process_time()-start))
