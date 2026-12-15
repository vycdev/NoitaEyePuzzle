"""Existence of a common digit vector. Never use a language score."""
from collections import defaultdict, deque
from itertools import combinations

CAP = 2_000_000


def bits(xs):
    return sum(1 << x for x in set(xs))


def values(s):
    while s:
        yield (s & -s).bit_length() - 1
        s &= s - 1


def shift(a, x, m):
    """Subtract x modulo m from each member of a."""
    return ((a >> x) | (a << (m-x))) & ((1 << m)-1)


def diff(a, b, m):
    out = 0
    for v in values(b):
        out |= shift(a, v, m)
    return out


class Limit(Exception):
    pass


def projected(m, edges, fixed=None, cap=CAP):
    """Group by pair. Prune with necessary differences, keep the full pair sets."""
    full = (1 << m)-1
    links = defaultdict(dict)
    stars = defaultdict(dict)
    for (p, i), mask in edges.items():
        if not mask:
            return False, 0, None
        stars[p][i] = mask
        links[i][p] = mask
    constraints = {i: {} for i in links}
    for line in stars.values():
        for i, j in combinations(line, 2):
            for a, b in ((i, j), (j, i)):
                ok = diff(line[b], line[a], m)
                constraints[a][b] = constraints[a].get(b, full) & ok
                if not constraints[a][b]:
                    return False, 0, None
    if fixed is not None:
        todo = {i: 1 << fixed[i] for i in links}
    else:
        todo = dict.fromkeys(links, full)
        seen = set()
        for i in sorted(links, key=lambda a: -len(constraints[a])):
            if i in seen:
                continue
            todo[i] = 1
            q = [i]
            seen.add(i)
            for k in q:
                for j in constraints[k]:
                    if j not in seen:
                        q.append(j)
                        seen.add(j)
    steps = 0
    digits = {}

    def visit(dom, remains):
        nonlocal steps
        if not dom:
            return dict(digits), {p: next(values(ms)) for p, ms in remains.items()}
        i = min(dom, key=lambda a: (bin(dom[a]).count('1'), -len(constraints[a])))
        width = dom[i]
        if width & (width-1):
            if steps == cap:
                raise Limit
            steps += 1
        for x in values(width):
            new = dom.copy()
            del new[i]
            for j, s in constraints[i].items():
                if j in new:
                    new[j] &= shift(s, (-x) % m, m)
                    if not new[j]:
                        break
            else:
                changed = {}
                for p, s in links[i].items():
                    mask = remains.get(p, full) & shift(s, x, m)
                    if not mask:
                        break
                    changed[p] = mask
                else:
                    digits[i] = x
                    answer = visit(new, remains | changed)
                    if answer is not None:
                        return answer
        return None

    try:
        witness = visit(todo, {})
        return witness is not None, steps, witness
    except Limit:
        return None, steps, None


def alternating(m, sets, fixed=None, cap=CAP):
    """Independent bipartite search by allowed sums. Peel free leaves, restore in reverse."""
    adj = defaultdict(dict)
    for (p, i), support in sets.items():
        if not support:
            return False, 0, None, 0
        a, b = (0, i), (1, p)
        adj[a][b] = adj[b][a] = support
    anchors = {}
    seen = set()
    for v in sorted(adj, reverse=True):
        if v[0]:
            continue
        if fixed is not None:
            anchors[v] = fixed[v[1]]
        elif v not in seen:
            anchors[v] = 0
            seen.add(v)
            comp = [v]
            for u in comp:
                for w in adj[u]:
                    if w not in seen:
                        comp.append(w)
                        seen.add(w)
    trail = []
    stack = [v for v in adj if len(adj[v]) == 1 and v not in anchors]
    while stack:
        v = stack.pop()
        row = adj.pop(v)
        assert len(row) == 1
        trail.append((v, row))
        for u in row:
            del adj[u][v]
            if len(adj[u]) == 1 and u not in anchors:
                stack.append(u)
    domain = {v: {anchors[v]} if v in anchors else set(range(m)) for v in adj}
    steps = 0

    def assign(d, queue, side):
        nonlocal steps
        while queue:
            u = queue.popleft()
            for v, s in adj[u].items():
                if len(s) + len(d[u]) > m:
                    continue
                new = {x for x in d[v] if any((x+y) % m in s for y in d[u])}
                if not new:
                    return None
                if len(new) < len(d[v]):
                    d[v] = new
                    queue.append(v)
        choices = [v for v in d if len(d[v]) > 1]
        if not choices:
            return {v: next(iter(x)) for v, x in d.items()}
        v = min(choices, key=lambda u: (u[0] != side, len(d[u]), -len(adj[u])))
        if steps == cap:
            raise Limit
        steps += 1
        for x in sorted(d[v], reverse=True):
            z = d.copy()
            z[v] = {x}
            solution = assign(z, deque([v]), 1-v[0])
            if solution is not None:
                return solution
        return None

    try:
        sol = assign(domain, deque(v for v in domain if len(domain[v]) == 1), 1)
    except Limit:
        return None, steps, None, len(adj)
    if sol is None:
        return False, steps, None, len(adj)
    for v, nb in reversed(trail):
        sol[v] = 0
        for u, s in nb.items():
            sol[v] = (max(s)-sol[u]) % m
    w, h = {}, {}
    for (side, key), x in sol.items():
        (h if side else w)[key] = x
    return True, steps, (w, h), len(adj)


def checked(m, left, right, fixed=None, cap=CAP):
    assert left == {k: bits(s) for k, s in right.items()}
    a, na, wa = projected(m, left, fixed, cap)
    b, nb, wb, core = alternating(m, right, fixed, cap)
    if a is not None and b is not None:
        assert a == b
    for answer in (wa, wb):
        if answer is not None:
            w, h = answer
            assert fixed is None or all(w[i] == fixed[i] for i in w)
            assert all((h[p]+w[i]) % m in s for (p, i), s in right.items())
    bad = sum(not x for x in left.values())
    status = ('cap' if None in (a, b) else 'yes' if a else 'edge' if bad else 'cycle')
    return dict(status=status, empty=bad, edges=len(left), core=core,
                splits=[na, nb], caps=[a is None, b is None]), (wa, wb)
