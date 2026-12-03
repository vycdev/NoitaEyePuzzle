"""Exact conditional return conflicts under equal fixed-top operations."""

from collections import defaultdict
from itertools import combinations, combinations_with_replacement, permutations, product

from catalogues import name
from relations import describe_path


def spans(flags):
    start = None
    for index, linked in enumerate([*flags, False]):
        if linked and start is None:
            start = index
        if not linked and start is not None:
            yield start, index
            start = None


def shifted(cell, amount):
    return cell[0], cell[1] + amount


def position_pairs(values):
    matching = defaultdict(list)
    for index, value in enumerate(values):
        matching[value].append(index)
    return {pair for positions in matching.values() for pair in combinations(positions, 2)}


def return_conflicts(a, b):
    return position_pairs(a) ^ position_pairs(b)


def direct_return_conflicts(a, b):
    return {(i, j) for i in range(len(a)) for j in range(i + 1, len(a))
            if (a[i] == a[j]) != (b[i] == b[j])}


def maximal_runs(pairs):
    runs = set()
    for a, b in pairs:
        if (shifted(a, -1), shifted(b, -1)) in pairs:
            continue
        width = 1
        while (shifted(a, width), shifted(b, width)) in pairs:
            width += 1
        runs.add((a, b, width))
    return runs


def sweep_runs(rows, labels):
    runs = set()
    for pa, pb in combinations_with_replacement(range(len(rows)), 2):
        a_size, b_size = len(rows[pa]), len(rows[pb])
        for lag in range(1 if pa == pb else 1 - a_size, b_size):
            start = max(0, -lag)
            stop = min(a_size, b_size - lag)
            flags = [labels[(pa, i)] == labels[(pb, i + lag)] for i in range(start, stop)]
            for lo, hi in spans(flags):
                runs.add(((pa, start + lo), (pb, start + lo + lag), hi - lo))
    return runs


def check_tiny():
    mapping_options = tuple(permutations(range(3)))
    masks_checked = runs_checked = 0
    for width in range(1, 6):
        strips = tuple(s for s in product(range(3), repeat=width)
                       if all(l != r for l, r in zip(s, s[1:])))
        for a, b in product(strips, repeat=2):
            for flags in product((False, True), repeat=width):
                masks_checked += 1
                edges = {((0, col), (1, col)) for col, linked in enumerate(flags) if linked}
                observed = maximal_runs(edges)
                expected = {((0, lo), (1, lo), hi - lo) for lo, hi in spans(flags)}
                assert observed == expected
                for _, (_, lo), run_width in expected:
                    start = max(0, lo - 1)
                    x, y = a[start:lo + run_width], b[start:lo + run_width]
                    mismatch = return_conflicts(x, y)
                    assert mismatch == direct_return_conflicts(x, y)
                    survives = any(all(key[g] == h for g, h in zip(x, y)) for key in mapping_options)
                    assert bool(mismatch) == (not survives)
                    runs_checked += 1
    return {"masks": masks_checked, "runs": runs_checked}


def certificate(rows, graphs, earlier, later):
    a0, b0 = earlier
    a1, b1 = later
    width = a1[1] - a0[1]
    assert width == b1[1] - b0[1] > 0
    a_values = [rows[a0[0]][i] for i in range(a0[1], a1[1] + 1)]
    b_values = [rows[b0[0]][i] for i in range(b0[1], b1[1] + 1)]
    assert (a_values[0] == a_values[-1]) != (b_values[0] == b_values[-1])
    paths = [describe_path(rows, graphs, shifted(a0, offset), shifted(b0, offset))
             for offset in range(1, width + 1)]
    assert all(record["path"] for record in paths)
    return {
        "earlier": list(map(name, earlier)), "later": list(map(name, later)),
        "earlier_cards": [a_values[0], b_values[0]], "later_cards": [a_values[-1], b_values[-1]],
        "width": width, "operation_paths": paths,
    }


def scan(rows, graphs):
    graph, replay = graphs
    runs = maximal_runs(graph.pairs)
    assert runs == sweep_runs(rows, replay.labels)
    any_conflicts = set()
    common_top_conflicts = set()
    any_conflict_runs = common_conflict_runs = 0
    for a, b, width in runs:
        observed_predecessor = a[1] > 0 and b[1] > 0
        lead = int(observed_predecessor)
        values_a = rows[a[0]][a[1] - lead:a[1] + width]
        values_b = rows[b[0]][b[1] - lead:b[1] + width]
        disagreements = return_conflicts(values_a, values_b)
        assert disagreements == direct_return_conflicts(values_a, values_b)
        any_conflict_runs += bool(disagreements)
        common_top_run = False
        for i, j in disagreements:
            witness = ((shifted(a, i - lead), shifted(b, i - lead)),
                       (shifted(a, j - lead), shifted(b, j - lead)))
            any_conflicts.add(witness)
            if i == 0 and observed_predecessor and values_a[0] == values_b[0]:
                common_top_conflicts.add(witness)
                common_top_run = True
        common_conflict_runs += common_top_run

    def first(witnesses):
        return certificate(rows, graphs, *min(witnesses, key=lambda elem: (
            elem[1][0][1] - elem[0][0][1], elem
        ))) if witnesses else None

    return {
        "maximal_runs": len(runs), "return_conflict_runs": any_conflict_runs,
        "distinct_return_conflicts": len(any_conflicts),
        "common_predecessor_conflict_runs": common_conflict_runs,
        "distinct_common_predecessor_conflicts": len(common_top_conflicts),
        "shortest_return_conflict": first(any_conflicts),
        "shortest_common_predecessor_conflict": first(common_top_conflicts),
    }, any_conflicts, common_top_conflicts


def per_pattern_common_top(rows, patterns, graphs):
    results = []
    compared = common_tops = 0
    for pattern in patterns:
        for a, b in combinations(pattern.starts, 2):
            a = shifted(a, pattern.core.start)
            b = shifted(b, pattern.core.start)
            compared += 1
            if min(a[1], b[1]) < 1:
                continue
            earlier = shifted(a, -1), shifted(b, -1)
            x, y = (rows[panel][index] for panel, index in earlier)
            if x != y:
                continue
            common_tops += 1
            later = next(
                ((shifted(a, col), shifted(b, col)) for col in range(len(pattern.core))
                 if (rows[a[0]][a[1] + col] == x) != (rows[b[0]][b[1] + col] == y)),
                None,
            )
            if later:
                results.append({
                    "signature": pattern.signature,
                    "core_starts": [name(a), name(b)],
                    **certificate(rows, graphs, earlier, later),
                })
    return {
        "occurrence_pairs": compared, "pairs_with_common_predecessor": common_tops,
        "conflicting_occurrence_pairs": len(results),
        "conflicting_patterns": len({r["signature"] for r in results}),
        "conflicts": results,
    }
