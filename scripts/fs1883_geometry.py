"""Window geometry and the frozen detector for the Noita puzzle."""

from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
import ctypes
import subprocess

LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
EDGE = 9
WORK = Path("generated/fieldshift_1883")
OUT = Path("results/fieldshift_1883_20261127")


def forks(rows):
    return [(i, j, next((k for k, (a, b) in enumerate(zip(rows[i], rows[j]))
                        if a != b), min(len(rows[i]), len(rows[j]))))
            for i, j in combinations(range(len(rows)), 2)]


def scan(rows):
    """Independent exhaustive diagonal replay of the historical scope."""
    cuts = [0] * len(rows)
    for _, j, depth in forks(rows):
        cuts[j] = max(cuts[j], depth)
    hits = []
    for i, j in combinations(range(len(rows)), 2):
        left, right = rows[i], rows[j]
        for delta in range(cuts[j] - len(left) + 24, len(right) - cuts[i] - 23):
            lo, hi = max(cuts[i], cuts[j] - delta), min(len(left), len(right) - delta)
            # For each left edge grow the unique maximal compatible right edge.
            for s in range(lo, hi - 23):
                forward, inverse = {}, {}
                literal = 0
                end = s
                while end < hi:
                    a, b = left[end], right[end + delta]
                    if forward.get(a, b) != b or inverse.get(b, a) != a:
                        break
                    forward[a], inverse[b] = b, a
                    literal += a == b
                    end += 1
                width = end - s
                if width < 24 or width - len(forward) < 3 or 4 * literal > width:
                    continue
                if s > lo:
                    a, b = left[s - 1], right[s + delta - 1]
                    if forward.get(a, b) == b and inverse.get(b, a) == a:
                        continue
                hits.append((i, s, j, s + delta, width))
    return sorted(hits)


def trim(windows):
    return [(i, s + EDGE, j, t + EDGE, width - 2 * EDGE)
            for i, s, j, t, width in windows if width > 2 * EDGE]


class Hit(ctypes.Structure):
    _fields_ = [(name, ctypes.c_int) for name in
                ("i", "j", "s", "t", "u", "v", "d", "n", "rich", "literal")]
    _fields_.append(("mapping", ctypes.c_int * 83))


class Detector:
    """Use the archived step 1761 detector on control packets only."""

    def __init__(self):
        target = WORK / "detector.dylib"
        subprocess.run(["clang++", "-std=c++17", "-O3", "-dynamiclib",
                        "scripts/eg1279_detect.cpp", "-o", str(target)], check=True, timeout=60)
        self.library = ctypes.CDLL(str(target.resolve()))
        self.discover = self.library.discover
        self.discover.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.POINTER(Hit), ctypes.c_int]
        self.discover.restype = ctypes.c_int

    def __call__(self, rows):
        assert tuple(map(len, rows)) == LENGTHS
        values = (ctypes.c_int * sum(LENGTHS))(*(g for row in rows for g in row))
        hits = (Hit * 4096)()
        count = self.discover(values, hits, len(hits))
        assert 0 <= count <= len(hits)
        return sorted((h.i, h.s, h.j, h.u, h.n) for h in hits[:count])


def order(windows):
    """Strict order of window starts, with ties allowed only on both sides."""
    groups = defaultdict(list)
    for i, s, j, t, _ in windows:
        groups[i, j].append((s, t))
    decisions = {}
    for key, starts in sorted(groups.items()):
        if len(starts) > 1:
            decisions[key] = all((a > c) - (a < c) == (b > d) - (b < d)
                                 for (a, b), (c, d) in combinations(starts, 2))
    return sum(decisions.values()), len(decisions), decisions


def overlap(a, n, b, m):
    return max(a, b) < min(a + n, b + m)


def triangles(windows):
    """A triangle is eligible when its incident spans intersect in each row.

    Group redundant window triples by message triple and oriented offset
    triple. This gives a chain of overlapping windows one vote per alignment.
    """
    groups = defaultdict(list)
    for k, (i, s, j, t, width) in enumerate(windows):
        groups[i, j].append((k, s, t, width))
    votes = {}
    for i, j, k in combinations(sorted({w[0] for w in windows} | {w[2] for w in windows}), 3):
        for a, b, c in product(groups[i, j], groups[j, k], groups[i, k]):
            ia, s, t, n = a
            ib, u, v, m = b
            ic, x, y, p = c
            if overlap(s, n, x, p) and overlap(t, n, u, m) and overlap(v, m, y, p):
                shifts = t - s, v - u, y - x
                votes.setdefault((i, j, k, *shifts), []).append((ia, ib, ic))
    return sum(a + b == c for _, _, _, a, b, c in votes), len(votes), votes
