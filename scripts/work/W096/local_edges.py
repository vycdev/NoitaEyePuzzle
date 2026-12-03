"""Reversible completion with a flip for each departure residue and glyph."""

from itertools import combinations
import random
import time

from matching import table_rows


def blocks(states, observed, bias, modulus, label_count, fixed_flips=None, minimum=None):
    indices = {state: u for u, state in enumerate(states)}
    by_residue = [[] for _ in range(modulus)]
    for u, (r, bit) in enumerate(states):
        by_residue[r].append((u, bit))
    essential = [[set() for _ in range(modulus)] for _ in range(label_count)]
    for (source, glyph), target in observed.items():
        essential[glyph][source[0]].add((indices[source], indices[target]))
    setups = []
    for glyph in range(label_count):
        shift = (glyph - bias) % modulus
        menus = []
        for r, group in enumerate(by_residue):
            target_r = (r + shift) % modulus
            required = essential[glyph][r]
            floor = minimum.get((r, glyph), 0) if minimum is not None else 0
            flips = (0, 1) if fixed_flips is None else (fixed_flips[r][glyph],)
            choices = set()
            for flip in flips:
                available = [(u, v) for u, bit in group for v, tbit in by_residue[target_r]
                             if u != v and bit ^ tbit == flip]
                for n in range(floor, len(available) + 1):
                    for subset in combinations(available, n):
                        if not required.issubset(subset):
                            continue
                        left = sum(1 << states[u][1] for u, _ in subset)
                        right = sum(1 << states[v][1] for _, v in subset)
                        if shift or not left & right:
                            choices.add((left, right, subset))
            assert choices
            menus.append(sorted(choices))
        setups.append((shift, menus))
    return setups


def maximum(glyph_setup, weights):
    """Choose one block per residue, with each destination free of the next departure."""
    shift, menus = glyph_setup
    counts = [[sum(weights[u] for u, _ in edges) for _, _, edges in options] for options in menus]
    modulus = len(menus)
    if not shift:
        selected = [max(range(len(row)), key=row.__getitem__) for row in counts]
        return (sum(row[i] for row, i in zip(counts, selected)),
                {u: v for menu, i in zip(menus, selected) for u, v in menu[i][2]})

    cycle = [(t * shift) % modulus for t in range(modulus)]
    assert len(set(cycle)) == modulus
    best = -1
    chosen = None
    for init, (start_mask, _, _) in enumerate(menus[0]):
        dp = [-1] * len(menus[0])
        dp[init] = counts[0][init]
        parents = []
        for r, s in zip(cycle, cycle[1:]):
            next_dp = [-1] * len(menus[s])
            parent = [-1] * len(menus[s])
            for i, (_, arrivals, _) in enumerate(menus[r]):
                if dp[i] < 0:
                    continue
                for j, (departures, _, _) in enumerate(menus[s]):
                    score = dp[i] + counts[s][j]
                    if not arrivals & departures and score > next_dp[j]:
                        next_dp[j], parent[j] = score, i
            dp = next_dp
            parents.append(parent)
        for j, (_, arrivals, _) in enumerate(menus[cycle[-1]]):
            if dp[j] <= best or arrivals & start_mask:
                continue
            best = dp[j]
            indices = [j]
            for row in reversed(parents):
                indices.append(row[indices[-1]])
            assert indices[-1] == init
            chosen = dict(zip(cycle, reversed(indices)))
    assert chosen is not None
    return best, {u: v for r in cycle for u, v in menus[r][chosen[r]][2]}


def complete(states, observed, bias, modulus, label_count, goal, deadline, fixed_flips=None, sweeps=8):
    setups = blocks(states, observed, bias, modulus, label_count, fixed_flips)
    unit_weight_max = sum(maximum(setup, [1] * len(states))[0] for setup in setups)
    upper = unit_weight_max // len(states)
    evidence = {'edge_upper_bound': unit_weight_max, 'averaged_degree_bound': upper}
    if upper < goal:
        return dict(evidence, status='UNSAT_FOR_FIXED_PARTITION')
    ids = {state: u for u, state in enumerate(states)}
    required = [dict() for _ in setups]
    for (source, c), target in observed.items():
        required[c][ids[source]] = ids[target]
    best = 0
    for seed in (96001, 96002):
        rng = random.Random(seed)
        order = list(range(label_count))
        edges = [dict(row) for row in required]
        degrees = [0] * len(states)
        for row in edges:
            for u in row:
                degrees[u] += 1
        if max(degrees) > goal:
            return dict(evidence, status='UNSAT_FOR_FIXED_PARTITION', reason='mandatory_degree')
        for sweep in range(1, sweeps + 1):
            rng.shuffle(order)
            for c in order:
                if time.process_time() >= deadline:
                    return dict(evidence, status='UNKNOWN', reason='cpu_cap', best_floor=best)
                for u in edges[c]:
                    degrees[u] -= 1
                weights = [max(0, 2 * (goal - count) - 1) for count in degrees]
                score, edges[c] = maximum(setups[c], weights)
                assert score == sum(weights[u] for u in edges[c])
                assert required[c].items() <= edges[c].items()
                for u in edges[c]:
                    degrees[u] += 1
            best = max(best, min(degrees))
            if min(degrees) >= goal:
                selected = [dict(row) for row in required]
                degrees = [0] * len(states)
                for row in required:
                    for u in row:
                        degrees[u] += 1
                for c, row in enumerate(edges):
                    for u, v in row.items():
                        if u not in selected[c] and degrees[u] < goal:
                            selected[c][u] = v
                            degrees[u] += 1
                assert all(count == goal for count in degrees)
                return dict(evidence, status='SAT', seed=seed, sweeps=sweep, best_floor=best,
                            rows=table_rows(states, selected))
    return dict(evidence, status='UNKNOWN', reason='sweep_cap', best_floor=best)
