"""Exhaust stationary donation orders and build full-tape stationary-source aliases."""

import time
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from itertools import combinations, permutations
from math import factorial

from plants import CUTS, make_case
from replay import replay_graph, replay_panel
from screen import EAST, NAMES, build_components, run_menu, run_panel, write_result


def class_key(inventory):
    east = tuple(i for i, (donor, _) in enumerate(inventory) if EAST[donor] == 1)
    repeat = tuple(i for i, (donor, _) in enumerate(inventory)
                   if sum(p == donor for p, _ in inventory) > 1)
    return east, repeat


def classes(inventory):
    east = [entry for entry in inventory if EAST[entry[0]] == 1]
    west = [entry for entry in inventory if EAST[entry[0]] == -1]
    assert len(east) == len(west) == 4 and len(set(inventory)) == 8
    assert len({p for p, _ in east}) == 4
    frequencies = Counter(p for p, _ in west)
    duplicated = [entry for entry in west if frequencies[entry[0]] == 2]
    unique = [entry for entry in west if frequencies[entry[0]] == 1]
    assert len(duplicated) in (0, 2) and len(duplicated) + len(unique) == 4
    multiplicity = factorial(4) ** 2 if not duplicated else factorial(4) * factorial(2) ** 2
    for east_slots in combinations(range(8), 4):
        west_slots = [i for i in range(8) if i not in east_slots]
        repeat_slots = combinations(west_slots, 2) if duplicated else [()]
        for slots in repeat_slots:
            repeated = iter(duplicated)
            singles = iter(unique)
            left = iter(east)
            order = tuple(next(left) if i in east_slots else
                          next(repeated) if i in slots else next(singles) for i in range(8))
            yield (east_slots, slots), order, multiplicity


def weighted_hist(focal, main_graph, audit_graph, inventory, audit_named=False):
    group = main_graph[focal]
    assert len(group) == 8 and all(len(c.donors) == 1 for c in group)
    assert all(len(cs) <= 2 for p, cs in main_graph.items() if p != focal)
    hist = Counter()
    signatures = Counter()
    for key, order, multiplicity in classes(inventory):
        rerendered = []
        audit = []
        for current, audited, (donor, start) in zip(group, audit_graph[focal], order):
            _, old_cells = current.donors[0]
            focal_cells = tuple(x for x, _ in old_cells)
            new_cells = tuple((x, start + x - current.start) for x in focal_cells)
            rerendered.append(replace(current, donors=((donor, new_cells),)))
            original = next(iter(audited["donors"].values()))
            audit_cells = [[x, start + x - audited["span"][0]] for x, _ in original]
            audit.append(dict(audited, donors={donor: audit_cells}))
        score, cut, info = run_panel(rerendered, CUTS, EAST)
        got = replay_panel(audit, CUTS, EAST)
        assert got == (score, cut, info["training_cut"], info["why"])
        hist[score] += multiplicity
        signatures[key] += multiplicity
    assert sum(hist.values()) == factorial(8)
    if audit_named:
        assert Counter(class_key(order) for order in permutations(inventory)) == signatures
    return hist, len(signatures)


def at_least(hist, score):
    return Fraction(sum(count for value, count in hist.items() if value >= score), sum(hist.values()))


def grade(values, passages, hist):
    graph, arrows = build_components(values, passages)
    score, panel, cut, _ = run_menu(graph, dict.fromkeys(NAMES, CUTS))
    tail = at_least(hist, score)
    return {"score": str(score), "selected_panel": panel, "selected_cut": cut, "tail": str(tail),
            "call": panel is not None and tail <= Fraction(1, 20)}, graph, arrows


def stationary_witness(values, passages, focal):
    """Use one source tape and a single injective relabelling for each donor."""
    tape = values[focal]
    charts = {p: {} for p in NAMES if p != focal}
    for row in passages:
        assert row.left == focal
        chart = charts[row.right]
        for k in range(row.length):
            x, y = tape[row.start + k], values[row.right][row.other + k]
            assert chart.setdefault(x, y) == y
        assert len(set(chart.values())) == len(chart)
    for chart in charts.values():
        remaining_inputs = sorted(set(range(83)) - chart.keys())
        remaining_outputs = sorted(set(range(83)) - set(chart.values()))
        assert len(remaining_inputs) == len(remaining_outputs)
        chart.update(zip(remaining_inputs, remaining_outputs))
        assert set(chart) == set(chart.values()) == set(range(83))
    reconstructed = {p: list(body) for p, body in values.items()}
    for row in passages:
        chart = charts[row.right]
        reconstructed[row.right][row.other:row.other + row.length] = [
            chart[x] for x in tape[row.start:row.start + row.length]]
    assert reconstructed == values
    return reconstructed, sum(row.length for row in passages)


def cohort_tail(probabilities, threshold):
    masses = [Fraction(1)]
    for p in probabilities:
        result = [Fraction()] * (len(masses) + 1)
        for n, mass in enumerate(masses):
            result[n] += mass * (1 - p)
            result[n + 1] += mass * p
        masses = result
    assert sum(masses) == 1
    return sum(masses[threshold:])


def main():
    begin = time.perf_counter()
    old_probs = []
    records = []
    for index in range(48):
        focal, truth, pos, neg = make_case(index)
        inventory = tuple((row.right, row.other) for row in pos[1])
        graph, _ = build_components(*pos)
        audit, _, _ = replay_graph(*pos)
        hist, checked = weighted_hist(focal, graph, audit, inventory, audit_named=index in (0, 1))
        success, groups, arrows = grade(*pos, hist)
        control, _, _ = grade(*neg, hist)
        alias_cells = 0
        if index < 24:
            old_probs.append(1 - Fraction(hist[0], sum(hist.values())))
        else:
            alias, alias_cells = stationary_witness(*pos, focal)
            grading, rebuilt_graph, rebuilt_arrows = grade(alias, pos[1], hist)
            assert grading == success and rebuilt_graph == groups and rebuilt_arrows == arrows
        correct = (success["call"] and success["selected_panel"] == focal
                   and abs(CUTS.index(success["selected_cut"]) - CUTS.index(truth)) <= 1)
        records.append({
            "case": index, "target": focal, "cut": truth, "classes": checked,
            "score_histogram": {str(score): hist[score] for score in sorted(hist)},
            "positive": success, "stationary_uniform": control, "correct_calibrated": correct,
            "observational_alias_copied_cells": alias_cells,
        })
    exact_tail = cohort_tail(old_probs, 9)
    correct = sum(case["correct_calibrated"] for case in records[24:])
    false = sum(case["stationary_uniform"]["call"] for case in records[24:])
    alias = sum(case["positive"]["call"] for case in records[24:])
    print("original cohort stationary false-call expectation", float(sum(old_probs)),
          "inclusive tail for >=9", float(exact_tail))
    print("fresh exact-tail qualification:", correct, "/ 24 positive,", false,
          "/ 24 no switch;", alias, "/ 24 observationally identical one-source calls")
    write_result("ordering", {
        "old_false_expectation": str(sum(old_probs)), "old_tail_at_least_9": str(exact_tail),
        "old_tail_decimal": float(exact_tail), "fresh_correct": correct, "fresh_false": false,
        "fresh_alias_calls": alias, "named_permutation_check_geometry": [0, 1],
        "distinct_assignment_classes_audited": sum(case["classes"] for case in records),
        "cohorts": records,
    }, begin)


if __name__ == "__main__":
    main()
