"""Weighted components on rank tags, with explicit cycle domains."""
from itertools import product, permutations

ID = (0, 1, 2)
ORDERS = tuple(permutations(ID))


def compose(a, b):
    return a[b[0]], a[b[1]], a[b[2]]


INV = {p: tuple(p.index(c) for c in ID) for p in ORDERS}
STEP = {(p, q): compose(q, INV[p]) for p in ORDERS for q in ORDERS}


class Components:
    """tag[v] = transform[v](tag[parent[v]]). A root domain contains all consistent colors."""
    def __init__(self, n):
        self.parent = list(range(n))
        self.transform = [ID]*n
        self.size = [1]*n
        self.domain = [ID]*n
        self.cause = [[] for _ in range(n)]

    def find(self, v):
        root, f = v, ID
        while self.parent[root] != root:
            f = compose(f, self.transform[root])
            root = self.parent[root]
        return root, f

    def link(self, a, b, step, cause):
        """Impose tag[b] = step(tag[a]). Empty domain certifies impossibility."""
        u, f = self.find(a)
        v, g = self.find(b)
        h = compose(INV[g], compose(step, f))  # root v = h(root u)
        if u == v:
            d = tuple(c for c in self.domain[u] if h[c] == c)
            if d != self.domain[u]:
                self.cause[u].append(cause)
        else:
            if self.size[u] < self.size[v]:
                u, v, h = v, u, INV[h]
            self.parent[v], self.transform[v] = u, h
            self.size[u] += self.size[v]
            d = tuple(c for c in self.domain[u] if h[c] in self.domain[v])
            self.cause[u].extend(self.cause[v])
            self.cause[u].append(cause)
        self.domain[u] = d
        return u


def balance(C, roots, images):
    """Two-dimensional count DP. Keep one partial coloring per attainable pair."""
    m = len(images)//3
    states = {(0, 0): ()}
    done = 0
    for u in roots:
        block = [f for v, f in images if u == v]
        done += len(block)
        nxt = {}
        for c in C.domain[u]:
            out = [f[c] for f in block]
            a, b = out.count(0), out.count(1)
            for (i, k), path in states.items():
                x, y = a+i, b+k
                z = done-x-y
                if max(x, y, z) <= m+1 and sum(t > m for t in (x, y, z)) <= 1:
                    nxt.setdefault((x, y), path+(c,))
        states = nxt
        if not states:
            return None
    return dict(zip(roots, next(iter(states.values()))))


def triples(C, roots, images, pool, stats):
    """Convert each triple into a short relation on up to three roots. Generalized arc
    consistency, then exhaustive branching on one undecided component at a time."""
    rel = []
    for x in range(len(pool)//3):
        slots = [images[r] for r, owner in enumerate(pool) if x == owner]
        scope = tuple(dict.fromkeys(u for u, f in slots))
        allowed = []
        for perm in ORDERS:
            row = {}
            for tag, (u, f) in zip(perm, slots):
                c = INV[f][tag]
                if row.setdefault(u, c) != c:
                    break
            else:
                allowed.append(tuple(row[u] for u in scope))
        rel.append((scope, allowed))

    def visit(dom):
        stats['branches'] += 1
        changed = True
        while changed:
            changed = False
            for scope, rows in rel:
                ok = [r for r in rows if all(c in dom[u] for c, u in zip(r, scope))]
                if not ok:
                    return None
                for i, u in enumerate(scope):
                    if len(dom[u]) > 1:
                        d = tuple(c for c in dom[u] if any(r[i] == c for r in ok))
                        if d != dom[u]:
                            dom[u] = d
                            changed = True
        u = min((k for k in roots if len(dom[k]) > 1), key=lambda k: len(dom[k]), default=None)
        if u is None:
            return {k: d[0] for k, d in dom.items()}
        for c in dom[u]:
            result = visit({**dom, u: (c,)})
            if result is not None:
                return result
        return None

    return visit({u: C.domain[u] for u in roots})


def solve(ev, sig, pool, mode, d=None, cycles_only=False):
    """With d=None for a book, skip spare-dependent constraints for a common proof."""
    n = len(pool)
    idx = (*pool, pool[d] if d is not None else -1) if mode == 'group' else range(n+1)
    C = Components(n+1)
    stats = dict(branches=0, edges=0)
    if d is not None:
        C.link(d, n, ID, ())
    first = {}
    for t, p, a, b, c in ev:
        if d is None and mode == 'group' and n in (a, b, c):
            continue
        key = idx[b], idx[c]
        if key not in first:
            first[key] = (t, p, a)
            continue
        s, q, z = first[key]
        step = STEP[sig[s], sig[t]]
        if a == z and step == ID:
            continue
        stats['edges'] += 1
        u = C.link(z, a, step, ((s, q), (t, p)))
        if not C.domain[u]:
            core = sorted({9*i+k for pair in C.cause[u] for i, k in pair})
            stats.update(why='cycle', at=9*t+p, core=core)
            return None, stats
    if cycles_only:
        return None, dict(why="open")
    images = [C.find(r) for r in range(n+1)]
    roots = sorted({u for u, f in images}, key=lambda u: (-C.size[u], u))
    if mode == 'balanced':
        assign = balance(C, roots, images)
        stats['why'] = 'totals'
    else:
        assign = triples(C, roots, images, pool, stats)
        stats['why'] = 'triples'
    if assign is None:
        return None, stats
    stats['why'] = 'ok'
    return tuple(f[assign[u]] for u, f in images), stats
