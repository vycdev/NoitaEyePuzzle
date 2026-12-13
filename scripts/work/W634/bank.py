"""Simple edge coloring certificates. No dependence on source-letter identities."""
from collections import Counter
import hashlib
import random

SIZES = (26, 27, 29, 30)
LENS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def rng(arm, rep):
    key = f'W634|{arm}|{rep}'.encode()
    return random.Random(int.from_bytes(hashlib.sha256(key).digest(), 'big'))


def graph(packet, trim):
    counts = Counter(tuple(sorted(pair)) for b in packet
                     for pair in zip(b[trim:], b[trim+1:]))
    assert all(x < y for x, y in counts)
    return counts


def degrees(edges, n=83):
    d = [0]*n
    for a, b in edges:
        d[a] += 1
        d[b] += 1
    return d


def color(edges, k, n=83):
    d = degrees(edges, n)
    if max(d) > k or len(edges) > k*(n//2):
        return None
    palette = set(range(k))
    for rep in range(256):
        order = sorted(edges)
        if rep:
            rng('order', rep).shuffle(order)
        order.sort(key=lambda e: -(d[e[0]] + d[e[1]]))
        at = [{} for _ in d]
        swaps = 0
        for u, v in order:
            left, right = palette-at[u].keys(), palette-at[v].keys()
            if left & right:
                c = min(left & right)
            else:
                # Swap an alternating component through u that misses v.
                c = None
                for a in sorted(left):
                    for b in sorted(right):
                        path = [u]
                        step = b
                        while step in at[path[-1]]:
                            path.append(at[path[-1]][step])
                            step = a+b-step
                        if v in path:
                            continue
                        for w in path:
                            for old, other in [(a, at[w].pop(a, None)), (b, at[w].pop(b, None))]:
                                if other is not None:
                                    at[w][a+b-old] = other
                        c = b
                        swaps += 1
                        break
                    if c is not None:
                        break
                if c is None:
                    break
            at[u][c], at[v][c] = v, u
        else:
            classes = [[[x, at[x][c]] for x in range(n) if c in at[x] and x < at[x][c]]
                       for c in range(k)]
            assert sorted(e for row in classes for e in map(tuple, row)) == sorted(edges)
            return dict(classes=classes, attempt=rep, swaps=swaps)
    raise RuntimeError("UNKNOWN: insertion cap")


def complete(classes, n, pair):
    moves = []
    for row in classes:
        p = list(range(n))
        for x, y in row:
            assert x < y and p[x] == x and p[y] == y
            p[x], p[y] = y, x
        if pair:
            free = [x for x in range(n) if p[x] == x]
            for x, y in zip(free[::2], free[1::2]):
                p[x], p[y] = y, x
        moves.append(p)
    return moves


def solve(packet, trim):
    g = graph(packet, trim)
    d = degrees(g)
    k = max(d)
    proof = color(g, k)
    tops = [v for v in range(83) if d[v] == k]
    proof.update(degrees=d, centers=tops, minimum=k, types=len(g), occurrences=sum(g.values()),
                 feasible={str(s): s >= k for s in SIZES})
    for pair in (False, True):
        proof['paired' if pair else 'free'] = complete(proof['classes'], 83, pair)
    return proof
