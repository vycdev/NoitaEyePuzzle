"""Test reset roles carried by the published core maps."""

import random
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

from pooled_geometry import mutable_cells, shuffled_body
from reset_clocks import Passage, START, dump, no_doubles, read_inputs, snapshots, tail
from reset_followups import open_gaps

SEED = 800816
PACKETS = 399
REPLAY_CAP = 100_000
ZERO = (0, 0, 0)


def read_maps(bodies, rows):
    maps = {}
    for row in rows:
        lhs = bodies[row.left[0]][row.left[1]:row.ends[0]]
        rhs = bodies[row.right[0]][row.right[1]:row.ends[1]]
        forward, backward = dict(zip(lhs, rhs)), dict(zip(rhs, lhs))
        assert len(forward) == len(backward) == len(set(zip(lhs, rhs)))
        maps[row] = (forward, backward)
    return maps


def supported_components(edges):
    groups = []
    for left, right in edges:
        joined = {left, right}
        independent = []
        for existing in groups:
            if joined & existing:
                joined |= existing
            else:
                independent.append(existing)
        groups = independent + [joined]
    return groups


def mapped_rule(row, a, b, maps, ages):
    """Return a conflict flag and any supporting prior-cell pair."""
    forward, backward = maps[row]
    if (a in forward or b in backward) and forward.get(a) != b:
        return True, None
    age_left, age_right = ages[row.left].get(a), ages[row.right].get(b)
    if age_left is None or age_right is None:
        return False, None
    if age_left != age_right:
        return True, None
    if forward.get(a) == b:
        return False, ((row.left[0], row.left[1] - age_left), (row.right[0], row.right[1] - age_right))
    return False, None


def independent_rules(bodies, rows, maps):
    # Rebuild the preceding positions directly and compare boolean core masks.
    previous = {}
    for name, endpoint in {point for row in rows for point in (row.left, row.right)}:
        last = {}
        for cell, label in enumerate(bodies[name][START:endpoint], START):
            last[label] = cell
        previous[name, endpoint] = last

    def check(row, a, b):
        lhs = bodies[row.left[0]][row.left[1]:row.ends[0]]
        rhs = bodies[row.right[0]][row.right[1]:row.ends[1]]
        old_l = previous[row.left].get(a)
        old_r = previous[row.right].get(b)
        if any((x == a) != (y == b) for x, y in zip(lhs, rhs)):
            return True, None
        if old_l is None or old_r is None:
            return False, None
        if old_r - old_l != row.right[1] - row.left[1]:
            return True, None
        if any(x == a and y == b for x, y in zip(lhs, rhs)):
            return False, ((row.left[0], old_l), (row.right[0], old_r))
        return False, None

    for row, (forward, _) in maps.items():
        lhs = bodies[row.left[0]][row.left[1]:row.ends[0]]
        rhs = bodies[row.right[0]][row.right[1]:row.ends[1]]
        assert set(zip(lhs, rhs)) == set(forward.items())
    return check


def supported_options(rows, maps, check):
    by_pair = defaultdict(list)
    for row in rows:
        by_pair[row.left[0], row.right[0]].append(row)
    result = {}
    for pair, group in by_pair.items():
        names = {choice for row in group for choice in maps[row][0].items()}
        passing = set()
        for a, b in names:
            outputs = [check(row, a, b) for row in group]
            if any(conflict for conflict, _ in outputs):
                continue
            if any(reset_cells for _, reset_cells in outputs):
                passing.add((a, b))
        if passing:
            result[pair] = sorted(passing)
    return result


def four_pair_sets(pairs):
    return [edges for edges in combinations(pairs, 4) if len(supported_components(edges)) == 1]


def join_options(selected, options):
    assignments = {frozenset()}
    for left, right in selected:
        next_assignments = set()
        for prior in assignments:
            current = dict(prior)
            for a, b in options[left, right]:
                if current.get(left, a) == a and current.get(right, b) == b:
                    next_assignments.add(prior | {(left, a), (right, b)})
        if not next_assignments:
            return set()
        assignments = next_assignments
    return assignments


def grade_layout(rows, assigned, check):
    supporting = []
    for row in rows:
        lhs, rhs = row.left[0], row.right[0]
        if lhs not in assigned or rhs not in assigned:
            continue
        conflict, witness = check(row, assigned[lhs], assigned[rhs])
        if conflict:
            return ZERO, []
        if witness:
            supporting.append((row, witness))
    pairs = {(row.left[0], row.right[0]) for row, _ in supporting}
    groups = {(row.left[0], row.right[0], row.right[1] - row.left[1]) for row, _ in supporting}
    if len(pairs) < 4 or len(supported_components(pairs)) != 1:
        return ZERO, []
    components = supported_components(witness for _, witness in supporting)
    if len(components) < 2:
        return ZERO, []
    return (len(pairs), len(groups), len(components)), supporting


def brute_layouts(rows, options, independent):
    tested, passed = 0, {}
    relevant_subsets = {
        tuple(sorted({name for edge in selected for name in edge}))
        for selected in four_pair_sets(options)
    }
    for names in relevant_subsets:
        domains = {name: set() for name in names}
        for (lhs, rhs), choices in options.items():
            if lhs in domains and rhs in domains:
                for a, b in choices:
                    domains[lhs].add(a)
                    domains[rhs].add(b)
        for i, placement in enumerate(product(*(sorted(domains[name]) for name in names)), 1):
            if i > REPLAY_CAP:
                raise RuntimeError(f"transport independent replay cap reached for {names}")
            tested += 1
            plan = dict(zip(names, placement))
            score, _ = grade_layout(rows, plan, independent)
            if score != ZERO:
                passed[frozenset(plan.items())] = score
    return passed, tested


def transported(bodies, rows, maps):
    ages = snapshots(bodies, {point for row in rows for point in (row.left, row.right)}, START)

    def check(row, a, b):
        return mapped_rule(row, a, b, maps, ages)

    independent = independent_rules(bodies, rows, maps)
    options = supported_options(rows, maps, check)
    assert options == supported_options(rows, maps, independent)
    assignments = set()
    for selected in four_pair_sets(options):
        assignments.update(join_options(selected, options))
    results = {}
    witnesses = []
    for plan in sorted(assignments, key=lambda group: sorted(group)):
        score, evidence = grade_layout(rows, dict(plan), check)
        if score != ZERO:
            results[plan] = score
            witnesses.append({
                "markers": dict(sorted(plan)),
                "score": score,
                "supporting_rows": [(row.name, resets) for row, resets in evidence],
            })
    independent_pass, checked = brute_layouts(rows, options, independent)
    assert results == independent_pass
    return {
        "admissible_pair_options": [(pair, choices) for pair, choices in options.items()],
        "layouts_from_join": len(assignments),
        "independent_product_assignments": checked,
        "max": max(results.values(), default=ZERO),
        "witnesses": witnesses,
    }


def set_cell(bodies, name, cell, value):
    body = bodies[name]
    bodies[name] = body[:cell] + (value,) + body[cell + 1:]


def control():
    names = "ABCD"
    names_to_marker = dict(zip(names, range(78, 82)))
    carrier = {name: tuple((code + n) % 78 for n in range(75)) for code, name in enumerate(names)}
    bodies = dict(carrier)
    rows = []
    for i, (lhs, rhs, start) in enumerate((("A", "B", 35), ("B", "C", 35), ("C", "D", 60), ("A", "D", 60)), 1):
        a, b = start + 2 * names.index(lhs), start + 2 * names.index(rhs)
        rows.append(Passage(f"C{i}", (lhs, a), (rhs, b), (a + 3, b + 3)))
        for name, endpoint in ((lhs, a), (rhs, b)):
            set_cell(bodies, name, endpoint - 3, names_to_marker[name])
            set_cell(bodies, name, endpoint + 1, names_to_marker[name])
    positive = transported(bodies, rows, read_maps(bodies, rows))
    assert positive["max"] == (4, 4, 2)
    assert [w["markers"] for w in positive["witnesses"]] == [names_to_marker]

    wrong_age = dict(bodies)
    set_cell(wrong_age, "B", 34, carrier["B"][34])
    set_cell(wrong_age, "B", 33, names_to_marker["B"])
    age = transported(wrong_age, rows, read_maps(wrong_age, rows))
    assert age["max"] == ZERO

    wrong_map = dict(bodies)
    set_cell(wrong_map, "B", 38, carrier["B"][38])
    set_cell(wrong_map, "B", 39, names_to_marker["B"])
    mapped = transported(wrong_map, rows, read_maps(wrong_map, rows))
    assert mapped["max"] == ZERO
    assert all(no_doubles(series) for packet in (bodies, wrong_age, wrong_map) for series in packet.values())
    return {"positive": positive, "one_cell_wrong_age": age, "wrong_core_position": mapped}


def main():
    start = perf_counter()
    controls = control()
    rows, bodies, _, _ = read_inputs()
    maps = read_maps(bodies, rows)
    checks = transported(bodies, rows, maps)
    indexes = mutable_cells(open_gaps(bodies, rows))
    rng = random.Random(SEED)
    scores, pair_counts = [], Counter()
    plans = 0
    witnesses = []
    for index in range(PACKETS):
        shuffled = {name: shuffled_body(body, indexes[name], rng)[0] for name, body in bodies.items()}
        counts = transported(shuffled, rows, maps)
        scores.append(counts["max"])
        pair_counts[len(counts["admissible_pair_options"])] += 1
        plans += counts["independent_product_assignments"]
        if counts["witnesses"]:
            witnesses.append({"packet_one_based": index + 1, "qualifiers": counts["witnesses"]})
    output = {
        "controls": controls,
        "observed": checks,
        "null_seed": SEED,
        "null_packets": PACKETS,
        "null_max_histogram": [(score, count) for score, count in sorted(Counter(scores).items())],
        "null_usable_body_pair_histogram": dict(sorted(pair_counts.items())),
        "null_independent_product_assignments": plans,
        "null_qualifiers": witnesses,
        "p_inclusive": tail(checks["max"], scores),
        "elapsed_seconds": perf_counter() - start,
    }
    dump("transported.json", output)
    print({key: value for key, value in output.items() if key != "controls"})


if __name__ == "__main__":
    main()
