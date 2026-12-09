"""Finite Parker domains, Hall certificates, and synthetic-only joint packing."""

from itertools import combinations


class NodeLimit(Exception):
    pass


def values(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def mask_of(items):
    result = 0
    for value in items:
        result |= 1 << value
    return result


def size(mask):
    return bin(mask).count("1")


def universe(p):
    return (1 << p) - 1


def interval_masks(p, width):
    """Mask of u such that (u+s) mod p lies in the palette."""
    return [mask_of((b - s) % p for b in range(width)) for s in range(p)]


def supports(edges, p):
    result = {}
    for _, _, s, t in edges:
        result.setdefault((t - s) % p, set()).add(s)
    return dict(sorted(result.items()))


def domains(support, p, width):
    allowed = interval_masks(p, width)
    result = {}
    for d, predecessors in support.items():
        row = universe(p)
        for s in predecessors:
            row &= allowed[s]
        result[d] = row
    return result


def project(domain, p, subtract):
    if not subtract:
        return domain
    return {d: mask_of((d - u) % p for u in values(row)) for d, row in domain.items()}


def maximum_matching(graph, p):
    """Process rows by degree and use augmenting paths for maximum cardinality."""
    owner = [-1] * p
    allowed = {d: tuple(values(mask)) for d, mask in graph.items()}

    def augment(d):
        for v in allowed[d]:
            if v in seen:
                continue
            seen.add(v)
            if owner[v] < 0 or augment(owner[v]):
                owner[v] = d
                return True
        return False

    for d in sorted(graph, key=lambda d: (len(allowed[d]), d)):
        seen = set()
        augment(d)
    return {d: v for v, d in enumerate(owner) if d >= 0}


def neighborhood(graph, rows):
    result = 0
    for d in rows:
        result |= graph[d]
    return result


def alternating_witness(graph, matching):
    """An unmatched root and its alternating closure give a deficient set."""
    owner = {v: d for d, v in matching.items()}
    witnesses = []
    for root in sorted(graph.keys() - matching.keys()):
        finite = {root}
        frontier = [root]
        for d in frontier:
            for v in values(graph[d]):
                other = owner[v]
                if other not in finite:
                    finite.add(other)
                    frontier.append(other)
        assert size(neighborhood(graph, finite)) < len(finite)
        witnesses.append(tuple(sorted(finite)))
    return min(witnesses, key=lambda rows: (len(rows), rows))


def minimum_hall(graph, matching, limit=1_000_000):
    upper = alternating_witness(graph, matching)
    nodes = 0

    def search(eligible, prefix, neighbors, remaining, target_size):
        nonlocal nodes
        nodes += 1
        if nodes > limit:
            raise NodeLimit
        if size(neighbors) >= target_size:
            return None
        if not remaining:
            return prefix
        for index in range(len(eligible) - remaining + 1):
            d = eligible[index]
            witness = search(eligible[index + 1:], prefix + (d,), neighbors | graph[d],
                             remaining - 1, target_size)
            if witness is not None:
                return witness
        return None

    for k in range(1, len(upper) + 1):
        eligible = tuple(d for d in sorted(graph) if size(graph[d]) < k)
        rows = search(eligible, (), 0, k, k)
        if rows is not None:
            return {"rows": rows, "neighbors": tuple(values(neighborhood(graph, rows))),
                    "search_nodes": nodes}
    raise AssertionError("A checked Hall upper bound disappeared")


def pack(domain, p, limit=50_000):
    """Extend W013's minimum-column exact cover to arbitrary allowed rows."""
    columns = [0] * (3 * p)
    triples = [
        (d, u, (d - u) % p)
        for d in range(p)
        for u in values(domain.get(d, universe(p)))
    ]
    if any(not domain.get(d, universe(p)) for d in range(p)):
        return "UNSAT", None, 0
    if all(row and row & (row - 1) == 0 for row in domain.values()) and len(domain) == p:
        direct = [next(values(domain[d])) for d in range(p)]
        if len(set(direct)) == len({(d - u) % p for d, u in enumerate(direct)}) == p:
            return "SAT", direct, 1
        return "UNSAT", None, 1

    for index, (d, u, v) in enumerate(triples):
        row_bit = 1 << index
        columns[d] |= row_bit
        columns[p + u] |= row_bit
        columns[2 * p + v] |= row_bit

    selected = []
    nodes = 0

    def search(active, available):
        nonlocal nodes
        nodes += 1
        if nodes > limit:
            raise NodeLimit
        if not active:
            return True

        width = len(triples) + 1
        narrow = 0
        for column in values(active):
            choices = columns[column] & available
            count = size(choices)
            if count == 0:
                return False
            if count < width:
                width, narrow = count, choices
        for index in values(narrow):
            d, u, v = triples[index]
            next_active = active ^ ((1 << d) | (1 << (p + u)) | (1 << (2 * p + v)))
            next_available = available & ~(columns[d] | columns[p + u] | columns[2 * p + v])
            selected.append(index)
            if search(next_active, next_available):
                return True
            selected.pop()
        return False

    try:
        if not search(universe(3 * p), universe(len(triples))):
            return "UNSAT", None, nodes
    except NodeLimit:
        return "UNKNOWN", None, limit
    inverse = [0] * p
    for index in selected:
        d, u, _ = triples[index]
        inverse[d] = u
    return "SAT", inverse, nodes
