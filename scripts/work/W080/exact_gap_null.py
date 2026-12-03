"""Count exactly how often the fixed-core gap null can satisfy W080."""

import random
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction
from itertools import permutations
from time import perf_counter

from reset_clocks import START, distinct_comparisons, dump, marker_stats, read_inputs
from reset_followups import distinct_counts, open_gaps

MARKER = -1
RIGHT = -2
STATE_CAP = 1_000_000
TINY_SEED = 800814


class StateLimit(RuntimeError):
    pass


def last_marker_counts(values, marker, left, right):
    """Count legal sequences by the relative index of their last marker."""
    frequencies = Counter(values)
    marker_count = frequencies.pop(marker, 0)
    assert marker_count > 0
    right_kind = MARKER if right == marker else RIGHT
    right_count = frequencies.pop(right, 0)
    if left == marker:
        previous = MARKER
    elif left == right:
        previous = RIGHT
    else:
        previous = frequencies[left]

    count_hist = [0] * (1 + max(frequencies.values(), default=0))
    for amount in frequencies.values():
        count_hist[amount] += 1
    initial = marker_count, right_count, tuple(count_hist), previous
    size = len(values)
    visited = 0

    def track_state():
        nonlocal visited
        visited += 1
        if visited > STATE_CAP:
            raise StateLimit("gap count hit the visited-state cap")

    def moves(remaining_marker, remaining_right, hist, previous):
        if remaining_marker and previous != MARKER:
            yield (remaining_marker - 1, remaining_right, hist, MARKER), 1
        if remaining_right and previous != RIGHT:
            yield (remaining_marker, remaining_right - 1, hist, RIGHT), 1
        for amount in range(1, len(hist)):
            choices = hist[amount] - (previous == amount)
            if choices <= 0:
                continue
            next_hist = list(hist)
            next_hist[amount] -= 1
            if amount > 1:
                next_hist[amount - 1] += 1
            yield (remaining_marker, remaining_right, tuple(next_hist), amount - 1), choices

    @lru_cache(maxsize=None)
    def suffix(state):
        track_state()
        remaining_marker, remaining_right, histogram, previous = state
        assert remaining_marker == 0
        if not remaining_right and not any(histogram):
            return int(right is None or previous != right_kind)
        return sum(weight * suffix(after) for after, weight in moves(*state))

    totals = [0] * size
    pending = {initial: 1}
    for position in range(size):
        next_pending = defaultdict(int)
        for state, paths in pending.items():
            track_state()
            for after, weight in moves(*state):
                if after[0]:
                    next_pending[after] += weight * paths
                else:
                    totals[position] += weight * paths * suffix(after)
        pending = next_pending
    assert not pending
    return totals, visited


def marker_origin(body, sequence, gaps, endpoint, marker):
    frozen = set(range(START, endpoint))
    latest = None
    for start, stop in gaps:
        if start >= endpoint:
            break
        assert stop <= endpoint
        frozen.difference_update(range(start, stop))
        count = sequence[start:stop].count(marker)
        if count:
            latest = (body, "gap", start, stop)
    anchors = [pos for pos in frozen if sequence[pos] == marker]
    if anchors and (latest is None or max(anchors) >= latest[3]):
        anchor = max(anchors)
        return (body, "fixed", anchor, anchor + 1)
    return latest


def marker_constraints(bodies, gaps, endpoints, comparisons, label, stats):
    origins, seen_ages = {}, {}
    for name, endpoint in endpoints:
        sequence = bodies[name]
        origin = marker_origin(name, sequence, gaps[name], endpoint, label)
        origins[name, endpoint] = origin
        direct = next((pos for pos in range(endpoint - 1, START - 1, -1) if sequence[pos] == label), None)
        if origin is None:
            assert direct is None
            continue
        _, _, start, stop = origin
        witness = max(pos for pos in range(start, stop) if sequence[pos] == label)
        assert direct == witness
        seen_ages[name, endpoint] = endpoint - witness

    result = []
    observed_marked = []
    for left, right in comparisons:
        origin_l, origin_r = origins[left], origins[right]
        if origin_l is not None and origin_r is not None:
            result.append((origin_l, origin_r, right[1] - left[1]))
            observed_marked.append((left, right, seen_ages[left], seen_ages[right]))
    assert set(observed_marked) == set(stats["hits"] + stats["conflicts"])
    return result, observed_marked


def difference_components(equations):
    adjacency = defaultdict(list)
    for left, right, difference in equations:
        adjacency[left].append((right, difference))
        adjacency[right].append((left, -difference))
    components, unreached = [], set(adjacency)
    while unreached:
        root = min(unreached)
        coordinates = {root: 0}
        queue = [root]
        for node in queue:
            for other, change in adjacency[node]:
                value = coordinates[node] + change
                if other in coordinates:
                    if coordinates[other] != value:
                        return None
                    continue
                coordinates[other] = value
                queue.append(other)
        components.append(coordinates)
        unreached.difference_update(coordinates)
    return components


def gap_bounds(bodies, node, marker):
    name, kind, start, stop = node
    if kind == "fixed":
        return start, start
    count = bodies[name][start:stop].count(marker)
    return start + count - 1, stop - 1


def feasible_intervals(equations, bounds):
    # A separate difference-constraint check using both directions of each equality.
    anchor = None
    arcs = []
    for left, right, difference in equations:
        arcs.extend(((left, right, difference), (right, left, -difference)))
    for node, (lower, upper) in bounds.items():
        arcs.extend(((anchor, node, upper), (node, anchor, -lower)))
    distance = {node: 0 for node in [anchor] + list(bounds)}
    for _ in range(len(distance)):
        changed = False
        for source, target, weight in arcs:
            proposed = distance[source] + weight
            if proposed < distance[target]:
                distance[target] = proposed
                changed = True
        if not changed:
            return True
    return False


def relaxed_range(bodies, component, marker):
    left_limit, right_limit = None, None
    for node, offset in component.items():
        lo, hi = gap_bounds(bodies, node, marker)
        left, right = lo - offset, hi - offset
        left_limit = left if left_limit is None else max(left_limit, left)
        right_limit = right if right_limit is None else min(right_limit, right)
    return range(left_limit, right_limit + 1)


def component_mass(potentials, weights, equations):
    root, *_ = potentials
    total, interval_witnesses = Fraction(0), 0
    for root_pos in weights[root]:
        chance = Fraction(1)
        for node, offset in potentials.items():
            chance *= weights[node].get(root_pos + offset, 0)
            if not chance:
                break
        interval_witnesses += bool(chance)
        total += chance

    # Start from absolute coordinates and walk the equations directly.
    selected_equations = [(left, right, delta) for left, right, delta in equations if left in potentials]
    agrees, direct_witnesses = Fraction(0), 0
    for root_pos in weights[root]:
        known = {root: root_pos}
        consistent = True
        while consistent and len(known) < len(potentials):
            before = len(known)
            for left, right, delta in selected_equations:
                if left in known and right in known:
                    consistent &= known[right] - known[left] == delta
                elif left in known:
                    known[right] = known[left] + delta
                elif right in known:
                    known[left] = known[right] - delta
            assert len(known) > before or not consistent
        if not consistent or not all(known[right] - known[left] == delta
                                     for left, right, delta in selected_equations):
            continue
        contribution = Fraction(1)
        for node, cell in known.items():
            if cell not in weights[node]:
                contribution = Fraction(0)
                break
            contribution *= weights[node][cell]
        direct_witnesses += bool(contribution)
        agrees += contribution
    assert (total, interval_witnesses) == (agrees, direct_witnesses)
    return total, interval_witnesses


def count_controls():
    rng = random.Random(TINY_SEED)
    legal_positions = total_cases = 0
    for _ in range(180):
        size = rng.randint(2, 7)
        values = tuple(rng.randrange(4) for _ in range(size))
        marker = rng.choice(values)
        left = rng.randrange(4)
        right = rng.choice([None, 0, 1, 2, 3])
        exact, _ = last_marker_counts(values, marker, left, right)
        brute = [0] * size
        for packet in set(permutations(values)):
            augmented = (left,) + packet + ((right,) if right is not None else ())
            doubles = {(a, b) for a, b in zip(augmented, augmented[1:]) if a == b}
            if not doubles:
                brute[max(i for i, glyph in enumerate(packet) if glyph == marker)] += 1
        assert exact == brute, (values, marker, left, right, exact, brute)
        total_cases += 1
        legal_positions += sum(value > 0 for value in brute)
    valid = [("a", "b", 2), ("b", "c", 1), ("c", "a", -3)]
    weights = {"a": {10: Fraction(1, 2), 11: Fraction(1, 2)},
               "b": {12: Fraction(1, 4), 13: Fraction(3, 4)},
               "c": {13: Fraction(1)}}
    components = difference_components(valid)
    assert len(components) == 1
    assert component_mass(components[0], weights, valid) == (Fraction(1, 8), 1)
    assert difference_components(valid + [("a", "c", 4)]) is None
    assert feasible_intervals(valid, {"a": (10, 11), "b": (12, 13), "c": (13, 13)})
    assert not feasible_intervals(valid, {"a": (11, 11), "b": (12, 13), "c": (13, 13)})
    assert not feasible_intervals(valid + [("a", "c", 4)], {"a": (0, 100), "b": (0, 100), "c": (0, 100)})
    return {"tiny_gaps": total_cases, "positive_gap_cells": legal_positions, "graph_controls": "passed"}


def report_mass(frac):
    return {"fraction": str(frac), "decimal": float(frac)}


def main():
    clock = perf_counter()
    controls = count_controls()
    rows, bodies, _, labels = read_inputs()
    comparisons = distinct_comparisons(rows)
    totals = marker_stats(bodies, comparisons, labels)
    gaps = open_gaps(bodies, rows)
    endpoints = {endpoint for edge in comparisons for endpoint in edge}
    candidates = {}
    masses = []
    unknown = []
    denominator_check = {}
    count_calls = count_states = 0
    for label in labels:
        equations, marked = marker_constraints(bodies, gaps, endpoints, comparisons, label, totals[label])
        pairs, offsets = distinct_counts((left, right) for left, right, _, _ in marked)
        if pairs < 4:
            continue
        record = {"pairs": pairs, "offsets": offsets, "equations": equations}
        candidates[label] = record
        nodes = {node for left, right, _ in equations for node in (left, right)}
        ranges_independent = {node: gap_bounds(bodies, node, label) for node in nodes}
        feasible = feasible_intervals(equations, ranges_independent)
        components = difference_components(equations)
        if components is None:
            assert not feasible
            masses.append(Fraction(0))
            record["impossible"] = "inconsistent position differences"
            continue
        ranges = [relaxed_range(bodies, component, label) for component in components]
        assert feasible == all(bool(allowed) for allowed in ranges)
        if not feasible:
            masses.append(Fraction(0))
            record["impossible"] = "empty common root interval even without no-double constraints"
            continue

        weights = {}
        try:
            for component in components:
                for name, kind, start, stop in component:
                    key = (name, kind, start, stop)
                    if kind == "fixed":
                        weights[key] = {start: Fraction(1)}
                        continue
                    sequence = bodies[name]
                    right = sequence[stop] if stop < len(sequence) else None
                    counts, visited = last_marker_counts(
                        sequence[start:stop], label, sequence[start - 1], right
                    )
                    count_calls += 1
                    count_states += visited
                    total = sum(counts)
                    assert total > 0
                    assert denominator_check.setdefault(key, total) == total
                    weights[key] = {start + i: Fraction(value, total) for i, value in enumerate(counts) if value}
        except StateLimit as error:
            record["unknown"] = str(error)
            unknown.append(label)
            continue

        mass = Fraction(1)
        record["components"] = []
        for component, allowed in zip(components, ranges):
            chance, witnesses = component_mass(component, weights, equations)
            mass *= chance
            record["components"].append({
                "offsets": [(node, position) for node, position in component.items()],
                "relaxed_root_interval": [allowed.start, allowed.stop],
                "root_witnesses": witnesses,
                "mass": report_mass(chance),
            })
        record["mass"] = report_mass(mass)
        masses.append(mass)

    result = {
        "controls": controls,
        "state_cap_per_gap": STATE_CAP,
        "tested_labels": len(labels),
        "eligible_labels": candidates,
        "unknown_labels": unknown,
        "real_gap_count_calls": count_calls,
        "real_gap_count_states": count_states,
        "positive_labels": sum(mass > 0 for mass in masses),
        "any_marker_lower": report_mass(max(masses, default=Fraction(0))),
        "any_marker_upper": report_mass(min(1, sum(masses))) if not unknown else None,
        "elapsed_seconds": perf_counter() - clock,
    }
    dump("exact_gap_null.json", result)
    print({key: value for key, value in result.items() if key != "eligible_labels"})
    print({label: row.get("impossible", row.get("mass")) for label, row in candidates.items()})


if __name__ == "__main__":
    main()
