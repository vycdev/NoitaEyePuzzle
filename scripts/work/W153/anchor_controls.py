"""Recount radius-two robustness when two action positions are independently trusted."""

import argparse
from itertools import combinations, product
from time import perf_counter

from full_disclosure import RECEIPT as FULL_RECEIPT
from screen import AUDIT, RESULTS, cpu_seconds, digest, dump, load
from sensitivity import RECOUNT, SENSITIVITY, STRESS, check_cpu, remaining_cpu


def bad_masks(entry, fits, right_length):
    q = entry["q"]
    width = 20 if q == 83 else 5
    expected = entry["windows"][1]["actions"]
    masks = set()
    for sequence, fit in fits.items():
        if fit["counts"][right_length - width]:
            mask = sum(1 << i for i, (a, b) in enumerate(zip(sequence, expected)) if int(a) != b)
            if mask:
                masks.add(mask)
    return masks


def weight(mask):
    return bin(mask).count("1")


def geometry(masks, anchors):
    required = sum(1 << position for position in anchors)
    distances = [weight(mask) for mask in masks if not (mask & required)]
    lower = min(distances, default=6)
    return lower >= 5, lower >= 6


def tiny_replay(case, cutoff, anchors, predicted):
    entry, fits = case["entry"], case["fits"]
    expected = entry["windows"][1]["actions"][:5]
    compatible = [tuple(map(int, sequence[:5])) for sequence, row in fits.items()
                  if row["counts"][cutoff - 5] and all(int(sequence[t]) == expected[t] for t in anchors)]
    free = [i for i in range(5) if i not in anchors]
    robust, excluding = True, True
    for values in product(range(4), repeat=len(free)):
        center = list(expected)
        for t, value in zip(free, values):
            center[t] = value
        corruptions = sum(a != b for a, b in zip(center, expected))
        menu = [candidate for candidate in compatible
                if sum(a != b for a, b in zip(candidate, center)) <= 2]
        if corruptions <= 2:
            robust &= menu == [tuple(expected)]
        else:
            excluding &= not menu
    assert (robust, excluding) == predicted


def minimal_trusted(cases):
    patterns = set().union(*cases.values())
    clauses = []
    for mask in sorted(patterns, key=lambda m: (weight(m), m)):
        if weight(mask) <= 4 and not any((subset & mask) == subset for subset in clauses):
            clauses.append(mask)
    for size in range(21):
        for positions in combinations(range(20), size):
            anchors = sum(1 << position for position in positions)
            if all(anchors & mask for mask in clauses):
                return {"positions": positions, "clauses": len(clauses)}
    raise AssertionError("all positions must block every wrong variant")


def run():
    prior = [RECOUNT, SENSITIVITY, RESULTS / "allocation.json", FULL_RECEIPT,
             RESULTS / "commuting.json", RESULTS / "reset_compensation.json"]
    budget = remaining_cpu(load(AUDIT), *prior)
    start_cpu, start_wall = cpu_seconds(), perf_counter()
    sensitivity = load(SENSITIVITY)
    assert digest(STRESS) == sensitivity["bulk"]["sha256"]
    cases = load(STRESS)
    tiny_checks = 0
    for case in cases.values():
        if case["entry"]["q"] == 5:
            for cutoff in (5, 7, 10):
                masks = bad_masks(case["entry"], case["fits"], cutoff)
                for anchors in combinations(range(5), 2):
                    tiny_replay(case, cutoff, anchors, geometry(masks, anchors))
                    tiny_checks += 1
    disclosures = {
        f"20/{cutoff}": {name: bad_masks(case["entry"], case["fits"], cutoff)
                        for name, case in cases.items() if case["entry"]["q"] == 83}
        for cutoff in (20, 26, 32)
    }
    disclosures["32/32"] = {
        name: {sum(1 << edit[0] for edit in row["edits"]) for row in case["surviving_alternatives"]}
        for name, case in load(FULL_RECEIPT)["rows"]["32"].items()
    }
    output = {}
    for setting, support in disclosures.items():
        options = {}
        for anchors in combinations(range(20), 2):
            outcomes = [geometry(candidates, anchors) for candidates in support.values()]
            options["/".join(map(str, anchors))] = {
                "all_two_robust": sum(a for a, _ in outcomes),
                "all_three_excluded": sum(b for _, b in outcomes),
            }
        # A global mask must hit every wrong candidate in every plant.
        output[setting] = {"options": options, "minimal_global_anchors": minimal_trusted(support)}
        check_cpu(start_cpu, budget)
    dump(RESULTS / "anchor_controls.json", {
        "settings": output, "tiny_pairs_by_cutoff_checked": tiny_checks,
        "cpu_seconds": check_cpu(start_cpu, budget), "wall_seconds": perf_counter() - start_wall,
    })


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    run()
