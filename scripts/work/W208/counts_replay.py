"""Reproduce the exact-count Eye null via raw slots and full margin recounts."""

import argparse
import json
import random
from collections import Counter
from fractions import Fraction
from itertools import combinations
from time import perf_counter

from geometry import MENU, OUT, load_geometry, write_receipt
from independent import (decode, direct_train, direct_windows, local_grades, physical_panels,
                         rows_of_windows, slots_from_rows, verify_observed)
from screen import ARMS, plants


def direct_margin(axes, roles, order):
    counts = [0] * 4
    object_role, verb_role, arg_role = order
    for axis, windows in enumerate(axes):
        for (_, _, down), (a, b, c) in windows.items():
            if roles[a] == object_role and roles[b] == verb_role and roles[c] == arg_role:
                counts[2 * axis + down] += 1
    return counts


def walk(axes, labels, pairs, chart, target, rng, steps):
    pupil, order = MENU[chart]
    original = labels.copy()
    roles = [decode(label)[pupil] for label in original]
    assert direct_margin(axes, roles, order) == target
    non_lazy = swaps = role_swaps = 0
    for _ in range(steps):
        instruction = rng.randrange(2 * len(pairs))
        if instruction >= len(pairs):
            continue
        non_lazy += 1
        a, b = pairs[instruction]
        if original[a] == original[b]:
            continue
        original[a], original[b] = original[b], original[a]
        adj_a = original[a] in original[max(0, a - 1):a] + original[a + 1:a + 2]
        adj_b = original[b] in original[max(0, b - 1):b] + original[b + 1:b + 2]
        if adj_a or adj_b:
            original[a], original[b] = original[b], original[a]
            continue
        if roles[a] == roles[b]:
            swaps += 1
            continue
        roles[a], roles[b] = roles[b], roles[a]
        if direct_margin(axes, roles, order) == target:
            swaps += 1
            role_swaps += 1
        else:
            roles[a], roles[b] = roles[b], roles[a]
            original[a], original[b] = original[b], original[a]
    assert direct_margin(axes, roles, order) == target
    return original, [non_lazy, swaps, role_swaps]


def audit_kernel(axes, lines, labels, groups, source, detailed=False):
    start = perf_counter()
    if detailed:
        source["setting"] = source["chart"]
        chart, statistic = verify_observed(axes, lines, labels, source, phase=True)
    else:
        training = direct_train(axes, labels)
        chart = training.index(max(training))
        assert chart == source["chart"] and training == source["training_counts"]
        grade = [local_grades(path, line, values, chart, True)
                 for path, line, values in zip(axes[6:], lines[6:], labels[6:])]
        ranks = [rank for _, _, rank, _ in grade]
        assert ranks == list(map(Fraction, source["local_margins"]))
        assert sum(rank > 0 for rank in ranks) == source["positive_local_margins"]
        assert [len(detail[1]) for detail, _, _, _ in grade] == source["crossings"]
        statistic = sorted(ranks)[-2]
        assert statistic == Fraction(source["statistic"])
    heldout_axes = axes[6:]
    heldout_labels = labels[6:]
    pairs = [tuple(pair for group in panel for pair in combinations(group, 2)) for panel in groups]
    pupil, _ = MENU[chart]
    target_counts = source["orientation_margins"]
    original_residues = [[decode(label)[pupil] for label in message] for message in heldout_labels]
    rng = random.Random(source["seed"])
    ancestor_replay = [walk(path, values, panel_pairs, chart, target, rng, source["steps"])
                       for path, values, panel_pairs, target in zip(heldout_axes, heldout_labels, pairs, target_counts)]
    ancestors, counts = map(list, zip(*ancestor_replay))
    if detailed:
        assert [bytes(ancestor).hex() for ancestor in ancestors] == source["ancestors"]
    exceed = 0
    moved = [0] * 3
    endpoints = source["endpoints"] if detailed else [(None, None)] * 399
    for reference_statistic, reference_layouts in endpoints:
        values = []
        for index, (path, line, ancestor, panel_pairs, target, original, strata) in enumerate(
                zip(heldout_axes, lines[6:], ancestors, pairs, target_counts, heldout_labels, groups)):
            endpoint, proposal_counts = walk(path, ancestor, panel_pairs, chart, target, rng, source["steps"])
            if detailed:
                assert bytes(endpoint).hex() == reference_layouts[index]
            assert all(endpoint[i] != endpoint[i - 1] for i in range(1, len(endpoint)))
            for sub in strata:
                assert Counter(endpoint[i] for i in sub) == Counter(original[i] for i in sub)
            eligible = set().union(*strata)
            assert all(placed == label for i, (placed, label) in enumerate(zip(endpoint, original)) if i not in eligible)
            counts[index] = [total + count for total, count in zip(counts[index], proposal_counts)]
            current_roles = [decode(label)[pupil] for label in endpoint]
            moved[index] += current_roles != original_residues[index]
            if detailed or statistic > 0:
                result, _, value, _ = local_grades(path, line, endpoint, chart, True)
                assert [n for direction in result[0] for n in direction] == target
                values.append(value)
        if values:
            current = sorted(values)[-2]
            if detailed:
                assert current == Fraction(reference_statistic)
            exceed += current >= statistic
        else:
            # The observed statistic is zero and every surrogate margin is nonnegative.
            exceed += 1
    assert moved == source["move_draws"]
    assert counts == source["proposal_actual_role_change_counts"]
    assert exceed == source["ge"]
    p = Fraction(1 + exceed, 1 + len(endpoints))
    assert source["p"] == float(p)
    assert source["movable"] == (sum(draws >= 300 for draws in moved) >= 2)
    assert source["passes"] == (source["movable"] and statistic > 0 and p <= Fraction(1, 20))
    return {"chart": chart, "statistic": str(statistic), "endpoints_checked": len(endpoints),
            "panel_chains_checked": 3 * (1 + len(endpoints)), "moves": moved, "ge": exceed, "p": source["p"],
            "elapsed_seconds": perf_counter() - start}


def audit_cohort(puzzle, panels, dose, deadline):
    axes, lines, groups = puzzle
    receipt = json.loads((OUT / f"counts_dose{dose}.json").read_text())
    checked = 0
    arm_passes = Counter()
    start = perf_counter()
    generated = plants(panels, seed=receipt["plant_seed"], heldout_limit=dose)
    for proposed, published in zip(generated, receipt["cases"]):
        index, true_chart, _, locations, packets = proposed
        assert index == published["case"] and true_chart == published["planted_chart"]
        assert all(len(motifs) == (5 if i < 6 else dose) for i, motifs in enumerate(locations))
        for arm_index, (name, packet) in enumerate(zip(ARMS, packets)):
            if name not in published["arms"]:
                continue
            if perf_counter() >= deadline:
                return {"complete": False, "checked": checked, "passes": arm_passes,
                        "elapsed_seconds": perf_counter() - start}
            test = published["arms"][name]
            expected_seed = receipt["null_seed"] + (3 * index + arm_index if dose == 5 else index)
            assert test["seed"] == expected_seed
            audit_kernel(axes, lines, packet, groups, {"steps": receipt["steps"], **test})
            arm_passes[name] += test["passes"]
            checked += 1
        print(f"Count replay dose {dose} case {index:02} {dict(arm_passes)}", flush=True)
    assert arm_passes == receipt["passes"]
    return {"complete": True, "checked": checked, "passes": arm_passes, "elapsed_seconds": perf_counter() - start}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort-seconds", type=float, default=0,
                        help="also replay calibration and sensitivity cohorts within this elapsed budget")
    args = parser.parse_args()
    raw = physical_panels()
    slots = [slots_from_rows(panel) for panel in raw.values()]
    axes = [direct_windows(panel) for panel in slots]
    lines = [rows_of_windows(panel) for panel in axes]
    groups = [[sorted(cell for key, cell in panel.items() if key[2] == down) for down in (0, 1)]
              for panel in slots[6:]]
    labels = [[cell[3] for cell in panel] for panel in raw.values()]
    source = json.loads((OUT / "counts_eye.json").read_text())
    result = {"eye": audit_kernel(axes, lines, labels, groups, source, detailed=True)}
    write_receipt("counts_replay.json", result)
    print(result, flush=True)
    if args.cohort_seconds > 0:
        puzzle = axes, lines, groups
        panels = load_geometry()
        deadline = perf_counter() + args.cohort_seconds
        for dose in (5, 1, 3):
            output = audit_cohort(puzzle, panels, dose, deadline)
            result[f"dose_{dose}"] = output
            write_receipt("counts_replay.json", result)
            if not output["complete"]:
                break
        print(result)


if __name__ == "__main__":
    main()
