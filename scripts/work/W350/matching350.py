"""Maximum-weight perfect matching with independently checkable bounds."""

from itertools import combinations
from time import process_time


def canonical(pairs):
    return sorted(tuple(sorted(pair)) for pair in pairs)


def value(weights, pairs):
    return sum(weights[a][b] for a, b in pairs)


def greedy(weights, vertices):
    used = set()
    pairs = []
    for a, b in sorted(combinations(vertices, 2), key=lambda pair: (-weights[pair[0]][pair[1]], pair)):
        if a not in used and b not in used:
            pairs.append((a, b))
            used.update((a, b))
    assert len(used) == len(vertices)
    return canonical(pairs)


def assignment(weights, vertices):
    """Min-cost assignment on the negative weights, excluding self edges."""
    size = len(vertices)
    strength = max(abs(weights[a][b]) for a in vertices for b in vertices)
    diagonal = (2 * size + 1) * (strength + 1)
    cost = [[-weights[a][b] if a != b else diagonal for b in vertices] for a in vertices]
    u, v = [0] * (size + 1), [0] * (size + 1)
    column_to_row = [0] * (size + 1)
    previous_column = [0] * (size + 1)
    infinity = 10 * (size + 1) * diagonal
    for row in range(1, size + 1):
        column_to_row[0] = row
        current = 0
        slacks = [infinity] * (size + 1)
        used = [False] * (size + 1)
        while True:
            used[current] = True
            search_row = column_to_row[current]
            delta, entering = infinity, 0
            for col in range(1, size + 1):
                if used[col]:
                    continue
                slack = cost[search_row - 1][col - 1] - u[search_row] - v[col]
                if slack < slacks[col]:
                    slacks[col] = slack
                    previous_column[col] = current
                if slacks[col] < delta:
                    delta, entering = slacks[col], col
            assert entering
            for col in range(size + 1):
                if used[col]:
                    u[column_to_row[col]] += delta
                    v[col] -= delta
                else:
                    slacks[col] -= delta
            current = entering
            if column_to_row[current] == 0:
                break
        while current:
            old = previous_column[current]
            column_to_row[current] = column_to_row[old]
            current = old

    mapping = {vertices[row - 1]: vertices[col - 1] for col, row in enumerate(column_to_row[1:], 1)}
    assert all(a != b for a, b in mapping.items())
    assert sum(weights[a][b] for a, b in mapping.items()) == -sum(u[1:]) - sum(v[1:])
    return mapping, u[1:], v[1:]


def decompose(mapping):
    seen = set()
    cycles = []
    for vertex in sorted(mapping):
        if vertex in seen:
            continue
        cycle = []
        while vertex not in seen:
            cycle.append(vertex)
            seen.add(vertex)
            vertex = mapping[vertex]
        assert vertex == cycle[0]
        cycles.append(cycle)
    return cycles


def round_cycles(weights, cycles):
    pairs, unmatched = [], []
    for cycle in cycles:
        if len(cycle) % 2:
            unmatched.extend(cycle)
            continue
        first = canonical(zip(cycle[::2], cycle[1::2]))
        second = canonical(zip(cycle[1::2], cycle[2::2] + cycle[:1]))
        pairs.extend(min((first, second), key=lambda match: (-value(weights, match), match)))
    return canonical(pairs + greedy(weights, sorted(unmatched)))


class SearchCap(RuntimeError):
    pass


def matching(weights, cpu_cap=4.0, node_cap=20_000):
    begin = process_time()
    universe = tuple(range(len(weights)))
    incumbent = greedy(weights, universe)
    best = value(weights, incumbent)
    nodes = solves = 0

    def offer(prefix, tail, prefix_score):
        nonlocal best, incumbent
        score = prefix_score + value(weights, tail)
        if score > best:
            best, incumbent = score, canonical(prefix + tail)

    def visit(vertices, prefix, prefix_score):
        nonlocal nodes, solves
        if nodes >= node_cap or process_time() - begin >= cpu_cap:
            raise SearchCap
        nodes += 1
        if not vertices:
            offer(prefix, [], prefix_score)
            return ["empty"]
        row_bound = sum(max(weights[a][b] for b in vertices if b != a) for a in vertices) // 2
        if prefix_score + row_bound <= best:
            return ["row"]

        directed, u, v = assignment(weights, vertices)
        solves += 1
        dual_bound = (-sum(u) - sum(v)) // 2
        if prefix_score + dual_bound <= best:
            return ["dual", u, v]

        cycles = decompose(directed)
        offer(prefix, round_cycles(weights, cycles), prefix_score)
        if prefix_score + dual_bound <= best:
            return ["dual", u, v]

        odd = [sorted(cycle) for cycle in cycles if len(cycle) % 2]
        assert odd
        branch = min(odd, key=lambda cycle: (len(cycle), cycle))[0]
        choices = sorted((b for b in vertices if b != branch), key=lambda b: (-weights[branch][b], b))
        children = []
        for partner in choices:
            remaining = tuple(a for a in vertices if a != branch and a != partner)
            child = visit(remaining, prefix + [(branch, partner)], prefix_score + weights[branch][partner])
            children.append([partner, child])
        return ["split", branch, children]

    try:
        proof = visit(universe, [], 0)
    except SearchCap:
        proof = None
    return {"pairs": incumbent, "objective": best, "proof": proof, "nodes": nodes,
            "assignments": solves, "cpu_seconds": process_time() - begin}
