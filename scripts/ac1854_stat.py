"""Score offset-labelled edges without reading Eye source text or fitting a decoder."""

from collections import Counter, defaultdict
import ctypes
from functools import cache
from itertools import permutations
import os
from pathlib import Path
from random import Random
import subprocess

import numpy as np

from ac1854_setup import N, ROOT, WORK, seed, tick

NATIVE = Path("scripts/ac1854_native.cpp")
LIBRARY = WORK / "ac1854_scores.dylib"
RESTARTS = 32
SWAPS = 16
PERMUTATIONS = 9999
POTENTIAL_SEED = seed("potential-forest")
PERMUTATION_SEED = seed("window-permutations")


@cache
def native():
    env = dict(os.environ, TMPDIR=str(WORK.resolve()), XDG_CACHE_HOME=str(WORK.resolve()))
    subprocess.run(["clang++", "-O3", "-std=c++17", "-dynamiclib", str(NATIVE),
                    "-o", str(LIBRARY)], cwd=ROOT, env=env, check=True, timeout=60)
    lib = ctypes.CDLL(str(LIBRARY.resolve()))
    array = np.ctypeslib.ndpointer(np.int32, flags="C_CONTIGUOUS")
    num = ctypes.c_int
    lib.ac1854_potential.argtypes = [num, num, array, array, ctypes.c_uint64, num, num, array]
    lib.ac1854_potential.restype = num
    lib.ac1854_cycle_counts.argtypes = [num, num, array, num, num, array, array]
    lib.ac1854_cycle_counts.restype = None
    return lib


def graph(packet, windows, depth=None, omitted=None):
    """Dedup (g,h,delta) only once, retaining the full set of carrier windows."""
    carriers = defaultdict(set)
    for row in windows:
        w, i, j, s, t, size, delta = (row[k] for k in ("id", "i", "j", "s", "t", "n", "delta"))
        assert t - s == delta
        if w == omitted or not delta % N:
            continue
        for k in range(size):
            if depth is None or max(s + k, t + k) < depth:
                carriers[packet[i][s + k], packet[j][t + k], delta % N].add(w)
    # A fixed representative keeps the topology and multiplicity identical
    # when the 18 window offsets are reassigned. Additional carriers remain
    # available for the provenance and leave-one-out analyses.
    return [(g, h, min(ids), tuple(sorted(ids))) for (g, h, _), ids in sorted(carriers.items())]


def edge_array(edges):
    return np.array([row[:3] for row in edges], dtype=np.int32).reshape((-1, 3))


def potential(edges, offsets, n=N):
    raw = edge_array(edges)
    offsets = np.array(offsets, dtype=np.int32) % n
    assert np.all(offsets != 0)
    result = np.empty(n, dtype=np.int32)
    score = native().ac1854_potential(n, len(edges), raw, offsets, POTENTIAL_SEED,
                                      RESTARTS, SWAPS, result)
    points = result.tolist()
    assert sorted(points) == list(range(n)) and points[0] == 0
    assert count_edges(edges, offsets, points) == score
    return score, points


def count_edges(edges, offsets, pos):
    n = len(pos)
    return sum(int((pos[h] - pos[g] - offsets[w]) % n == 0) for g, h, w, *_ in edges)


def signatures(edges, n=N, *, provenance=False):
    """Enumerate each simple undirected triangle/square only once."""
    adj = [{} for _ in range(n)]
    for g, h, w, *support in edges:
        if g == h:
            continue
        ids = support[0] if support else (w,)
        adj[g].setdefault(h, []).append((w + 1, ids))
        adj[h].setdefault(g, []).append((-w - 1, ids))
    counts = Counter()
    instances = []

    def collect(path, lists):
        if path[1] >= path[-1]:
            return
        if len(lists) == 3:
            combinations = ((a, b, c) for a in lists[0] for b in lists[1] for c in lists[2])
        else:
            combinations = ((a, b, c, d) for a in lists[0] for b in lists[1]
                            for c in lists[2] for d in lists[3])
        for choice in combinations:
            terms = tuple(e[0] for e in choice)
            if len({abs(i) for i in terms}) < 2:
                continue
            counts[len(path), min(tuple(sorted(terms)), tuple(sorted(-i for i in terms)))] += 1
            if provenance:
                instances.append((tuple(path), terms, tuple(e[1] for e in choice)))

    for a in range(n):
        for b, ab in adj[a].items():
            if b <= a:
                continue
            for c, bc in adj[b].items():
                if c <= a:
                    continue
                if a in adj[c]:
                    collect((a, b, c), (ab, bc, adj[c][a]))
                for d, cd in adj[c].items():
                    if d <= a or d == b or a not in adj[d]:
                        continue
                    collect((a, b, c, d), (ab, bc, cd, adj[d][a]))
    rows = []
    for (size, terms), count in sorted(counts.items()):
        rows.append((*terms, *([0] * (4 - size)), count if size == 3 else 0,
                     count if size == 4 else 0))
    return np.array(rows, dtype=np.int32).reshape((-1, 6)), instances


def cycle_scores(cycles, offsets, n=N):
    offsets = np.array(offsets, dtype=np.int32, order="C") % n
    assert offsets.ndim == 2 and 0 < offsets.shape[1] <= N
    out = np.zeros((len(offsets), 2), dtype=np.int32)
    native().ac1854_cycle_counts(n, len(cycles), cycles, offsets.shape[1], len(offsets), offsets, out)
    return out


def permutations_of_offsets(offsets):
    rng = Random(PERMUTATION_SEED)
    for _ in range(PERMUTATIONS):
        draw = list(offsets)
        rng.shuffle(draw)
        yield draw


def permutation_reference(edges, offsets, primary):
    draws = list(permutations_of_offsets(offsets))
    if primary == "cycles":
        cycles, _ = signatures(edges)
        return cycle_scores(cycles, draws).sum(axis=1).tolist()
    scores = []
    for draw in draws:
        tick(reserve=30)
        scores.append(potential(edges, draw)[0])
    return scores


def exhaustive_cycle_count(edges, offsets, n):
    """Independent ordered path scan, dividing out rotations and reversals."""
    totals = []
    for size in (3, 4):
        raw = 0
        for path in permutations(range(n), size):
            walks = [(0, frozenset())]
            for u, v in zip(path, path[1:] + path[:1], strict=True):
                following = []
                for g, h, w, *_ in edges:
                    sign = int((u, v) == (g, h)) - int((u, v) == (h, g))
                    if sign:
                        following.extend((score + sign * offsets[w], owners | {w})
                                         for score, owners in walks)
                walks = following
                if not walks:
                    break
            raw += sum(total % n == 0 and len(owners) > 1 for total, owners in walks)
        assert raw % (2 * size) == 0
        totals.append(raw // (2 * size))
    return totals


def toy_controls():
    receipts = []
    for n in (5, 7):
        for noise in (0, 3, 8):
            for i in range(12):
                rng = Random(seed(f"toy/{n}/{noise}/{i}"))
                offsets = list(range(1, n))
                truth = rng.sample(range(n), n)
                edges = {(g, h, (truth[h] - truth[g]) % n - 1)
                         for g in range(n) for h in range(n) if g != h and rng.random() < .55}
                for _ in range(noise):
                    g, h = rng.sample(range(n), 2)
                    edges.add((g, h, ((truth[h] - truth[g]) % n + rng.randrange(n - 2)) % (n - 1)))
                if noise:
                    edges.add((0, 0, 0))
                edges = sorted(edges)
                exact = max(count_edges(edges, offsets, (0,) + other)
                            for other in permutations(range(1, n)))
                score, points = potential(edges, offsets, n)
                assert score == exact, (n, noise, i, score, exact)
                cycles, _ = signatures(edges, n)
                shuffled = offsets.copy()
                rng.shuffle(shuffled)
                draws = [offsets, shuffled]
                counts = cycle_scores(cycles, draws, n).tolist()
                assert counts == [exhaustive_cycle_count(edges, draw, n) for draw in draws]
                receipts.append(dict(n=n, noise_draws=noise, trial=i, edges=len(edges),
                                     planted=count_edges(edges, offsets, truth), optimum=exact,
                                     witnessed=score, witness=points, cycles=counts))
    return receipts
