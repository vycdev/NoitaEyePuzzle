#!/usr/bin/env python3
"""Audit which neighboring windows could cost one with their exact core held fixed."""

import json
import time
from collections import Counter
from itertools import product

from replay import graph, minimum_cover, read_atlas_columns, read_json_sequences, write_json
from screen import has_double, optimal_deletions, repeating


def exact_by_dictionaries(left, right, skip=None):
    forward = {}
    inverse = {}
    for cell, (x, y) in enumerate(zip(left, right)):
        if cell == skip:
            continue
        if forward.setdefault(x, y) != y or inverse.setdefault(y, x) != x:
            return False
    return True


def pinpoint_conflicts(edges):
    """Return two or three conflicts with no cell common to them all."""
    first = edges[0]
    without_first = next(edge for edge in edges if first[0] not in edge)
    without_second = next(edge for edge in edges if first[1] not in edge)
    certificate = sorted(set((first, without_first, without_second)))
    assert not set.intersection(*(set(edge) for edge in certificate))
    return certificate


def classify_completions(left, target, lo, hi, entering, alphabet):
    outside_left = target[lo - 1:lo] if lo else []
    outside_right = target[hi:hi + 1]
    counts = Counter()
    example = None
    repeated_left = repeating(left)
    for replacement in product(alphabet, repeat=len(entering)):
        new_window = list(target[lo:hi])
        for cell, label in zip(entering, replacement):
            new_window[cell] = label
        if has_double(outside_left + new_window + outside_right):
            counts["rejected_double"] += 1
            continue
        if min(repeated_left, repeating(new_window)) < 2:
            counts["low_repeats"] += 1
            continue

        edges, _ = graph(left, new_window)
        repair_cells = set.intersection(*(set(edge) for edge in edges)) if edges else set()
        if not edges:
            status = "exact"
        elif repair_cells:
            status = "cost_one"
        else:
            status = "cost_more_than_one"
        same = exact_by_dictionaries(left, new_window)
        fixes = set()
        if not same:
            fixes = {cell for cell in range(len(left))
                     if exact_by_dictionaries(left, new_window, skip=cell)}
        assert same == (not edges) and fixes == repair_cells
        counts[status] += 1
        if status == "cost_one" and example is None:
            deletions, _ = optimal_deletions(left, new_window)
            assert len(deletions) == 1 and deletions[0] in repair_cells
            example = {"replacement": replacement, "repair_cells": sorted(repair_cells)}
    return {"counts": counts, "example": example}


def audit_row(left, target, anchor_start, delta, alphabet=range(83)):
    shifted = anchor_start + delta
    end = shifted + len(left)
    if shifted < 0 or end > len(target):
        return {"out_of_body": True}
    fixed = [cell for cell in range(len(left))
             if anchor_start <= shifted + cell < anchor_start + len(left)]
    entering = [cell for cell in range(len(left)) if cell not in fixed]
    assert len(entering) == abs(delta)
    fixed_left = [left[cell] for cell in fixed]
    fixed_right = [target[shifted + cell] for cell in fixed]
    edges, _ = graph(fixed_left, fixed_right)
    floor = minimum_cover(edges)
    assert floor == len(optimal_deletions(fixed_left, fixed_right)[0])
    result = {"floor": floor, "entering": entering}
    if floor >= 2:
        result["blocking_conflicts"] = [(fixed[a], fixed[b]) for a, b in pinpoint_conflicts(edges)]
        result["capable"] = False
    else:
        completions = classify_completions(left, target, shifted, end, entering, alphabet)
        assert sum(completions["counts"].values()) == len(alphabet) ** len(entering)
        result["completions"] = completions
        result["capable"] = completions["counts"]["cost_one"] > 0
    return result


def controls():
    periodic = [0, 1, 0, 1, 0, 1]
    susceptible = audit_row(periodic, periodic + [2, 3], 0, 1, range(4))
    assert susceptible["floor"] == 0 and susceptible["capable"]
    assert susceptible["completions"]["counts"] == {"exact": 1, "cost_one": 1, "rejected_double": 2}
    twice = audit_row(periodic, periodic + [2, 3, 0], 0, 2, range(4))
    assert twice["floor"] == 0 and twice["capable"]
    reversed_ = audit_row(periodic[::-1], [3, 2] + periodic[::-1], 2, -1, range(4))
    assert reversed_["floor"] == 0 and reversed_["capable"]
    irregular = [0, 1, 2, 0, 1, 3, 2, 3]
    protected = audit_row(irregular, irregular + [0], 0, 1, range(4))
    assert protected["floor"] >= 2 and not protected["capable"]
    assert audit_row(periodic, periodic, 0, -1) == {"out_of_body": True}
    return {"one_entering": susceptible, "two_entering": twice,
            "reverse_entering": reversed_, "impossible": protected}


def main():
    started = time.perf_counter()
    controls_report = controls()
    framed = read_json_sequences()
    bodies = {body: seq[1:] for body, seq in framed.items()}
    records = []
    for id_, source, target in read_atlas_columns():
        src, start, end = source
        dst, target_start, _ = target
        for delta in (-2, -1, 1, 2):
            record = audit_row(bodies[src][start:end], bodies[dst], target_start, delta)
            records.append({"id": id_, "delta": delta, **record})

    floor_histogram = Counter(row["floor"] for row in records if "floor" in row)
    report = {
        "controls": controls_report,
        "out_of_body": sum(row.get("out_of_body", False) for row in records),
        "overlap_floors": floor_histogram,
        "capable": sum(row.get("capable", False) for row in records),
        "full_alphabet_rows_enumerated": sum("completions" in row for row in records),
        "rows": records,
        "wall_seconds": round(time.perf_counter() - started, 6),
    }
    write_json("overlap.json", report)
    print(json.dumps({key: value for key, value in report.items() if key not in ("rows", "controls")}))


if __name__ == "__main__":
    main()
