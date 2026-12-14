"""Exact joins over fixed supplied letters. No unknown letters in the search."""
from itertools import product


def bits(x):
    while x:
        b = x & -x
        yield b.bit_length()-1
        x ^= b


def rotate(x, d, n):
    d %= n
    return ((x << d) | (x >> (n-d))) & ((1 << n)-1)


def masks(c):
    # Index by y first to support scanning the whole source for one clock.
    return [[sum(1 << r for r, dec in enumerate(c.D) if dec[y] == j)
             for j in range(c.A)] for y in range(len(c.Q[0]))]


def match(dom):
    owner = {}

    def augment(i, seen):
        for u in bits(dom[i]):
            if u in seen:
                continue
            seen.add(u)
            if u not in owner or augment(owner[u], seen):
                owner[u] = i
                return True
        return False

    for a in sorted(dom, key=lambda a: bin(dom[a]).count('1')):
        if not augment(a, set()):
            return None
    return {i: u for u, i in owner.items()}


def graph(n, edges):
    """Edge values are differences in Z/n. Translate only one vertex globally."""
    adj = {}
    for (a, b), delta in edges.items():
        adj.setdefault(a, {})[b] = delta
        adj.setdefault(b, {})[a] = sum(1 << ((-d) % n) for d in bits(delta))
    images = {}

    def fill(unused):
        if len(images) == len(adj):
            return images.copy()
        pick = None
        for a, near in adj.items():
            if a in images:
                continue
            allowed = unused
            for b in near:
                if b in images:
                    allowed &= rotate(adj[b][a], images[b], n)
            if not allowed:
                return None
            key = (bin(allowed).count('1'), -len(near), a, allowed)
            if pick is None or key < pick:
                pick = key
        _, _, a, options = pick
        # A new component gets all unused translates, except at global root.
        for value in bits(options if images else 1):
            images[a] = value
            sol = fill(unused ^ (1 << value))
            if sol is not None:
                return sol
            del images[a]
        return None

    return fill((1 << n)-1)


def join(c, M, xs, ys, arm):
    """Accept one or two supplied excerpts, with possibly unequal lengths."""
    n = c.A
    full = (1 << n)-1
    common = (1 << (n+1))-1
    for x, y in zip(xs, ys):
        assert len(y) == len(x) > 0
        common &= M[y[0]][x[0]]
    if not common:
        return None, 'reset'
    domains, edges, clocks = {}, {}, []
    for t in range(1, max(map(len, xs))):
        rows = {}
        for x, y in zip(xs, ys):
            if t < len(x):
                a = x[t-1]
                raw = M[y[t]][x[t]] & full
                if not raw:
                    return None, 'letter'
                rows[a] = rows.get(a, full) & raw
                if not rows[a]:
                    return None, 'equal'
        clocks.append(rows)
        if arm == 'S':
            for a, r in rows.items():
                domains[a] = domains.get(a, full) & rotate(r, -c.tape[t], n)
                if not domains[a]:
                    return None, 'unary'
        elif len(rows) == 2:
            a, b = sorted(rows)
            delta = 0
            for i in bits(rows[a]):
                delta |= rotate(rows[b], -i, n)
            edges[a, b] = edges.get((a, b), full ^ 1) & delta
            if not edges[a, b]:
                return None, 'difference'
    sol = match(domains) if arm == 'S' else graph(n, edges)
    if sol is None:
        return None, 'injectivity' if arm == 'S' else 'graph'
    free = iter(sorted(set(range(n)) - set(sol.values())))
    pi = [sol[a] if a in sol else next(free) for a in range(n)]
    tape = [c.tape[0]]
    for t, rows in enumerate(clocks, 1):
        possible = full if arm == 'F' else 1 << c.tape[t]
        for a, r in rows.items():
            possible &= rotate(r, -pi[a], n)
        assert possible
        tape.append(next(bits(possible)))
    return (next(bits(common)), pi, tape), 'ok'


def forward_table(c):
    # Separate from inverse decoder and bit masks. Visit every legal column.
    tab = [[[] for _ in c.Q[0]] for _ in range(c.A)]
    for r, q in enumerate(c.Q):
        for j, col in enumerate(c.C):
            tab[j][q[col]].append(r)
    return tab


def forward(c, tab, xs, ys, arm):
    """Replay. Bind actual digit variables and letter images at each event.

    No modular pair differences, augmenting paths or graph solver. If there is
    just one predecessor at a free clock, delay that digit until completion.
    """
    n = c.A
    first = next((r for r in range(n+1)
                  if all(c.Q[r][c.C[x[0]]] == y[0] for x, y in zip(xs, ys))), None)
    if first is None:
        return None
    digits = [None] * max(map(len, xs))
    digits[0] = c.tape[0]
    pending, singles = [], []
    for t in range(1, len(digits)):
        obs = {}
        for x, y in zip(xs, ys):
            if len(x) <= t:
                continue
            a = x[t-1]
            obs[a] = [r for r in tab[x[t]][y[t]] if r < n and (a not in obs or r in obs[a])]
            if not obs[a]:
                return None
        if arm == 'F' and len(obs) == 1:
            a, rows = next(iter(obs.items()))
            singles.append((t, a, rows[0]))
        else:
            pending.append((t, tuple(obs), list(product(*obs.values()))))
    assigned, used = {}, set()

    def visit(events):
        if not events:
            return True
        def weight(i):
            _, letters, ways = events[i]
            return (sum(u not in assigned for u in letters), len(ways))
        i = min(range(len(events)), key=weight)
        t, letters, ways = events[i]
        tail = events[:i] + events[i+1:]
        known = next((j for j, a in enumerate(letters) if a in assigned), None)
        for actual in ways:
            if arm == 'S':
                choices = [c.tape[t]]
            elif known is not None:
                choices = [(actual[known]-assigned[letters[known]]) % n]
            elif assigned:
                choices = range(n)
            else:
                choices = [0]  # translate the entire bijection once
            for digit in choices:
                new = {}
                for a, row in zip(letters, actual):
                    u = (row-digit) % n
                    if a in assigned:
                        if assigned[a] != u:
                            break
                    elif u in used or u in new.values():
                        break
                    else:
                        new[a] = u
                else:
                    assigned.update(new)
                    used.update(new.values())
                    digits[t] = digit
                    if visit(tail):
                        return True
                    digits[t] = None
                    for a in new:
                        used.remove(assigned.pop(a))
        return False

    if not visit(pending):
        return None
    avail = [u for u in range(n) if u not in used]
    pi = [assigned[a] if a in assigned else avail.pop() for a in range(n)]
    for t, a, v in singles:
        digits[t] = (v-pi[a]) % n
    return first, pi, digits
