"""Verify the wider chart menu from raw slots, concrete digit buckets and sets."""

import argparse
import json
import random
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from time import perf_counter

from geometry import OUT, load_geometry, write_receipt
from independent import (direct_windows, independent_draw, independent_rotation, native_rings, panel_fields,
                         physical_panels, replay_roles, rows_of_windows, slots_from_rows)


def surjections():
    digits = set(range(5))
    mappings = []
    for first_size in range(1, 4):
        for first in combinations(sorted(digits), first_size):
            remaining = digits.difference(first)
            for second_size in range(1, len(remaining)):
                for second in combinations(sorted(remaining), second_size):
                    third = remaining.difference(second)
                    assignment = tuple(next(role for role, group in enumerate((first, second, third)) if digit in group)
                                       for digit in range(5))
                    mappings.append(assignment)
    return tuple(sorted(set(mappings)))


MAPS = surjections()
PATTERNS = tuple(tuple(product(*([i for i, role in enumerate(mapping) if role == target]
                                 for target in range(3)))) for mapping in MAPS)
N = len(MAPS)
ROLES = (0, 1, 2)


@lru_cache(maxsize=125)
def exact_digits(label):
    a, remainder = divmod(label, 25)
    b, c = divmod(remainder, 5)
    return a, b, c


def expanded_train(axes, packet):
    training = [0] * (3 * N)
    for panel, labels in zip(axes[:6], packet[:6]):
        features = [exact_digits(label) for label in labels]
        for pupil, values in enumerate(zip(*features)):
            masks = [defaultdict(set), defaultdict(set)]
            for axis, windows in enumerate(panel):
                for a, b, c in windows.values():
                    pattern = values[a], values[b], values[c]
                    masks[axis][pattern].update((a, b, c))
            for chart, patterns in enumerate(PATTERNS):
                along = set()
                across = set()
                for triple in patterns:
                    along.update(masks[0][triple])
                    across.update(masks[1][triple])
                training[N * pupil + chart] += len(along & across)
    return training


@lru_cache(maxsize=150)
def partition_members(rank):
    reference = MAPS[rank]
    profile = {frozenset(i for i, r in enumerate(reference) if r == role) for role in ROLES}
    return tuple((chart, mapping) for chart, mapping in enumerate(MAPS)
                 if {frozenset(i for i, r in enumerate(mapping) if r == role) for role in ROLES} == profile)


def local_orders(paths, lines, labels, selected):
    pupil, rank = divmod(selected, N)
    digits = [exact_digits(label)[pupil] for label in labels]
    result = {}
    for chart, mapping in partition_members(rank):
        recorded = replay_roles(paths, lines, [mapping[digit] for digit in digits], ROLES)
        result[pupil * N + chart] = recorded, panel_fields(recorded)
    assert len(result) == 6 and selected in result
    score = result[selected][1][1]
    rival = max(metrics[1] for chart, (_, metrics) in result.items() if chart != selected)
    return max(Fraction(), score - rival), result


def replay_score(axes, lines, packet):
    training = expanded_train(axes, packet)
    chart = training.index(max(training))
    details = [local_orders(paths, parts, labels, chart)
               for paths, parts, labels in zip(axes[6:], lines[6:], packet[6:])]
    margins = [margin for margin, _ in details]
    return chart, training, details, sorted(margins)[-2]


def replay_null(puzzle, packet, receipt, statistic, rotate):
    axes, lines, partitions, rings = puzzle
    rng = random.Random(receipt["null_seed"])
    drawer = independent_rotation if rotate else independent_draw
    partitions = rings if rotate else partitions
    moved = [0] * 9
    ge = 0
    tries = max_tries = 0
    selected = Counter()
    histogram = Counter()
    detailed = "null_statistic_counts" in receipt
    for _ in range(399):
        panels = []
        for i, (values, group) in enumerate(zip(packet, partitions)):
            candidate, attempted = drawer(values, group, rng)
            panels.append(candidate)
            moved[i] += candidate != values
            tries += attempted
            max_tries = max(max_tries, attempted)
        if statistic > 0 or detailed:
            chart, _, _, value = replay_score(axes, lines, panels)
            ge += value >= statistic
            selected[chart] += 1
            histogram[value] += 1
        else:
            ge += 1
    p = Fraction(ge + 1, 400)
    moves = sum(n > 0 for n in moved[6:]) >= 2
    passed = statistic > 0 and p <= Fraction(1, 20) and moves
    assert receipt["null_ge_observed"] == ge and receipt["inclusive_p"] == float(p)
    assert receipt["null_attempts_total"] == tries and receipt["null_attempts_max"] == max_tries
    assert receipt["null_role_movement_draws_per_panel"] == moved and receipt["moves"] == moves
    assert receipt["passes"] == passed
    if detailed:
        assert receipt["null_selected_counts"] == [list(pair) for pair in sorted(selected.items())]
        assert receipt["null_statistic_counts"] == [[str(value), count] for value, count in sorted(histogram.items())]
    return passed and p <= Fraction(1, 40)


def check_eye(puzzle, packet, receipt):
    axes, lines, _, _ = puzzle
    chart, training, details, statistic = replay_score(axes, lines, packet)
    pupil, rank = divmod(chart, N)
    assert [pupil, list(MAPS[rank])] == receipt["nominated_chart"] and receipt["menu_size"] == 450
    qualifies = []
    for mode in ("label", "rotate"):
        expected = receipt[mode]
        assert training == expected["training_counts"] and chart == expected["setting"]
        assert statistic == Fraction(expected["statistic"])
        for (margin, orders), row in zip(details, expected["heldout"]):
            assert margin == Fraction(row["local_margin"]) and (margin > 0) == row["qualifies"]
            detail, _ = orders[chart]
            assert sorted(detail[1]) == row["crossing_indices"]
            assert all({tuple(cells) for cells in accepted} == set(windows.values())
                       for accepted, windows in zip(row["accepted_triples"], detail[-1]))
            assert all({tuple(cells) for cells in observed} == set(raw)
                       for observed, raw in zip(row["interior_triples"], detail[2]))
            for comparison in row["all_orders"]:
                raw, (fields, score, _) = orders[comparison["setting"]]
                assert raw[4] == Fraction(comparison["expected"]) and score == Fraction(comparison["local_score"])
                assert fields == [comparison["accepted_counts_axis_by_orientation"], comparison["crossings"],
                                  comparison["interior_starts"], comparison["crossed_interior_starts"]]
        qualifies.append(replay_null(puzzle, packet, expected, statistic, mode == "rotate"))
    assert receipt["passes"] == all(qualifies)
    return {"chart": chart, "training_settings": len(training), "null_draws": 798, "statistic": str(statistic),
            "p": [receipt[mode]["inclusive_p"] for mode in ("label", "rotate")]}


def literal_upper_bounds(axes, values):
    from expanded import full_train

    panels = load_geometry()
    limits = []
    for physical, labels, panel in zip(axes[6:], values[6:], panels[6:]):
        exact = expanded_train([physical], [labels])
        assert exact == full_train([panel], [labels])
        limits.append(exact)
    rows = []
    for number in (2, 3):
        extrema = [sorted(counts)[-number] for counts in zip(*limits)]
        maximum = max(extrema)
        rows.append({"panels": number, "max_shared_minimum": maximum,
                     "charts": [i for i, count in enumerate(extrema) if count == maximum]})
    return {"by_panel_chart": limits, "bounds": rows}


def check_calibration(puzzle, receipt):
    from expanded import cases
    from screen import ARMS

    panels = load_geometry()
    axes, lines, partitions, _ = puzzle
    result = Counter({arm: 0 for arm in ARMS})
    for proposed, published in zip(cases(panels), receipt["reports"]):
        index, true_chart, phases, locations, packets = proposed
        assert index == published["case"] and true_chart == published["true_chart"]
        assert phases == published["phases"] and list(map(len, locations)) == published["motif_counts"]
        pupil, rank = divmod(true_chart, N)
        role_mapping = MAPS[rank]
        for i, (native, live, hists) in enumerate(zip(axes, locations, partitions)):
            label_sets = [packet[i] for packet in packets]
            for group in hists:
                bags = [Counter(labels[j] for j in group) for labels in label_sets]
                assert bags[0] == bags[1] == bags[2]
            native_windows = [set(axis.values()) for axis in native]
            for h, v, slot in live:
                assert h.cells in native_windows[0] and v.cells in native_windows[1]
                for arm, labels in enumerate(label_sets):
                    order = ROLES if arm < 2 else tuple((role + phases[i]) % 3 for role in ROLES)
                    roles = [role_mapping[exact_digits(label)[pupil]] for label in labels]
                    assert tuple(roles[j] for j in h.cells) == order
                    v_order = tuple(roles[j] for j in v.cells)
                    if arm == 1:
                        assert v_order != order and v_order[slot] == order[slot] and set(v_order) == set(order)
                    else:
                        assert v_order == order
        for name, packet in zip(ARMS, packets):
            selected, _, details, statistic = replay_score(axes, lines, packet)
            expected = published["arms"][name]
            assert selected == expected["setting"] and statistic == Fraction(expected["statistic"])
            assert [margin for margin, _ in details] == list(map(Fraction, expected["margins"]))
            grades = [replay_null(puzzle, packet, row, statistic, mode == 1)
                      for mode, row in enumerate(expected["grade"])]
            assert all(grades) == expected["passes"]
            result[name] += expected["passes"]
        print(f"Expanded replay {index:02} {dict(result)}", flush=True)
    assert result == receipt["passes"]
    return {"cases": len(receipt["reports"]), "passes": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibration", action="store_true")
    args = parser.parse_args()
    assert N == 150
    start = perf_counter()
    raw = physical_panels()
    slots = [slots_from_rows(panel) for panel in raw.values()]
    axes = [direct_windows(panel) for panel in slots]
    lines = [rows_of_windows(panel) for panel in axes]
    partitions = [[sorted(cell for key, cell in panel.items() if key[2] == down) for down in (0, 1)]
                  for panel in slots]
    rings = [native_rings(panel) for panel in slots]
    puzzle = axes, lines, partitions, rings
    values = [[cell[3] for cell in panel] for panel in raw.values()]
    target = json.loads((OUT / "expanded_eye.json").read_text())
    report = {"eye": check_eye(puzzle, values, target), "literal": literal_upper_bounds(axes, values),
              "eye_elapsed_seconds": perf_counter() - start}
    write_receipt("expanded_replay.json", report)
    if args.calibration:
        start = perf_counter()
        calibration = json.loads((OUT / "expanded_calibrate.json").read_text())
        report["calibration"] = check_calibration(puzzle, calibration)
        report["calibration_elapsed_seconds"] = perf_counter() - start
        write_receipt("expanded_replay.json", report)
    print({"eye": report["eye"], "literal_bounds": report["literal"]["bounds"],
           "calibration": report.get("calibration"), "calibration_elapsed_seconds": report.get("calibration_elapsed_seconds")})


if __name__ == "__main__":
    main()
