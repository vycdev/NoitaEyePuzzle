"""Fixed-budget Noita copy-window fit and the step 1854 cycle statistic."""

from collections import defaultdict
import ctypes
from functools import cache
from itertools import permutations
from random import Random

import numpy as np

from ac1854_stat import exhaustive_cycle_count, signatures
from sc2042_runtime import N, WORK, seed

RESTARTS = 768
SWAPS = 40
OPT_SEED = seed("optimizer")


@cache
def fit_native():
    lib = ctypes.CDLL(str(WORK / "sc2042_fit.dylib"))
    fit = lib.sc2042_fit
    integer = ctypes.c_int
    vector = ctypes.POINTER(integer)
    fit.argtypes = [integer, integer, vector, ctypes.c_uint64, integer, integer, vector]
    fit.restype = integer
    return fit


def satisfied(arrow, pos):
    a, b, d, _ = arrow
    return (pos[b] - pos[a] - d) % len(pos) == 0


def fit(rows, n=N):
    assert 1 < n <= N and all(0 <= a < n and 0 <= b < n and d % n for a, b, d, _ in rows)
    raw = [item for a, b, d, _ in rows for item in (a, b, d % n)]
    output = (ctypes.c_int * n)()
    value = fit_native()(n, len(rows), (ctypes.c_int * len(raw))(*raw),
                         OPT_SEED, RESTARTS, SWAPS, output)
    pos = list(output)
    assert pos[0] == 0 and sorted(pos) == list(range(n))
    assert value == sum(satisfied(row, pos) for row in rows)
    return value, sorted(range(n), key=pos.__getitem__)


def cycle_graph(rows, n):
    carriers = defaultdict(set)
    offsets = {}
    for a, b, d, windows in rows:
        for w in windows:
            assert offsets.setdefault(w, d % n) == d % n
        carriers[a, b, d % n].update(windows)
    graph = [(g, h, min(ws), tuple(sorted(ws))) for (g, h, _), ws in sorted(carriers.items())]
    return graph, [offsets.get(w, 0) for w in range(max(offsets, default=-1) + 1)]


def cycle_count(rows, n=N):
    graph, offsets = cycle_graph(rows, n)
    terms, _ = signatures(graph, n)
    if len(terms) == 0:
        return [0, 0]
    lookup = np.array([0, *offsets, *(-d for d in offsets[::-1])])
    closes = lookup[terms[:, :4]].sum(axis=1) % n == 0
    return terms[closes, 4:].sum(axis=0).tolist()


def measure(rows):
    value, order = fit(rows)
    triangles, squares = cycle_count(rows)
    return dict(S=value, order=order, triangles=triangles, squares=squares,
                cycles=triangles + squares)


def toy_checks(batch):
    receipts = []
    for n in (5, 7):
        for noise in (0, 3, 8):
            for index in range(12):
                rng = Random(seed(f"toy/{batch}/{n}/{noise}/{index}"))
                truth = rng.sample(range(n), n)
                rows = [(a, b, (truth[b] - truth[a]) % n, [(truth[b] - truth[a]) % n - 1])
                        for a in range(n) for b in range(n) if a != b and rng.random() < .55]
                for _ in range(noise):
                    a, b = rng.sample(range(n), 2)
                    d = rng.randrange(1, n)
                    rows.append((a, b, d, [d - 1]))
                if noise:
                    rows.append((0, 0, 1, [0]))
                rows.sort()
                maximum = max(sum(deck[(deck.index(a) + d) % n] == b for a, b, d, _ in rows)
                              for deck in ((0,) + tail for tail in permutations(range(1, n))))
                fitted, order = fit(rows, n)
                graph, offsets = cycle_graph(rows, n)
                cycles = cycle_count(rows, n)
                assert (fitted, cycles) == (maximum, exhaustive_cycle_count(graph, offsets, n)), (
                    n, noise, index, fitted, maximum, cycles)
                receipts.append(dict(n=n, noise=noise, index=index, S=fitted, order=order, cycles=cycles))
    return receipts
