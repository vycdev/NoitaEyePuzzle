"""Cardinality blossom search, checked by a partition upper bound."""
from collections import deque
from functools import lru_cache


def solve(edges):
    adj = {}
    for a, b in sorted(edges):
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    mate = {}

    def augment(root):
        base = {v: v for v in adj}
        pred = {}
        queue = deque([root])
        outer = {root}

        def ancestors(v):
            while True:
                v = base[v]
                yield v
                if v not in mate:
                    return
                v = pred[mate[v]]

        def mark(v, child, joint, cycle):
            while base[v] != joint:
                cycle.update([base[v], base[mate[v]]])
                pred[v] = child
                child = mate[v]
                v = pred[child]

        while queue:
            v = queue.popleft()
            for u in adj[v]:
                if base[v] == base[u] or mate.get(v) == u:
                    continue
                if u in outer:
                    path = set(ancestors(v))
                    joint = next(x for x in ancestors(u) if x in path)
                    cycle = set()
                    mark(v, u, joint, cycle)
                    mark(u, v, joint, cycle)
                    for w in adj:
                        if base[w] in cycle:
                            base[w] = joint
                            if w not in outer:
                                outer.add(w)
                                queue.append(w)
                elif u not in pred:
                    pred[u] = v
                    if u not in mate:
                        while u is not None:
                            w = pred[u]
                            after = mate.get(w)
                            mate[w], mate[u] = u, w
                            u = after
                        return
                    outer.add(mate[u])
                    queue.append(mate[u])

    for v in adj:
        if v not in mate:
            augment(v)
    return sorted((v, w) for v, w in mate.items() if v < w)


def upper(edges, cut):
    # At most one match per removed vertex, then floor(size/2) per component.
    parts = {}
    for a, b in edges:
        if a in cut or b in cut:
            continue
        union = parts.get(a, {a}) | parts.get(b, {b})
        for v in union:
            parts[v] = union
    return len(cut) + sum(len(c)//2 for v, c in parts.items() if v == min(c))


def certificate(edges):
    pairs = solve(edges)
    assert set(pairs) <= set(edges)
    assert len(set(sum(pairs, ()))) == 2*len(pairs)
    cut = set()
    if upper(edges, cut) != len(pairs):
        vertices = set(x for e in edges for x in e)
        free = {x for x in vertices if len(solve([e for e in edges if x not in e])) == len(pairs)}
        cut = {x for e in edges if free.intersection(e) for x in e} - free
    assert upper(edges, cut) == len(pairs)
    return dict(pairs=pairs, cut=sorted(cut), size=len(pairs), edges=len(edges))


def subset(edges):
    neighbors = {}
    for a, b in edges:
        neighbors.setdefault(a, set()).add(b)
        neighbors.setdefault(b, set()).add(a)

    @lru_cache(None)
    def visit(left):
        if not left:
            return 0
        v = min(left, key=lambda x: len(neighbors[x] & left))
        rem = left - {v}
        best = visit(rem)
        for u in rem & neighbors[v]:
            best = max(best, 1 + visit(rem - {u}))
            if best == len(left)//2:
                break
        return best
    return visit(frozenset(neighbors))
