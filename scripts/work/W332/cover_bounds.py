"""Verify lower and upper bounds on the W1–E2 forced-pair disjunction."""

import itertools
import json
import time
from collections import defaultdict

from fast_forest import verify_ledger
from packing import direct_equations
from pair_cover import covering_masks, cpu
from replay import ArrowForest
from run332 import CPU_CAP, OUTPUT, load_ledger, load_menus, save, save_ledger, slope_proof


def positions(mask):
    while mask:
        least = mask & -mask
        yield least.bit_length() - 1
        mask ^= least


def choose_disjoint(masks, count):
    options = [set() for _ in range(count)]
    for pair, mask in masks.items():
        for i in positions(mask):
            options[i].add(pair)
    sample = sorted(range(count), key=lambda i: (len(options[i]), i))
    chose = []
    seen = set()
    for i in sample:
        assert options[i]
        if not (seen & options[i]):
            chose.append((i, options[i]))
            seen.update(options[i])
    return chose


def check_disjoint_basis(forest, maps, slopes, expected):
    labels, linear = direct_equations(forest, maps, slopes, anchors=False)
    assert linear.consistent
    width = len(linear.pivots)
    free = [i for i, row in enumerate(linear.pivots) if row is None]
    projections = []
    for i in range(width):
        linear_form = linear.reduce([int(j == i) for j in range(width + 1)])
        projections.append([linear_form[var] for var in free])
    charts = [list(values) for values in zip(*projections)]
    for chart in charts:
        for slot, arrows in enumerate(maps.values()):
            b = chart[len(labels) + slot]
            assert all((slopes[slot] * chart[labels[x]] + b) % 83 == chart[labels[y]]
                       for x, y in arrows.items())
    equal = defaultdict(list)
    for label, i in labels.items():
        equal[tuple(projections[i])].append(label)
    unresolved = {pair for group in equal.values() for pair in itertools.combinations(group, 2)}
    assert unresolved == expected
    return charts, unresolved


def shrink(chosen, masks, full):
    keep = set(chosen)
    for pair in chosen:
        remainder = 0
        for other in keep - {pair}:
            remainder |= masks[other]
        if remainder == full:
            keep.remove(pair)
    return sorted(keep)


def run():
    menu = "W1-E2"
    start = cpu()
    decision = json.loads((OUTPUT / f"{menu}.json").read_text())
    audit = json.loads((OUTPUT / f"{menu}_collision_audit.json").read_text())
    cover = json.loads((OUTPUT / f"{menu}_pair_cover.json").read_text())
    assert decision["verdict"] == "EXCLUDED" and cover["complete"] and audit["universal_pair_excluded"]
    prior = cover["total_cpu_upper_seconds"]
    deadline = start + min(180, CPU_CAP - prior - 2)
    maps = load_menus()[menu]
    forest = ArrowForest(83, maps)
    slopes, _, _ = slope_proof(maps, time.process_time() + deadline - cpu())
    ledger = load_ledger(menu)
    by_case = [i for i, row in enumerate(ledger) if row[0] == "C"]
    cases = [(slopes[i], ledger[i][1]) for i in by_case]
    masks = covering_masks(forest, cases, deadline)
    lower_proofs = []
    previous = set()
    for i, pairs in choose_disjoint(masks, len(cases)):
        if cpu() >= deadline:
            break
        charts, allowed = check_disjoint_basis(forest, maps, cases[i][0], pairs)
        assert not (allowed & previous)
        previous.update(allowed)
        lower_proofs.append({"slope_index": by_case[i], "slope": cases[i][0],
                             "unseparated_pairs": sorted(allowed), "basis_charts_then_intercepts": charts})
    original = [tuple(row["pair"]) for row in cover["covering_pairs"]]
    full = (1 << len(cases)) - 1
    fewer = min((shrink(original, masks, full), shrink(original[::-1], masks, full)),
                key=lambda items: (len(items), items))
    left = full
    assignment = [None] * len(cases)
    for slot, pair in enumerate(fewer):
        new = masks[pair] & left
        for i in positions(new):
            assignment[i] = slot
        left ^= new
    assert left == 0
    new_ledger = [["C", dim, fewer[slot]] for (_, dim), slot in zip(cases, assignment)]
    verified = verify_ledger(83, maps, [values for values, _ in cases], new_ledger, deadline - cpu(), cpu)
    elapsed = cpu() - start
    upper_checked = verified == len(cases) and cpu() <= deadline
    if lower_proofs:
        save_ledger(f"{menu}_lower_bound", lower_proofs)
    receipt = {"menu": menu, "lower_bound": len(lower_proofs), "upper_bound": len(fewer) + 1 if upper_checked
               else len(original) + 1, "new_upper_bound_checked": upper_checked,
               "verified_new_tuples": verified,
               "pairs_for_consistent_tuples": fewer if upper_checked else original,
               "assignment_over_original_C_entries": assignment if upper_checked
               else cover["assignment_over_original_C_entries"],
               "declared_row_order": {"used_labels": forest.labels, "generators": list(maps)},
               "cpu_seconds": elapsed, "total_cpu_upper_seconds": prior + elapsed}
    save(f"{menu}_cover_bounds.json", receipt, compact=True)
    print({k: receipt[k] for k in ("lower_bound", "upper_bound", "new_upper_bound_checked", "cpu_seconds")},
          flush=True)


if __name__ == "__main__":
    run()
