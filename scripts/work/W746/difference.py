"""Finite cyclic difference constraints. Proofs live only during replay."""
from collections import defaultdict, deque
from functools import lru_cache
from time import process_time


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def bits(xs):
    b = 0
    for x in xs:
        b |= 1 << x
    return b


class Cap(Exception):
    pass


class Solver:
    def __init__(self, m, limit=2_000_000, seconds=1500):
        self.m = m
        self.all = (1 << m) - 1
        self.end = process_time() + seconds
        self.limit = limit
        self.splits = self.updates = self.leaves = 0

    @lru_cache(maxsize=16384)
    def neg(self, b):
        return bits((-x) % self.m for x in members(b))

    @lru_cache(maxsize=65536)
    def add(self, l, r):
        if l.bit_count() > r.bit_count():
            l, r = r, l
        if l.bit_count() + r.bit_count() > self.m:
            return self.all  # every translate of -r intersects l
        out = 0
        for i in members(l):
            out |= (r << i | r >> (self.m-i)) & self.all
            if out == self.all:
                break
        return out

    def solve(self, edges):
        # A missing edge is unconstrained. Each component has a free common offset.
        vs = sorted({i for ab in edges for i in ab})
        d = {i: {i: 1} for i in vs}
        for (u, v), b in edges.items():
            b &= d[u].get(v, self.all)
            if not b:
                return None, ([], 'edge', (u, v))
            d[u][v], d[v][u] = b, self.neg(b)
        roots = {}
        for v in sorted(vs, key=lambda x: -len(d[x])):
            if v not in roots:
                stack = [v]
                while stack:
                    i = stack.pop()
                    if i not in roots:
                        roots[i] = v
                        stack.extend(d[i])
        self.roots = roots
        return self.search(d, list(edges))

    def search(self, d, changes):
        queue = deque(changes)
        proof = []
        while queue:
            if process_time() > self.end:
                raise Cap
            a, b = queue.popleft()
            for u, v in ((a, b), (b, a)):
                for w, vw in list(d[v].items()):
                    if w == u or v == w:
                        continue
                    old = d[u].get(w, self.all)
                    new = old & self.add(d[u][v], vw)
                    if new != old:
                        proof.append((u, v, w))
                        self.updates += 1
                        if not new:
                            return None, (proof, 'empty', None)
                        d[u][w], d[w][u] = new, self.neg(new)
                        queue.append((u, w))
        best = None
        values = {}
        for i, root in self.roots.items():
            b = d[i].get(root, self.all)
            if b.bit_count() == 1:
                values[i] = b.bit_length()-1
            else:
                cand = (b.bit_count(), -len(d[i]), i, root, b)
                if best is None or cand < best:
                    best = cand
        if best is None:
            self.leaves += 1
            return values, None
        _, _, i, root, b = best
        children = {}
        for x in members(b):
            if self.splits >= self.limit or process_time() > self.end:
                raise Cap
            self.splits += 1
            child = {u: row.copy() for u, row in d.items()}
            child[i][root], child[root][i] = 1 << x, 1 << (-x % self.m)
            sol, cert = self.search(child, [(i, root)])
            if sol is not None:
                return sol, None
            children[x] = cert
        return None, (proof, 'cover', (i, root, children))


def verify(m, relations, sol, cert, seconds=1500):
    """Independent checker. Store opposite signs, as sets. No bitset or solver queue."""
    end = process_time() + seconds
    full = frozenset(range(m))
    graph = {}
    for (a, b), vals in reversed(list(relations.items())):
        allowed = frozenset((-x) % m for x in vals)
        allowed &= graph.get((b, a), {0} if a == b else full)
        graph[b, a] = allowed
        graph[a, b] = frozenset((-x) % m for x in allowed)
    if sol is not None:
        assert all((sol[a]-sol[b]) % m in s for (a, b), s in graph.items())
        return

    def walk(g, proof):
        steps, why, data = proof
        if process_time() > end:
            raise Cap
        if why == 'edge':
            assert not g[data]
            return
        for j, (u, v, w) in enumerate(steps):
            # Extend each candidate w-u by searching for v-u with w-v legal.
            left, right = g[w, v], g[v, u]
            s = frozenset(x for x in g.get((w, u), full)
                          if any((x-y) % m in left for y in right))
            if not s:
                assert why == 'empty' and j == len(steps)-1
                return
            g[w, u], g[u, w] = s, frozenset(-x % m for x in s)
            if j % 256 == 0 and process_time() > end:
                raise Cap
        assert why == 'cover'
        i, root, children = data
        assert set(children) == g.get((i, root), full)
        for x in sorted(children, reverse=True):
            branch = dict(g)
            branch[root, i], branch[i, root] = {-x % m}, {x}
            walk(branch, children[x])
    walk(graph, cert)


def decide(m, edges, reverse, **budget):
    assert set(edges) == set(reverse)
    assert all(set(members(b)) == set(reverse[e]) for e, b in edges.items())
    s = Solver(m, **budget)
    status, sol = 'UNKNOWN', None
    try:
        sol, proof = s.solve(edges)
        verify(m, reverse, sol, proof, budget.get('seconds', 1500))
        status = 'SAT' if sol is not None else proof[1]
    except Cap:
        sol = None
    return dict(status=status, splits=s.splits, updates=s.updates), sol
