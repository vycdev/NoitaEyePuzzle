"""Signed rotor equations, exact translations, and literal small-ring oracles."""

from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations, permutations, product
from time import process_time


@dataclass(frozen=True)
class Edge:
    index: int
    source: int
    target: int
    delta: int


def signed_path(start, end, parents):
    """Return signed tree edges from start to end via their common ancestor."""
    from_start = {}
    path = []
    node = start
    while True:
        from_start[node] = tuple(path)
        if node not in parents:
            break
        node, index, sign = parents[node]
        path.append((index, -sign))
    from_end = []
    node = end
    while node not in from_start:
        node, index, sign = parents[node]
        from_end.append((index, sign))
    return [*from_start[node], *reversed(from_end)]


def traverse(edges, modulus):
    """Propagate all edges before classifying a cycle or an injectivity collision."""
    adjacency = defaultdict(list)
    for edge in edges:
        adjacency[edge.source].append((edge.target, edge.delta, edge.index, 1))
        adjacency[edge.target].append((edge.source, -edge.delta, edge.index, -1))
    values, parents, components = {}, {}, []
    cycle = None
    for root in sorted(adjacency):
        if root in values:
            continue
        values[root] = 0
        queue = deque([root])
        component = {}
        while queue:
            source = queue.popleft()
            component[source] = values[source]
            for target, delta, index, sign in adjacency[source]:
                coordinate = (values[source] + delta) % modulus
                if target not in values:
                    values[target] = coordinate
                    parents[target] = (source, index, sign)
                    queue.append(target)
                elif values[target] != coordinate and cycle is None:
                    certificate = signed_path(source, target, parents)
                    cycle = {"kind": "CYCLE", "start": source, "end": source,
                             "steps": [*certificate, (index, -sign)]}
        components.append(component)
    if cycle:
        return cycle, components
    for component in components:
        at_coordinate = {}
        for label, coordinate in sorted(component.items()):
            previous = at_coordinate.setdefault(coordinate, label)
            if previous != label:
                collision = {"kind": "COLLISION", "start": previous, "end": label,
                             "steps": signed_path(previous, label, parents)}
                return collision, components
    return None, components


def union_status(edges, modulus):
    """Independent classification using weighted union-find and root/residue pairs."""
    parent, shift = {}, {}

    def root(label):
        offset = 0
        while label != parent[label]:
            offset += shift[label]
            label = parent[label]
        return label, offset % modulus

    for edge in edges:
        for label in (edge.source, edge.target):
            parent.setdefault(label, label)
        a, pa = root(edge.source)
        b, pb = root(edge.target)
        delta = (edge.delta + pa - pb) % modulus
        if a != b:
            parent[b], shift[b] = a, delta
        elif delta:
            return "CYCLE"
    if len({root(label) for label in parent}) != len(parent):
        return "COLLISION"
    return "LOCAL_OK"


def pack(components, modulus, deadline, *, literal=False):
    """Try every disjoint set of translations up to global rotation and the CPU cap."""
    start = process_time()
    components = sorted(components, key=lambda group: (-len(group), min(group)))
    if not components:
        return {"status": "SAT", "coordinates": {}, "nodes": 0, "cpu_s": 0.0}
    if start >= deadline:
        return {"status": "CAP", "nodes": 0, "cpu_s": 0.0}
    choices = []
    for group in components:
        assert len(set(group.values())) == len(group)
        choices.append([
            frozenset((p + shift) % modulus for p in group.values()) if literal else
            sum(1 << ((p + shift) % modulus) for p in group.values())
            for shift in range(modulus)
        ])
    nodes = 0
    failed = set()

    def visit(remaining, used):
        nonlocal nodes
        nodes += 1
        if nodes % 64 == 1 and process_time() >= deadline:
            raise TimeoutError
        if not remaining:
            return {}
        state = (remaining, used)
        if state in failed:
            return None
        if literal:
            first = remaining[0]
            allowed = [s for s, coords in enumerate(choices[first]) if not used & coords]
        else:
            domains = [(len(valid), group, valid) for group in remaining
                       for valid in [[s for s, mask in enumerate(choices[group]) if not used & mask]]]
            _, first, allowed = min(domains)
        pending = tuple(i for i in remaining if i != first)
        for shift in allowed:
            suffix = visit(pending, used | choices[first][shift])
            if suffix is not None:
                return {first: shift, **suffix}
        failed.add(state)
        return None

    try:
        answer = visit(tuple(range(1, len(choices))), choices[0][0])
    except TimeoutError:
        return {"status": "CAP", "nodes": nodes, "cpu_s": process_time() - start}
    receipt = {"status": "UNSAT" if answer is None else "SAT", "nodes": nodes,
               "cpu_s": process_time() - start}
    if answer is not None:
        receipt["coordinates"] = {label: (pos + answer.get(i, 0)) % modulus
                                  for i, group in enumerate(components)
                                  for label, pos in group.items()}
    return receipt


def check_coordinates(edges, coordinates, modulus):
    labels = {a for edge in edges for a in (edge.source, edge.target)}
    assert labels <= coordinates.keys()
    assert len(set(coordinates.values())) == len(coordinates)
    assert all(0 <= p < modulus for p in coordinates.values())
    assert all((coordinates[e.target] - coordinates[e.source]) % modulus == e.delta % modulus
               for e in edges)


def replay_graph(edges, cert, modulus):
    """Check a certificate on abstract graphs. Physical replay has its own inputs."""
    by_id = {e.index: e for e in edges}
    node = cert["start"]
    total = 0
    for index, sign in cert["steps"]:
        edge = by_id[index]
        a, b = (edge.source, edge.target) if sign == 1 else (edge.target, edge.source)
        assert sign in (1, -1) and a == node
        node, total = b, total + sign * edge.delta
    assert node == cert["end"]
    if cert["kind"] == "CYCLE":
        assert node == cert["start"] and total % modulus
    else:
        assert cert["kind"] == "COLLISION" and node != cert["start"] and total % modulus == 0
    return total


def exhaustive(modulus, width, loops):
    pairs = list(combinations(range(width), 2))
    if loops:
        pairs += [(i, i) for i in range(width)]
    charts = list(permutations(range(modulus), width))
    fits = {(a, b, d): sum(1 << i for i, row in enumerate(charts)
                          if (row[b] - row[a]) % modulus == d)
            for a, b in pairs for d in range(modulus)}
    counts = defaultdict(int)
    for menu in product(range(-1, modulus), repeat=len(pairs)):
        edges = [Edge(i, *ab, delta) for i, (ab, delta) in enumerate(zip(pairs, menu))
                 if delta != -1]
        literal = (1 << len(charts)) - 1
        for edge in edges:
            literal &= fits[edge.source, edge.target, edge.delta]
        cert, groups = traverse(edges, modulus)
        if cert:
            assert not literal and union_status(edges, modulus) == cert["kind"]
            replay_graph(edges, cert, modulus)
            counts[cert["kind"]] += 1
            continue
        assert union_status(edges, modulus) == "LOCAL_OK"
        placed = pack(groups, modulus, float("inf"))
        assert (placed["status"] == "SAT") == bool(literal)
        if literal:
            check_coordinates(edges, placed["coordinates"], modulus)
        counts[placed["status"]] += 1
    return dict(counts)


def oracle_suite():
    n3 = exhaustive(3, 3, True)
    n5 = exhaustive(5, 4, False)
    cases = (
        ("parallel", 5, [(0, 1, 1), (0, 1, 2)], "CYCLE"),
        ("closing_cycle", 5, [(0, 1, 1), (1, 2, 1), (2, 0, 1)], "CYCLE"),
        ("distinct_equality", 5, [(0, 1, 1), (1, 2, -1)], "COLLISION"),
        ("incompatible_translates", 5, [(0, 1, 1), (2, 3, 2), (3, 4, 2)], "UNSAT"),
        ("compatible_translates", 5, [(0, 1, 2), (2, 3, 2), (3, 4, 2)], "SAT"),
        ("forced_cap", 5, [(0, 1, 1), (2, 3, 2), (3, 4, 2)], "CAP"),
    )
    fixtures = {}
    for name, modulus, equations, expected in cases:
        edges = [Edge(i, *row) for i, row in enumerate(equations)]
        cert, groups = traverse(edges, modulus)
        if cert:
            replay_graph(edges, cert, modulus)
            actual = cert["kind"]
        else:
            deadline = 0 if expected == "CAP" else float("inf")
            actual = pack(groups, modulus, deadline)["status"]
            assert pack(groups, modulus, deadline, literal=True)["status"] == actual
        assert actual == expected
        fixtures[name] = actual
    return {"F3": n3, "F5": n5, "fixtures": fixtures}
