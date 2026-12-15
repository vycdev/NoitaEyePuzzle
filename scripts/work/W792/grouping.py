"""Exact completion of one selector leaf. Only test spelling feasibility."""
from collections import defaultdict
from time import process_time


def targets(bins, n):
    """Minimum balanced profile sizes including a spare twin, filled to n."""
    size = {p: max(row) for p, row in bins.items()}
    twin = None
    for p, row in bins.items():
        k = size[p]
        if k >= 2 and row.count(k) == 1:  # place the spare on the unique largest tag
            size[p] -= 1
            twin = (p, row.index(k))
            break
    if sum(size.values()) > (n - 1) // 3:
        return None
    p = next(iter(size), (0, 0, 0))
    size[p] = size.get(p, 0) + (n - 1) // 3 - sum(size.values())
    return size, twin or (p, 0)


def group(known, n):
    """Construct a partition, even if some ranks were never observed."""
    bins = defaultdict(lambda: [0]*3)
    for p, t in known.values():
        bins[p][t] += 1
    goal = targets(bins, n)
    if goal is None:
        return None
    sizes, twin = goal
    buckets = defaultdict(list)
    for rank, pair in known.items():
        buckets[pair].append(rank)
    unused = iter(i for i in range(n) if i not in known)
    classes, tags, profiles = [-1]*n, [-1]*n, []
    for p, k in sizes.items():
        profiles += [p]*k
        for t in range(3):
            members = buckets[p, t]
            for i in range(k + ((p, t) == twin)):
                a = members.pop() if members else next(unused)
                classes[a] = len(profiles)-k+i%k
                tags[a] = t
            assert not members
    assert next(unused, None) is None and min(classes) == 0
    return classes, tags, profiles


def affine(ev, d, selector, n):
    """Sparse ordinary Gaussian elimination, including G. Fix two translations."""
    # G first, then tags and both H. Negative index -1 holds RHS.
    pivots = {}

    def combine(r, h, k):
        for j, v in h.items():
            w = (r.get(j, 0) - k*v) % 3
            if w:
                r[j] = w
            else:
                r.pop(j, None)

    def put(r):
        while r:
            c = min((i for i in r if i != -1), default=-1)
            assert c != -1, "inconsistent purported leaf"
            if c in pivots:
                combine(r, pivots[c], r[c])
            else:
                if r[c] == 2:
                    r = {i: 3-v for i, v in r.items()}
                pivots[c] = r
                break

    def col(block, r):
        return n + 1 + block*n + r

    a, o = ev[0][1], ev[0][3]
    put({col(0, a): 1})  # T+u, G+u
    put({col(1+selector[ev[0][2]], o): 1})  # H+v, G-v
    for t, a, s, o, g in ev:
        row = {g: 2, col(0, a): 1, col(1+selector[s], o): 2}
        if d[t]:
            row[-1] = d[t]
        put(row)
    # Rows with leading G columns impose no remaining condition on T,H.
    forms = {}
    for c in sorted((col(k, r) for k in range(3) for r in selector), reverse=True):
        if c in pivots:
            row = pivots[c]
            expr = {-1: row[-1]} if -1 in row else {}
            for j, w in row.items():
                if j != c and j >= 0:
                    combine(expr, forms[j], w)
            forms[c] = expr
        else:
            forms[c] = {c: 1}
    return {r: [forms[col(k, r)] for k in range(3)] for r in selector}


def leaf(ev, d, selector, n, deadline):
    forms = affine(ev, d, selector, n)
    todo = {r: set().union(*trio)-{-1} for r, trio in forms.items()}
    keys = set().union(*todo.values())
    order, layers = [], []
    while True:
        layers.append([r for r, needed in todo.items() if not needed])
        for r in layers[-1]:
            del todo[r]
        if not keys:
            break
        v = max(keys, key=lambda x: (sum(1/len(a) for a in todo.values() if x in a), -x))
        order.append(v)
        keys.remove(v)
        for a in todo.values():
            a.discard(v)
    work, point, assigned = [0], {-1: 1}, {}
    bins = defaultdict(lambda: [0]*3)

    def visit(i):
        work[0] += 1
        if work[0] % 256 == 0 and process_time() > deadline:
            raise TimeoutError
        for r in layers[i]:
            t, u, v = [sum(w*point[j] for j, w in f.items()) % 3 for f in forms[r]]
            p = (selector[r], u, v)
            bins[p][t] += 1
            assigned[r] = (p, t)
        if i == len(order):
            res = group(assigned, n)
            if res:
                return res
        elif targets(bins, n) is not None:
            for x in range(3):
                point[order[i]] = x
                res = visit(i+1)
                if res:
                    return res
        for r in layers[i]:
            p, t = assigned.pop(r)
            bins[p][t] -= 1
            if not any(bins[p]):
                del bins[p]
        return None

    return visit(0), len(order), work[0]
