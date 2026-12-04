"""Certify distinct nonzero cyclic shifts without assigning Eye coordinates."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter


def minus(left, right):
    return tuple(a - b for a, b in zip(left, right))


def charges(constraints, order, prime):
    counts = dict.fromkeys(order, 0)
    true_constants = false_constants = 0
    for form in constraints:
        for i in reversed(order):
            if form[i] % prime:
                counts[i] += 1
                break
        else:
            true_constants += form[-1] % prime != 0
            false_constants += form[-1] % prime == 0
    return counts, true_constants, false_constants


def qualifies(counts, false_constants, prime):
    return false_constants == 0 and max(counts.values()) < prime


def literal_audit(labels, drop, expected_arcs, order, recorded):
    # Rebuild the transport and the surviving moves independently from
    # preceding and current literals in the actual event receipts.
    moves, arcs, support = [], set(), set()
    for r in labels:
        (a, b), (u, v) = (cell["edge"] for cell in r["transitions"])
        support.update((a, b, u, v))
        moves.append((a, b))
        if r["letter"] in drop:
            moves.append((u, v))
        else:
            arcs.add((a, u))
            arcs.add((b, v))
    assert arcs == expected_arcs
    base = {u: x for x, u in arcs}
    offsets = {u: int(u in base) for u in support}
    variable = {u: base.get(u, u) for u in support}
    incidence = Counter(x for a, b in moves if variable[a] != variable[b]
                        for x in (variable[a], variable[b]))
    assert order == sorted(set(variable.values()), key=lambda x: (-incidence[x], x))
    rank = {label: i for i, label in enumerate(order)}
    counts = dict.fromkeys(order, 0)
    true_constants = false_constants = 0

    comparisons = [(b, a) for a, b in combinations(sorted(support), 2)]
    comparisons.extend((b, u, a, v) for (a, b), (u, v) in combinations(moves, 2))
    for comparison in comparisons:
        middle = len(comparison) // 2
        plus, neg = comparison[:middle], comparison[middle:]
        signs = Counter(variable[x] for x in plus)
        signs.subtract(variable[x] for x in neg)
        free = [x for x in signs if signs[x]]
        if free:
            counts[max(free, key=rank.__getitem__)] += 1
        else:
            constant = sum(offsets[x] for x in plus) - sum(offsets[x] for x in neg)
            true_constants += constant != 0
            false_constants += constant == 0
    assert recorded == (counts, true_constants, false_constants)
    return len(comparisons)


def certify(eye, sensitivity):
    data = sensitivity["eye_sensitivity"]["common_cyclic_transport"]
    (case,) = data
    drop = set(case["drop"])
    arcs = {tuple(edge) for edge in case["transport_edges"]}
    left = {x for x, _ in arcs}
    right = {y for _, y in arcs}
    assert len(arcs) == len(left) == len(right) and left.isdisjoint(right)
    labels = eye["letters"]
    observed = {v for entry in labels for row in entry["transitions"] for v in row["edge"]}
    origin = {v: (v, 0) for v in observed}
    origin.update({y: (x, 1) for x, y in arcs})
    anchors = sorted({x for x, _ in origin.values()})
    coords = {v: tuple(int(a == x) for a in anchors) + (k,) for v, (x, k) in origin.items()}

    shifts = {}
    for entry in labels:
        i = entry["letter"]
        for row in entry["transitions"]:
            x, y = row["edge"]
            assert x != y, row
            action = (i, row["panel"] if i in drop else None)
            form = minus(coords[y], coords[x])
            assert shifts.setdefault(action, form) == form, action
    order = sorted(range(len(anchors)), key=lambda i: (-sum(form[i] != 0 for form in shifts.values()),
                                                       anchors[i]))
    constraints = [minus(a, b) for a, b in combinations(coords.values(), 2)]
    constraints += [minus(a, b) for a, b in combinations(shifts.values(), 2)]
    counts, true_constants, false_constants = charges(constraints, order, 83)
    anchor_counts = {anchors[i]: count for i, count in counts.items()}
    independently_checked = literal_audit(labels, drop, arcs, list(anchor_counts),
                                          (anchor_counts, true_constants, false_constants))
    assert independently_checked == len(constraints)
    return {"symbolic_coordinates": len(anchors), "observed_glyphs": len(coords),
            "anonymous_actions": len(shifts), "linear_inequalities": len(constraints),
            "true_constant_inequalities": true_constants, "false_constant_inequalities": false_constants,
            "variable_bounds_in_order": list(anchor_counts.items()), "max_values_forbidden": max(counts.values()),
            "raw_inequalities_independently_replayed": independently_checked,
            "existence_certified": qualifies(counts, false_constants, 83)}


def tiny_audit():
    # One scalar representative for each of the 12 lines in F3^2.
    forms = [(a, b, c) for a, b in ((1, 0), (0, 1), (1, 1), (1, 2)) for c in range(3)]

    def feasible(constraints):
        return any(all((a * x + b * y + c) % 3 for a, b, c in constraints)
                   for x, y in product(range(3), repeat=2))

    decision_count = certified = exact_feasible = 0
    for k in range(5):
        for constraints in combinations(forms, k):
            truth = feasible(constraints)
            for order in ((0, 1), (1, 0)):
                counts, _, false_constants = charges(constraints, order, 3)
                claim = qualifies(counts, false_constants, 3)
                assert not claim or truth
                decision_count += 1
                certified += claim
                exact_feasible += truth
    three_charges = ((1, 0, 0), (1, 0, 2), (1, 1, 0))
    counts, _, false_constants = charges(three_charges, (1, 0), 3)
    assert max(counts.values()) == 3 and feasible(three_charges) and not qualifies(counts, false_constants, 3)
    zeros, _, false_constants = charges(((0, 0, 0),), (0, 1), 3)
    assert not qualifies(zeros, false_constants, 3) and not feasible(((0, 0, 0),))
    return {"ordered_decisions": decision_count, "certified_feasible": certified,
            "actually_feasible": exact_feasible, "feasible_but_count_inconclusive": exact_feasible - certified,
            "named_inconclusive_and_contradiction_controls": 2}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("eye_receipt", type=Path)
    parser.add_argument("sensitivity_receipt", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    eye = json.loads(args.eye_receipt.read_text(encoding="utf-8"))
    sensitivity = json.loads(args.sensitivity_receipt.read_text(encoding="utf-8"))
    result = {"synthetic": tiny_audit(), "pair_certificate": certify(eye, sensitivity)}
    result["seconds"] = perf_counter() - start
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
