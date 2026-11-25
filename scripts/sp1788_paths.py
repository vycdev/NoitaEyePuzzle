"""Local reader evidence from exact signed card paths through proposed move rows."""

from collections import Counter, defaultdict
from itertools import combinations
from math import sqrt

import numpy as np

from jl1778_signal import N, SURVIVAL, shared_depth

HORIZON = 24
LEARN_HORIZON = 12
IDENTITY = np.arange(N, dtype=np.int16)


def observations(packet):
    """Deduplicate copies of one physical observation at a common history."""
    text, cipher = packet["crib"], packet["ciphertext"]
    groups = {}
    for m, (letters, glyphs) in enumerate(zip(text, cipher, strict=True)):
        history = ()
        for t, (letter, glyph) in enumerate(zip(letters, glyphs, strict=True)):
            groups.setdefault((history, letter, glyph), (m, t, letter, glyph))
            history += (letter,)
    return tuple(groups.values())


def pairs(packet):
    """Return both endpoint clocks and all directed nonidentity edges up to the horizon."""
    text = packet["crib"]
    depths = [[shared_depth(a, b) for b in text] for a in text]
    for (m, t, a, g), (k, u, b, z) in combinations(observations(packet), 2):
        common = min(t, u, depths[m][k])
        if t + u - 2 * common > HORIZON:
            continue
        up = [(text[m][i], i + 1, -1) for i in range(t - 1, common - 1, -1) if text[m][i]]
        down = [(text[k][i], i + 1, 1) for i in range(common, u) if text[k][i]]
        yield a, b, t, u, g == z, t + u - 2 * common, tuple(up + down)


def map_forward(inverse_rows):
    """Convert the encoder's destination-to-source rows to card movement maps."""
    reverse = np.asarray(inverse_rows, dtype=np.int16)
    return np.stack((reverse, np.argsort(reverse, axis=1).astype(np.int16)))


def forced_edge(start, end, clock, direction):
    """Required forward edge when this is the only move on the signed path."""
    first, last = (start - clock) % N, (end - clock) % N
    return (first, last) if direction == 1 else (last, first)


def audit(packet, key, paths):
    """Check the exact rules against true rows, including reverse trie branches."""
    sites = packet["sites"]
    moves = map_forward(key["T"])
    counts = Counter()
    for a, b, t, u, equal, distance, hops in paths:
        start, end = (sites[a] + t) % N, (sites[b] + u) % N
        card = start
        touched = 0
        for row, clock, direction in hops:
            slot = (card - clock) % N
            moved = int(moves[int(direction == 1), row, slot])
            touched += moved != slot
            card = (moved + clock) % N
        assert (card == end) == equal, (a, b, t, u, distance, hops)
        if not hops:
            assert (start == end) == equal
            counts["identity_checks"] += 1
        if len(hops) == 1:
            row, clock, direction = hops[0]
            source, destination = forced_edge(start, end, clock, direction)
            assert (int(moves[1, row, source]) == destination) == equal
            counts["one_move_checks"] += 1
            counts["one_move_forced_nonidentity"] += equal and source != destination
        if equal and start != end:
            assert touched > 0
            counts["required_touch_checks"] += 1
        if equal and touched == 1:
            supporting = [moves[1, row, source] == destination
                          for row, clock, direction in hops
                          for source, destination in [forced_edge(start, end, clock, direction)]]
            assert any(supporting)
            counts["single_touch_witness_checks"] += 1
        counts["all_endpoint_checks"] += 1
        counts["equal_glyph_checks"] += equal
        counts["reverse_branch_checks"] += any(hop[2] < 0 for hop in hops)
    return dict(counts)


def learn_moves(paths, sites, withheld):
    """Vote for concrete edges using only other letters' observed endpoints.

    A non-pure same-card path with exactly one touch implies one of these
    specific edges. Repeated support lets us propose sparse legal rows. Votes
    are soft because fitted peers can be wrong and paths can have many touches.
    """
    weight = defaultdict(Counter)
    votes = defaultdict(Counter)
    avoid = defaultdict(Counter)
    for a, b, t, u, equal, distance, hops in paths:
        if withheld in (a, b) or not hops or distance > LEARN_HORIZON:
            continue
        start, end = (sites[a] + t) % N, (sites[b] + u) % N
        if len(hops) == 1 and not equal and start != end:
            row, clock, direction = hops[0]
            avoid[row][forced_edge(start, end, clock, direction)] += 1
        if len(hops) == 1 and equal and start == end:
            row, clock, direction = hops[0]
            avoid[row][((start - clock) % N, None)] += 1
        if not equal or start == end:
            continue
        edges = {(row, *forced_edge(start, end, clock, direction)) for row, clock, direction in hops}
        for row, source, destination in edges:
            edge = source, destination
            votes[row][edge] += 1
            weight[row][edge] += 2.0 if len(hops) == 1 else 1 / sqrt(len(hops))

    forward = np.tile(IDENTITY, (len(sites), 1))
    confidence = np.zeros(len(sites))
    enabled = np.zeros(len(sites), dtype=bool)
    sizes = Counter()
    for row, weights in weight.items():
        penalties = avoid[row]

        def grade(edge):
            source, _ = edge
            return weights[edge] - 1.5 * (penalties[edge] + penalties[source, None])

        edges = sorted(edge for edge in weights if (votes[row][edge] >= 2 or weights[edge] >= 2.0)
                       and grade(edge) > 0)
        if not edges:
            continue
        swaps = sorted({tuple(sorted(edge)) for edge in edges})
        options = []
        for a, b in swaps:
            chain = ((a, b), (b, a))
            value = sum(map(grade, chain))
            if value > 0:
                options.append((value - .18, chain))
        for (a, b), (c, d) in combinations(swaps, 2):
            if len({a, b, c, d}) == 4:
                chain = ((a, b), (b, a), (c, d), (d, c))
                options.append((sum(map(grade, chain)) - .36, chain))
        for a, b in edges:
            for c in range(N):
                if c in (a, b) or not (weights[b, c] or weights[c, a]):
                    continue
                chain = ((a, b), (b, c), (c, a))
                options.append((sum(map(grade, chain)) - .45, chain))
        if not options:
            continue
        strength, selected = max(options)
        if strength <= 0:
            continue
        for source, destination in selected:
            forward[row, source] = destination
        # An isolated inferred swap is a projection of a legal two-swap row.
        # Its second, unlocalized swap is represented by the frozen hazard.
        enabled[row] = True
        confidence[row] = min(.95, strength / (strength + .75))
        sizes["edges"] += len(selected)
        sizes["rows"] += 1
        sizes["partial_rows"] += len(selected) == 2
    move = np.stack((np.argsort(forward, axis=1).astype(np.int16), forward))
    return move, enabled, confidence, dict(sizes)


def corrections(paths, bank, letter, sites):
    """Exact finite path likelihoods under fixed proposed permutations plus a uniform hazard.

    The likelihood mixes the inferred path and pure advance using the weakest
    row confidence on that path. Unlocalized disturbances use the frozen
    uniform fallback. Subtract the frozen likelihood so pairs carry one term.
    """
    move, enabled, confidence, learned = learn_moves(paths, bank, letter)
    chosen = [p for p in paths if letter in p[:2] and any(enabled[hop[0]] for hop in p[-1])]
    if not chosen:
        return np.zeros(len(sites)), learned | {"scored_paths": 0}
    a, b, t, u, equal, _, hops = zip(*chosen, strict=True)
    a, b, t, u = (np.array(column, dtype=np.int16)[:, None] for column in (a, b, t, u))
    bank = np.asarray(bank, dtype=np.int16)
    sites = np.asarray(sites, dtype=np.int16)[None, :]
    start = (np.where(a == letter, sites, bank[a]) + t) % N
    end = (np.where(b == letter, sites, bank[b]) + u) % N
    length = np.array(list(map(len, hops)))
    reliability = np.array([min(confidence[r] for r, _, _ in path if enabled[r]) for path in hops])
    walk = start.copy()
    for i in range(int(length.max())):
        indices, rows, at, direction = [], [], [], []
        for j, path in enumerate(hops):
            if i < len(path):
                row, clock, step = path[i]
                if enabled[row]:
                    indices.append(j)
                    rows.append(row)
                    at.append(clock)
                    direction.append(int(step > 0))
        if indices:
            idx = np.asarray(indices, dtype=np.intp)
            at = np.asarray(at, dtype=np.int16)[:, None]
            slot = (walk[idx] - at) % N
            walked = move[np.asarray(direction)[:, None], np.asarray(rows)[:, None], slot]
            walk[idx] = (walked + at) % N
    survive = (SURVIVAL ** length)[:, None]
    background = (1 - survive) / N
    align, path_align = start == end, walk == end
    base_equal = background + survive * align
    c = reliability[:, None]
    path_equal = background + survive * ((1 - c) * align + c * path_align)
    equal = np.array(equal)[:, None]
    change = np.log(np.where(equal, path_equal, 1 - path_equal))
    change -= np.log(np.where(equal, base_equal, 1 - base_equal))
    return change.sum(axis=0), learned | {"scored_paths": len(chosen)}
