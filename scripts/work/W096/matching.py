"""Reversible edge completion for a fixed alphabet of glyph flips."""

import random
import time


def prepare(states, observed, flips, bias, modulus):
    indices = {state: i for i, state in enumerate(states)}
    mandatory = [dict() for _ in flips]
    for (source, glyph), target in observed.items():
        mandatory[glyph][indices[source]] = indices[target]
    optional = []
    for glyph, flip in enumerate(flips):
        fixed = mandatory[glyph]
        used = fixed.keys() | set(fixed.values())
        assert len(used) == 2 * len(fixed)
        candidates = {}
        for u, (residue, bit) in enumerate(states):
            v = indices.get(((residue + glyph - bias) % modulus, bit ^ flip))
            if u in fixed:
                assert v == fixed[u]
            if v is not None and u != v and u not in used and v not in used:
                candidates[u] = v
        optional.append(candidates)
    return mandatory, optional


def components(candidates):
    """Order the candidate edges by following their vertices along each component."""
    roots = candidates.keys() - set(candidates.values())
    unseen = set(candidates)
    for start in [*sorted(roots), *sorted(candidates)]:
        if start not in unseen:
            continue
        path = []
        u = start
        while u in unseen:
            unseen.remove(u)
            path.append(u)
            u = candidates[u]
        yield path, u == start


def best_path(path, weights):
    best = [0, 0]
    for i, u in enumerate(path):
        best.append(max(best[-1], best[-2] + weights[u]))
    selected = []
    i = len(path)
    while i:
        if best[i + 1] > best[i]:
            selected.append(path[i - 1])
            i = max(0, i - 2)
        else:
            i -= 1
    return best[-1], selected


def best_matching(parts, weights):
    count = 0
    selected = []
    for path, is_cycle in parts:
        if is_cycle:
            no_first = best_path(path[1:], weights)
            inner_score, inner = best_path(path[2:-1], weights)
            first = (inner_score + weights[path[0]], [path[0], *inner])
            score, edges = max(no_first, first)
        else:
            score, edges = best_path(path, weights)
        count += score
        selected.extend(edges)
    return count, selected


def table_rows(states, selected):
    return sorted([*states[u], glyph, *states[v]]
                  for glyph, edges in enumerate(selected) for u, v in edges.items())


def improve(states, prepared, goal, deadline, seeds=(96001, 96002), sweeps=8):
    """Coordinate updates on exact per-label matching subproblems."""
    mandatory, optional = prepared
    parts = [list(components(edges)) for edges in optional]
    best = 0
    for seed in seeds:
        rng = random.Random(seed)
        order = list(range(len(mandatory)))
        selected = [dict(edges) for edges in mandatory]
        degrees = [0] * len(states)
        for edges in selected:
            for u in edges:
                degrees[u] += 1
        if max(degrees) > goal:
            return None, best
        for _ in range(sweeps):
            rng.shuffle(order)
            for glyph in order:
                if time.process_time() >= deadline:
                    return None, best
                previous = selected[glyph].keys() - mandatory[glyph].keys()
                for u in previous:
                    degrees[u] -= 1
                weights = [max(0, 2 * (goal - count) - 1) for count in degrees]
                _, chosen = best_matching(parts[glyph], weights)
                selected[glyph] = {**mandatory[glyph], **{u: optional[glyph][u] for u in chosen}}
                for u in chosen:
                    degrees[u] += 1
            best = max(best, min(degrees))
            if min(degrees) >= goal:
                degrees = [0] * len(states)
                for edges in mandatory:
                    for u in edges:
                        degrees[u] += 1
                trimmed = [dict(edges) for edges in mandatory]
                for glyph, edges in enumerate(selected):
                    for u in edges.keys() - mandatory[glyph].keys():
                        if degrees[u] < goal:
                            trimmed[glyph][u] = edges[u]
                            degrees[u] += 1
                assert all(count == goal for count in degrees)
                return table_rows(states, trimmed), best
    return None, best


def exact(states, prepared, goal, deadline, node_cap=float('inf')):
    """Branch on edge inclusion with row quotas and per-glyph endpoint conflicts."""
    mandatory, optional = prepared
    edges = [(glyph, u, v) for glyph, choices in enumerate(optional)
             for u, v in sorted(choices.items())]
    count = len(states)
    source_masks = [0] * count
    by_endpoint = {}
    for i, (glyph, u, v) in enumerate(edges):
        source_masks[u] |= 1 << i
        for endpoint in (u, v):
            key = glyph, endpoint
            by_endpoint[key] = by_endpoint.get(key, 0) | (1 << i)
    blocks = [by_endpoint[glyph, u] | by_endpoint[glyph, v] for glyph, u, v in edges]
    residual = [goal] * count
    for choices in mandatory:
        for u in choices:
            residual[u] -= 1
    visited = 0

    def propagate(available, need, chosen):
        while True:
            changed = False
            row_options = []
            for u, left in enumerate(need):
                choices = available & source_masks[u]
                n = bin(choices).count('1') if choices else 0
                if left < 0 or left > n:
                    return None
                if left and left == n:
                    for i in bit_indices(choices):
                        available &= ~blocks[i]
                    chosen |= choices
                    need[u] = 0
                    changed = True
                elif not left:
                    available &= ~choices
                else:
                    row_options.append((n - left, u, choices))
            if not changed:
                return available, need, chosen, row_options

    # Each pending item references its position in the proof list. Child slots of
    # an UNSAT branch record both choices and are replayable by the literal checker.
    proof = [None]
    pending = [((1 << len(edges)) - 1, residual, 0, 0)]
    while pending:
        if visited >= node_cap or time.process_time() >= deadline:
            return {'status': 'UNKNOWN', 'nodes': visited}
        available, need, chosen, proof_slot = pending.pop()
        visited += 1
        propagated = propagate(available, need, chosen)
        if propagated is None:
            continue
        available, need, chosen, row_options = propagated
        if not row_options:
            selected = [dict(rows) for rows in mandatory]
            for i in bit_indices(chosen):
                glyph, u, v = edges[i]
                selected[glyph][u] = v
            return {'status': 'SAT', 'nodes': visited, 'rows': table_rows(states, selected)}
        _, u, choices = min(row_options)
        i = (choices & -choices).bit_length() - 1
        yes, no = len(proof), len(proof) + 1
        proof[proof_slot] = [*edges[i], yes, no]
        proof.extend((None, None))
        take = need.copy()
        take[u] -= 1
        pending.append((available & ~(1 << i), need, chosen, no))
        pending.append((available & ~blocks[i], take, chosen | (1 << i), yes))
    return {'status': 'UNSAT', 'nodes': visited, 'proof': proof}


def bit_indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit
