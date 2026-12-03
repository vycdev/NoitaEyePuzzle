"""Resolve hidden Parker letter ranks from a supplied state chart."""

from itertools import combinations
from time import process_time


def rotate(mask, offset, p):
    return ((mask << offset) | (mask >> (p - offset))) & ((1 << p) - 1)


def mask_values(mask):
    while mask:
        value = mask & -mask
        yield value.bit_length() - 1
        mask ^= value


def difference_witness(rows, ranks, p):
    triples = {
        ((ranks[b] - s) % p, (t - s) % p, (t - ranks[b]) % p)
        for s, b, t in rows
    }
    return (
        len(ranks) == len(set(ranks.values()))
        and all(len({triple[i] for triple in triples}) == len(triples) for i in range(3))
    )


def signed_components(rows, p):
    incident = {b: [] for _, b, _ in rows}
    previous = {}
    for i, (s, b, t) in enumerate(rows):
        increment = (t - s) % p
        earlier, x, a = previous.setdefault(increment, (i, s, b))
        if earlier != i:
            offset = (s - x) % p
            incident[a].append((b, offset))
            incident[b].append((a, -offset))

    potentials, component_of = {}, {}
    components = []
    for root in sorted(incident):
        if root in potentials:
            continue
        potentials[root] = 0
        component_of[root] = len(components)
        pending = [root]
        members = [root]
        while pending:
            label = pending.pop()
            for neighbor, delta in incident[label]:
                value = (potentials[label] + delta) % p
                if neighbor in potentials:
                    if value != potentials[neighbor]:
                        return None, "increment_cycle"
                else:
                    potentials[neighbor] = value
                    component_of[neighbor] = len(components)
                    members.append(neighbor)
                    pending.append(neighbor)
        components.append(members)

    differences = [{} for _ in components]
    for s, b, t in rows:
        d = (potentials[b] - s) % p
        increment = (t - s) % p
        target = differences[component_of[b]]
        assert target.setdefault(increment, d) == d
    patterns = []
    for members, relative in zip(components, differences):
        ranks = {potentials[b] for b in members}
        ds = set(relative.values())
        zs = {(increment - d) % p for increment, d in relative.items()}
        if len(ranks) != len(members) or len(ds) != len(relative) or len(zs) != len(relative):
            return None, "within_component_collision"
        patterns.append((ranks, ds, zs))
    return (components, potentials, patterns), None


def cross_masks(patterns, p):
    masks = {}
    for i, j in combinations(range(len(patterns)), 2):
        a, b = patterns[i], patterns[j]
        shifts = {(u - v) % p for k in (0, 1) for u in a[k] for v in b[k]}
        shifts.update((v - u) % p for u in a[2] for v in b[2])
        masks[i, j] = sum(1 << r for r in shifts)
        masks[j, i] = sum(1 << (-r % p) for r in shifts)
    return masks


class Limit(Exception):
    """Stop the finite rank search while retaining any verified assignments."""


def seek_ranks(rows, p, solution_limit, node_limit, deadline):
    graph, reason = signed_components(rows, p)
    if graph is None:
        return {"solutions": [], "closed": True, "reason": reason, "nodes": 0}
    components, potential, patterns = graph
    forbidden = cross_masks(patterns, p)
    domain = (1 << p) - 1
    results = []
    nodes = 0
    chosen = {0: 0}

    def search(remaining):
        nonlocal nodes
        if nodes >= node_limit or process_time() >= deadline:
            raise Limit
        nodes += 1
        if not remaining:
            ranks = {
                name: (potential[name] + chosen[i]) % p
                for i, labels in enumerate(components) for name in labels
            }
            assert ranks[min(ranks)] == 0 and difference_witness(rows, ranks, p)
            results.append(ranks)
            if len(results) >= solution_limit:
                raise Limit
            return
        best_size = p + 1
        for i in remaining:
            places = domain
            for j, offset in chosen.items():
                places &= ~rotate(forbidden[j, i], offset, p)
            if not places:
                return
            size = bin(places).count("1")
            if size < best_size:
                vertex, valid, best_size = i, places, size
        later = tuple(i for i in remaining if i != vertex)
        for offset in mask_values(valid):
            chosen[vertex] = offset
            search(later)
        del chosen[vertex]

    try:
        search(tuple(range(1, len(components))))
    except Limit:
        closed = False
    else:
        closed = True
    return {
        "solutions": results, "closed": closed, "nodes": nodes,
        "components": [len(group) for group in components], "reason": "offset_search",
    }
