"""Independently replay every primary and order-margin calibration decision."""

import json
import random
from collections import Counter
from fractions import Fraction
from time import perf_counter

from geometry import MENU, OUT, load_geometry, write_receipt
from independent import (decode, direct_train, direct_windows, independent_draw, independent_rotation,
                         local_grades, native_rings, physical_panels, rows_of_windows, slots_from_rows)
from screen import ARMS, plants


def independent_grade(axes, lines, packet, phase):
    support = direct_train(axes, packet)
    selected = support.index(max(support))
    grade = [local_grades(paths, plane, labels, selected, phase)
             for paths, plane, labels in zip(axes[6:], lines[6:], packet[6:])]
    margins = [value for _, _, value, _ in grade]
    return selected, support, margins, sorted(margins)[-2]


def check_motifs(axes, true_chart, phases, locations, packets, partitions):
    pupil, order = MENU[true_chart]
    checked = 0
    for index, (axis, native) in enumerate(zip(axes, locations)):
        possible_horizontal = set(axis[0].values())
        possible_vertical = set(axis[1].values())
        actual = [packet[index] for packet in packets]
        assert all(all(a != b for a, b in zip(row, row[1:])) for row in actual)
        for strata in partitions[index]:
            expected = Counter(actual[0][i] for i in strata)
            assert all(Counter(other[i] for i in strata) == expected for other in actual[1:])
        occupied = set()
        for horizontal, vertical, slot in native:
            assert horizontal.cells in possible_horizontal and vertical.cells in possible_vertical
            union = set(horizontal.cells) | set(vertical.cells)
            assert len(union) == 5 and not occupied.intersection(union)
            assert horizontal.cells[slot] == vertical.cells[slot]
            occupied |= union
            for arm, labels in enumerate(actual):
                h = tuple(decode(labels[i])[pupil] for i in horizontal.cells)
                v = tuple(decode(labels[i])[pupil] for i in vertical.cells)
                expected = order if arm < 2 else tuple((role + phases[index]) % 3 for role in order)
                assert h == expected
                if arm == 1:
                    assert v != expected and v[slot] == expected[slot] and set(v) == set(expected)
                else:
                    assert v == expected
                checked += 1
    assert all(set(phases[i:i + 3]) == {0, 1, 2} for i in range(0, 9, 3))
    return checked


def audit_null(puzzle, packet, statistic, receipt, rotation, phase):
    axes, lines, partitions, rings = puzzle
    rng = random.Random(receipt["null_seed"])
    exceed = 0
    total_attempts = max_attempts = 0
    moved = [0] * len(packet)
    drawer = independent_rotation if rotation else independent_draw
    grouping = rings if rotation else partitions
    for _ in range(399):
        labels = []
        for i, (values, group) in enumerate(zip(packet, grouping)):
            draw, attempts = drawer(values, group, rng)
            moved[i] += any(decode(a) != decode(b) for a, b in zip(draw, values))
            total_attempts += attempts
            max_attempts = max(max_attempts, attempts)
            labels.append(draw)
        # All comparison statistics are nonnegative, so a zero threshold ties or loses to all draws.
        if statistic == 0:
            exceed += 1
        else:
            _, _, _, value = independent_grade(axes, lines, labels, phase)
            exceed += value >= statistic
    p = Fraction(exceed + 1, 400)
    movable = sum(count > 0 for count in moved[6:]) >= 2
    passes = statistic > 0 and movable and p <= Fraction(1, 20)
    assert exceed == receipt["null_ge_observed"] and float(p) == receipt["inclusive_p"]
    assert total_attempts == receipt["null_attempts_total"] and max_attempts == receipt["null_attempts_max"]
    assert moved == receipt["null_role_movement_draws_per_panel"] and movable == receipt["moves"]
    assert passes == receipt["passes"]
    return passes


def audit_calibration(panels, puzzle, phase, case_rows):
    axes, lines, partitions, _ = puzzle
    seed = 2081010 if phase else 208010
    arm_passes = Counter({arm: 0 for arm in ARMS})
    motif_checks = 0
    for proposed, published in zip(plants(panels, seed=seed), case_rows):
        index, true_chart, phases, locations, packets = proposed
        assert index == published["case" if phase else "index"]
        assert true_chart == published["true_chart" if phase else "true_setting"]
        assert phases == published["phases"] and list(map(len, locations)) == published["motif_counts"]
        motif_checks += check_motifs(axes, true_chart, phases, locations, packets, partitions)
        for arm, packet in zip(ARMS, packets):
            receipt = published["arms"][arm]
            selected, training, local, statistic = independent_grade(axes, lines, packet, phase)
            assert selected == receipt["setting"] and training == receipt["training_counts"]
            assert statistic == Fraction(receipt["statistic"])
            if phase:
                assert local == list(map(Fraction, receipt["margins"]))
                bag = audit_null(puzzle, packet, statistic, receipt["grade"][0], False, True)
                rotate = audit_null(puzzle, packet, statistic, receipt["grade"][1], True, True)
                assert receipt["passes"] == (bag and rotate)
            else:
                assert sum(value > 0 for value in local) == receipt["qualifying_heldout"]
                assert receipt["passes"] == audit_null(puzzle, packet, statistic, receipt, False, False)
            arm_passes[arm] += receipt["passes"]
        print(f"{'Phase' if phase else 'Primary'} replay {index:02} {dict(arm_passes)}", flush=True)
    return {"passes": arm_passes, "motif_checks": motif_checks, "cases": len(case_rows)}


def main():
    panels = load_geometry()
    native = physical_panels()
    slots = [slots_from_rows(panel) for panel in native.values()]
    axes = [direct_windows(panel) for panel in slots]
    lines = [rows_of_windows(panel) for panel in axes]
    partitions = [[sorted(cell for slot, cell in panel.items() if slot[2] == down) for down in (0, 1)]
                  for panel in slots]
    rings = [native_rings(panel) for panel in slots]
    puzzle = axes, lines, partitions, rings
    result = {}
    for name in ("calibrate", "phase_calibrate"):
        start = perf_counter()
        receipt = json.loads((OUT / f"{name}.json").read_text())
        result[name] = audit_calibration(panels, puzzle, name.startswith("phase"),
                                         receipt.get("cases", receipt.get("scores")))
        assert result[name]["passes"] == receipt["passes"]
        result[name]["elapsed_seconds"] = perf_counter() - start
        write_receipt("calibration_replay.json", result)
    print(result)


if __name__ == "__main__":
    main()
