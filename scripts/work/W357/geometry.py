"""Necessary geometry of equal unsigned displacements in a prime cycle."""

from collections import defaultdict, deque
from itertools import combinations

from commute_linear import add_scaled


def build_geometry(model):
    """Union raw displacement ties on unordered edges, retaining their clause IDs."""
    links = defaultdict(list)
    for clause, (i, j) in enumerate(model.clauses):
        a, b = model.steps[i].edge, model.steps[j].edge
        links[a].append((b, clause))
        links[b].append((a, clause))
    seen, groups = set(), []
    for edge in links:
        if edge in seen:
            continue
        seen.add(edge)
        queue, component, used = deque([edge]), [], set()
        while queue:
            current = queue.popleft()
            component.append(current)
            for neighbor, clause in links[current]:
                used.add(clause)
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append(neighbor)
        groups.append((tuple(sorted(component)), tuple(sorted(used))))
    return groups


def consequences(model, groups):
    """Only use distinct named glyphs for geometric deductions."""
    wedges = set()
    for edges, used in groups:
        observed = [edge for edge in edges if model.start not in edge]
        loops = [(a, b) for a, b in observed if a == b]
        nonloops = [(a, b) for a, b in observed if a != b]
        if loops and nonloops:
            return ['zero', list(used), [*loops[0], *nonloops[0]]], ()
        graph = defaultdict(set)
        for a, b in nonloops:
            graph[a].add(b)
            graph[b].add(a)
        for vertex, neighbors in sorted(graph.items()):
            if len(neighbors) > 2:
                return ['star', list(used), [vertex, *sorted(neighbors)[:3]]], ()
            if len(neighbors) == 2:
                a, b = sorted(neighbors)
                wedges.add((a, vertex, b))
        passed = set()
        for vertex in graph:
            if vertex in passed:
                continue
            trail, previous, current = [], None, vertex
            while current not in passed:
                passed.add(current)
                trail.append(current)
                candidates = graph[current] - {previous}
                if not candidates:
                    break
                previous, current = current, min(candidates)
                if current == vertex and len(trail) < model.prime:
                    return ['cycle', list(used), trail], ()
    return None, tuple(sorted(wedges))


def wedge_row(wedge, prime):
    a, center, b = wedge
    row = {}
    for key, coefficient in ((a, 1), (center, -2), (b, 1)):
        add_scaled(row, {key: 1}, coefficient, prime)
    return row


def graph_certificate_edges(model, used):
    """Rebuild the claimed subset as an equality table by repeated set merging."""
    groups = []
    assert len(set(used)) == len(used)
    for index in used:
        assert 0 <= index < len(model.clauses)
        edge_set = {model.steps[i].edge for i in model.clauses[index]}
        unmatched = []
        for group in groups:
            if group & edge_set:
                edge_set |= group
            else:
                unmatched.append(group)
        groups = [*unmatched, edge_set]
    assert len(groups) == 1
    return groups[0]


def check_geometric(model, certificate):
    kind, used, vertices = certificate
    assert all(v in model.cards for v in vertices)
    edges = graph_certificate_edges(model, used)
    if kind == 'zero':
        a, b, c, d = vertices
        assert a == b and c < d and (a, b) in edges and (c, d) in edges
        return
    assert len(set(vertices)) == len(vertices)
    if kind == 'star':
        center, *leaves = vertices
        assert len(leaves) == 3
        required = [(center, leaf) for leaf in leaves]
    else:
        assert kind == 'cycle' and 3 <= len(vertices) < model.prime
        required = list(zip(vertices, vertices[1:] + vertices[:1]))
    assert all(tuple(sorted(edge)) in edges for edge in required)


def independent_wedges(model):
    """Rebuild unsigned components by closure and enumerate centered triples."""
    groups = []
    for i, j in model.clauses:
        incoming = {model.steps[i].edge, model.steps[j].edge}
        rest = []
        for group in groups:
            if incoming & group:
                incoming |= group
            else:
                rest.append(group)
        groups = [*rest, incoming]
    wedges = set()
    for group in groups:
        neighbors = defaultdict(list)
        for a, b in group:
            if a != b and model.start not in (a, b):
                neighbors[a].append(b)
                neighbors[b].append(a)
        for center, adjacent in neighbors.items():
            wedges.update((a, center, b) for a, b in combinations(sorted(adjacent), 2))
    return tuple(sorted(wedges))
