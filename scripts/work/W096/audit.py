"""Separate prefix, edge and contradiction checks for the W096 screen."""

from collections import Counter, defaultdict
from itertools import combinations


def replay(states, rows, words, modulus, bias, goal=None, required=None, flips=None, resets=None):
    states = set(states)
    outgoing, incoming = {}, {}
    degrees = Counter()
    found_flips = {}
    for r, bit, glyph, new_r, new_bit in rows:
        source, target = (r, bit), (new_r, new_bit)
        assert source in states and target in states
        assert (new_r - r + bias) % modulus == glyph
        assert (source, glyph) not in outgoing and (target, glyph) not in incoming
        change = (new_bit + bit) % 2
        key = glyph if flips is not None else (r, glyph)
        assert found_flips.setdefault(key, change) == change
        if flips is not None:
            assert 0 <= glyph < len(flips) and change == flips[glyph]
        outgoing[source, glyph] = target
        incoming[target, glyph] = source
        degrees[source] += 1
    assert not outgoing.keys() & incoming.keys()
    if goal is not None:
        assert all(degrees[state] == goal for state in states)
    if required is not None:
        assert all(outgoing[key] == value for key, value in required.items())
    if resets is None:
        resets = [(0, 0)] * len(words)
    assert len(resets) == len(words)
    reached = set(resets)
    for word, state in zip(words, resets):
        reached.add(state)
        residue, bit = state
        for i, glyph in enumerate(word, 1):
            state = outgoing[state, glyph]
            reached.add(state)
            residue += glyph
            assert state[0] == (residue - i * bias) % modulus
            if flips is not None:
                bit += flips[glyph]
                assert state[1] == bit % 2
    return {'states': len(states), 'edges': len(outgoing), 'steps': sum(map(len, words)),
            'reached': len(reached), 'degrees': dict(Counter(degrees[s] for s in states))}


def equations(graph, conflicts, ties):
    """Reconstruct equation supports using label counts of literal prefixes."""
    prefixes, residues, _ = graph
    odd = [{glyph for glyph, count in Counter(word).items() if count % 2} for word in prefixes]
    split = {residues[u] for u, _ in conflicts}
    equations = [(odd[u] ^ odd[v], 1, (u, v)) for u, v in sorted(conflicts)]
    if ties:
        first = {}
        for u, residue in enumerate(residues):
            if residue not in split:
                v = first.setdefault(residue, u)
                if u != v:
                    equations.append((odd[u] ^ odd[v], 0, (v, u)))
    return equations


def xor_contradiction(equations, receipt):
    terms, rhs = set(), 0
    rows = receipt['xor_rows']
    assert receipt['equations'] == len(equations)
    assert len(set(rows)) == len(rows)
    for row in rows:
        assert 0 <= row < len(equations)
        variables, value, _ = equations[row]
        terms.symmetric_difference_update(variables)
        rhs = (rhs + value) % 2
    assert not terms and rhs == 1


def literal_options(states, observed, flips, bias, modulus):
    """Find candidates by inspecting target slots and explicit occupied endpoints."""
    groups = defaultdict(list)
    ids = {state: i for i, state in enumerate(states)}
    for target, (r, bit) in enumerate(states):
        groups[r].append((target, bit))
    forced = defaultdict(set)
    for (source, glyph), target in observed.items():
        forced[glyph].update((ids[source], ids[target]))
    edges = set()
    for glyph, flip in enumerate(flips):
        for source, (r, bit) in enumerate(states):
            for target, new_bit in groups[(r + glyph - bias) % modulus]:
                if (bit + new_bit) % 2 != flip or target == source:
                    continue
                if source not in forced[glyph] and target not in forced[glyph]:
                    edges.add((glyph, source, target))
    return edges


def endpoint_average(state_count, label_count):
    # Each edge consumes two different endpoints for its label. Count all such
    # incidences first and then divide by the number of source rows.
    endpoints_used_at_most = state_count - state_count % 2
    return label_count * endpoints_used_at_most // (2 * state_count)


def bounds(states, observed, flips, bias, modulus):
    options = literal_options(states, observed, flips, bias, modulus)
    ids = {state: i for i, state in enumerate(states)}
    forced_from = Counter(ids[source] for source, _ in observed)
    available_from = Counter(source for _, source, _ in options)
    max_row = [forced_from[u] + available_from[u] for u in range(len(states))]
    adjacency = defaultdict(set)
    for glyph, source, target in options:
        adjacency[glyph, source].add(target)
        adjacency[glyph, target].add(source)
    untouched = set(adjacency)
    edge_bound = len(observed)
    while untouched:
        glyph, endpoint = untouched.pop()
        queue = [endpoint]
        count = 0
        for u in queue:
            count += 1
            for v in adjacency[glyph, u]:
                if (glyph, v) in untouched:
                    untouched.remove((glyph, v))
                    queue.append(v)
        edge_bound += count // 2
    return {'total_edge_bound': edge_bound, 'averaged_degree_bound': edge_bound // len(states),
            'row_degree_bound': min(max_row), 'row_degree_bound_states':
                [state for state, maximum in zip(states, max_row) if maximum == min(max_row)],
            'overfull_mandatory': max(forced_from.values(), default=0), 'optional_edges': len(options)}


def literal_completion(states, observed, flips, bias, modulus, goal):
    """Tiny oracle that tries complete row choices and checks endpoint sets."""
    optional = literal_options(states, observed, flips, bias, modulus)
    ids = {state: i for i, state in enumerate(states)}
    used = defaultdict(set)
    for (source, glyph), target in observed.items():
        used[glyph].update((ids[source], ids[target]))
    n = Counter(source for source, _ in observed)
    choices = []
    for u, state in enumerate(states):
        deficit = goal - n[state]
        if deficit < 0:
            return False, 0
        choices.append(list(combinations(sorted(edge for edge in optional if edge[1] == u), deficit)))
    choices.sort(key=len)
    trials = 0

    def search(depth):
        nonlocal trials
        if depth == len(choices):
            return True
        for row in choices[depth]:
            trials += 1
            if any(u in used[glyph] or v in used[glyph] for glyph, u, v in row):
                continue
            for glyph, u, v in row:
                used[glyph].update((u, v))
            if search(depth + 1):
                return True
            for glyph, u, v in row:
                used[glyph].difference_update((u, v))
        return False

    return search(0), trials


def check_edge_proof(proof, states, observed, flips, bias, modulus, goal):
    """Replay both branches and check contradiction leaves by endpoint scanning."""
    optional = literal_options(states, observed, flips, bias, modulus)
    remaining = [goal - sum(source == state for source, _ in observed) for state in states]
    steps = 0

    def drop(edges, taken):
        glyph, u, v = taken
        return {edge for edge in edges if edge[0] != glyph or not {u, v}.intersection(edge[1:])}

    pending = [(0, optional, remaining)]
    while pending:
        slot, available, need = pending.pop()
        steps += 1
        while True:
            rows = defaultdict(set)
            for edge in available:
                rows[edge[1]].add(edge)
            if any(quota < 0 or len(rows[u]) < quota for u, quota in enumerate(need)):
                break
            forced = next((u for u, quota in enumerate(need) if quota == len(rows[u]) and quota), None)
            if forced is not None:
                for edge in rows[forced]:
                    available = drop(available, edge)
                need[forced] = 0
                continue
            allowed = {edge for edge in available if need[edge[1]] > 0}
            record = proof[slot]
            assert record is not None
            glyph, source, target, yes, no = record
            edge = (glyph, source, target)
            assert edge in allowed and slot < yes < no < len(proof)
            include = need.copy()
            include[source] -= 1
            pending.append((yes, drop(allowed, edge), include))
            pending.append((no, allowed - {edge}, need))
            break
    return steps
