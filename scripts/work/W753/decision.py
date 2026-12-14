"""Existence only. No path, inferred key or plaintext is retained."""
from collections import Counter, defaultdict
from functools import lru_cache
import time

LIMIT = 2_000_000


class Cap(Exception):
    pass


class WordTest:
    """Precompute occurrence lists and maintain antichains of failed sets."""
    def __init__(self, rows, modulus=82):
        self.rows = rows
        self.n = modulus
        self.ends = tuple(map(len, rows))
        self.next = []
        for row in rows:
            tab = [[len(row)] * modulus]
            for i in reversed(range(len(row))):
                tab.append(tab[-1].copy())
                tab[-1][row[i]] = i
            self.next.append(tab[::-1])
        self.bits = [[1 << ((v - b) % modulus) for v in range(modulus)] for b in range(modulus)]

    def decide(self, size, maximum=32, minimum=1, ceiling=LIMIT, deadline=float("inf")):
        failed = defaultdict(list)
        counts = Counter(states=0, moves=0)
        by_depth = Counter()
        n = self.n
        assert 1 <= size <= n

        @lru_cache(maxsize=100000)
        def segment(i, pos, b):
            hit = self.next[i][pos][b]
            if not minimum <= hit - pos <= maximum:
                return None
            mask = 0
            for v in self.rows[i][pos:hit]:
                mask |= self.bits[b][v]
            return min(hit + 1, self.ends[i]), mask

        def visit(at, used, depth):
            if at == self.ends:
                return True
            bad = failed[at]
            for old in bad:
                if old & used == old:
                    counts["equal" if used == old else "superset"] += 1
                    return False
            if counts["states"] >= ceiling or time.process_time() >= deadline:
                raise Cap
            counts["states"] += 1
            by_depth[depth] += 1
            active = [i for i, p in enumerate(at) if p != self.ends[i]]
            for b in range(n):
                counts["moves"] += 1
                new = list(at)
                total = used
                for i in active:
                    step = segment(i, at[i], b)
                    if step is None:
                        counts["length"] += 1
                        break
                    new[i], mask = step
                    total |= mask
                    if total.bit_count() >= size:
                        counts["capacity"] += 1
                        break
                else:
                    if visit(tuple(new), total, depth+1):
                        return True
            bad[:] = [old for old in bad if used & old != used]
            bad.append(used)
            return False

        try:
            ok = visit((0,) * len(self.rows), 0, 0)
        except Cap:
            ok = None
        return dict(ok=ok, counts=dict(counts), expanded=dict(by_depth))


def characters(rows, size, maximum=32, minimum=1, modulus=82, space=0,
               ceiling=LIMIT, deadline=float("inf")):
    """Separate characterwise traversal with explicit X(space), no first-hit tables.

    Advance active panels one event each per round. Park a panel at a decoded
    space until the rest catch up. Use absolute code sets and exact memoization.
    """
    seen = set()
    states = 0

    def go(starts, letters):
        nonlocal states
        if not starts:
            return True
        node = (starts, letters)
        if node in seen:
            return False
        if states >= ceiling or time.process_time() >= deadline:
            raise Cap
        states += 1
        for shift in reversed(range(modulus)):
            new = set(letters)
            reading = list(starts)
            ready = []
            j = 0
            bad = False
            while reading:
                more = []
                for i, t in reading:
                    rank = (rows[i][t] - shift) % modulus
                    if rank == space:
                        if j < minimum:
                            bad = True
                            break
                        if t+1 < len(rows[i]):
                            ready.append((i, t+1))
                    else:
                        new.add(rank)
                        if j == maximum or len(new) > size-1:
                            bad = True
                            break
                        if t+1 < len(rows[i]):
                            more.append((i, t+1))
                if bad:
                    break
                j += 1
                reading = more
            if not bad and go(tuple(sorted(ready)), frozenset(new)):
                return True
        seen.add(node)
        return False

    try:
        ok = go(tuple((i, 0) for i in reversed(range(len(rows))) if rows[i]), frozenset())
    except Cap:
        ok = None
    return dict(ok=ok, states=states)
