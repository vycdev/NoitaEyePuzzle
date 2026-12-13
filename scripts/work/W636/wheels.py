"""Exact local wheel decisions. Symbols are integers, slots may repeat."""
from itertools import chain


def place(rows, k, fixed=False):
    """Anchor a longest row, then try placements in decreasing size order."""
    order = sorted((i for i, row in enumerate(rows) if row),
                   key=lambda i: -len(rows[i]))
    phases = [0]*len(rows)
    slots = [None]*k
    support = set(chain.from_iterable(rows))
    if k == len(support) and not fixed and order:
        # Keep rows linked by a shared label together. Their relative
        # phases are forced in this case.
        pending, order = order, []
        covered = set()
        while pending:
            i = next((i for i in pending if covered.intersection(rows[i])), pending[0])
            pending.remove(i)
            order.append(i)
            covered.update(rows[i])
    if k < len(support):
        return None

    def visit(depth):
        if depth == len(order):
            return [next(iter(support)) if x is None else x for x in slots], phases[:]
        i = order[depth]
        for start in range(1 if fixed or not depth else k):
            added = []
            for t, x in enumerate(rows[i]):
                j = (t + start) % k
                if slots[j] is None:
                    added.append(j)
                    slots[j] = x
                elif slots[j] != x:
                    break
            else:
                phases[i] = start
                if len(support - set(slots)) <= slots.count(None):
                    found = visit(depth + 1)
                    if found is not None:
                        return found
            for j in added:
                slots[j] = None
        return None

    return visit(0)


def modular(rows, k):
    """No slot array. Distinct values cannot be at coincident residues."""
    active = {i: row for i, row in enumerate(rows) if row}
    if not active:
        return True
    if not k:
        return False
    unique = k == len(set(chain.from_iterable(rows)))
    forbidden = {}
    for i, a in active.items():
        for j, b in active.items():
            forbidden[i, j] = {(u-v) % k for u, x in enumerate(a)
                               for v, y in enumerate(b) if x != y}
            if unique:
                # A repeated value must use exactly the same residue.
                for u, x in enumerate(a):
                    for v, y in enumerate(b):
                        if x == y:
                            forbidden[i, j].update(set(range(k))-{(u-v) % k})
        if 0 in forbidden[i, i]:
            return False

    if unique:
        # Propagate forced relative starts before enumerating free components.
        for h in active:
            for i in active:
                left = set(range(k)) - forbidden[i, h]
                if not left:
                    return False
                if len(left) != 1:
                    continue
                delta = next(iter(left))
                for j in active:
                    forbidden[i, j].update({(delta+t) % k for t in forbidden[h, j]})
                    if len(forbidden[i, j]) == k:
                        return False

    def solve(domains):
        if not domains:
            return True
        i = min(domains, key=lambda a: len(domains[a]))
        for s in domains[i]:
            rest = {j: {t for t in values if (t-s) % k not in forbidden[i, j]}
                    for j, values in domains.items() if j != i}
            if all(rest.values()) and solve(rest):
                return True
        return False

    # Break rotation at the first nonempty panel regardless of length.
    domains = {i: set(range(k)) for i in active}
    domains[min(active)] = {0}
    return solve(domains)


def graph(rows):
    """Return one obstruction, or None for a partial spanning cycle."""
    support = set(chain.from_iterable(rows))
    out, back = {}, {}
    for row in rows:
        for a, b in zip(row, row[1:]):
            if a in out and out[a] != b:
                return ['fork', a, out[a], b]
            if b in back and back[b] != a:
                return ['merge', b, back[b], a]
            out[a], back[b] = b, a
    for start in out:
        path = [start]
        while path[-1] in out:
            x = out[path[-1]]
            if x == start:
                if len(path) < len(support):
                    return ['subcycle', path, min(support-set(path))]
                break
            path.append(x)
    return None


def common(rows):
    longest = max(rows, key=len)
    if any(longest[:len(row)] != row for row in rows):
        return None
    if not longest:
        return 0
    return next(k for k in range(1, len(longest)+1)
                if longest[k:] == longest[:len(longest)-k])


def measure(rows, decision=False):
    d = len(set(chain.from_iterable(rows)))
    n = sum(map(len, rows))
    obstruction = graph(rows)
    for k in range(d, (d if decision else n)+1):
        witness = place(rows, k)
        assert bool(witness) == modular(rows, k)
        if k == d:
            assert bool(witness) == (obstruction is None)
        if witness:
            break
    if decision:
        return bool(witness)
    assert witness
    zero = common(rows)
    assert (zero is None or k <= zero)
    assert (zero is not None) == bool(place(rows, max(map(len, rows)), True))
    if zero is not None:
        assert all(bool(place(rows, h, True)) == (h == zero)
                   for h in range(d, zero+1))
    return dict(support=d, exits=n, minimum=k, extra=k-d, zero=zero,
                obstruction=obstruction, word=witness[0], starts=witness[1])
