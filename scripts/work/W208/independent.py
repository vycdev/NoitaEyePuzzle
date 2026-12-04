"""Replay W208 from physical rows and direct window/placement enumeration."""

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from time import perf_counter

from geometry import MENU, OUT, ROOT, cover_counts, load_geometry, write_receipt

sys.path.insert(0, str(ROOT / "scripts/work/W086"))
from replay import physical_panels


def slots_from_rows(raw_panel):
    pair_counts = Counter()
    slots = {}
    for cell, (pair, kind, _, _) in enumerate(raw_panel):
        tile, down = divmod(pair_counts[pair], 2)
        assert ("up", "down")[down] == kind
        slots[pair, tile, down] = cell
        pair_counts[pair] += 1
    return {slot: cell for slot, cell in slots.items()
            if cell > 24 and (slot[0], slot[1], 1 - slot[2]) in slots}


def shift(slot, axis, distance):
    pair, column, orientation = slot
    if axis == 0:
        return pair, column + distance, orientation
    return pair + distance, column, orientation


def direct_windows(slots):
    result = []
    for axis in range(2):
        starts = {}
        for slot in slots:
            path = [shift(slot, axis, step) for step in (0, 1, 2)]
            if all(point in slots for point in path):
                starts[slot] = tuple(slots[point] for point in path)
        result.append(starts)
    return result


@lru_cache(maxsize=125)
def decode(label):
    quotient, last = divmod(label, 5)
    first, second = divmod(quotient, 5)
    return first % 3, second % 3, last % 3


def accepted(axes, roles, order):
    return [{slot: cells for slot, cells in axis.items()
             if tuple(roles[cell] for cell in cells) == order} for axis in axes]


def occupied(accepted_axis):
    return {cell for cells in accepted_axis.values() for cell in cells}


def direct_train(geometry, packet):
    counts = [0] * len(MENU)
    for axes, labels in zip(geometry[:6], packet[:6]):
        features = [decode(label) for label in labels]
        for pupil, row in enumerate(zip(*features)):
            lookups = [defaultdict(set), defaultdict(set)]
            for axis, windows in enumerate(axes):
                for cells in windows.values():
                    pattern = tuple(row[cell] for cell in cells)
                    if len(set(pattern)) == 3:
                        lookups[axis][pattern].update(cells)
            for order_rank, (_, order) in enumerate(MENU[6 * pupil:6 * pupil + 6]):
                counts[6 * pupil + order_rank] += len(lookups[0][order] & lookups[1][order])
    return counts


@lru_cache(maxsize=4096)
def line_polynomials(line):
    """Enumerate legal sets on a single short line before combining lines."""
    counts = Counter()
    incidence = defaultdict(Counter)

    def visit(index, chosen):
        if index == len(line):
            number = len(chosen) // 3
            counts[number] += 1
            for cell in chosen:
                incidence[cell][number] += 1
            return
        visit(index + 1, chosen)
        cells = set(line[index])
        if not (cells & chosen):
            visit(index + 1, cells | chosen)

    visit(0, set())
    return counts, incidence


def product(left, right, cap):
    coefficients = Counter()
    for a, first in left.items():
        for b, second in right.items():
            if a + b <= cap:
                coefficients[a + b] += first * second
    return coefficients


@lru_cache(maxsize=8192)
def plane_coverage(lines, count):
    if not count:
        return {}
    line_factors = [line_polynomials(line) for line in lines]
    prefix = [Counter({0: 1})]
    for coefficients, _ in line_factors:
        prefix.append(product(prefix[-1], coefficients, count))
    denominator = prefix[-1][count]
    assert denominator
    suffix = Counter({0: 1})
    result = {}
    for index in reversed(range(len(line_factors))):
        coefficients, incidence = line_factors[index]
        others = product(prefix[index], suffix, count)
        for cell, polynomial in incidence.items():
            numerator = sum(ways * others[count - k] for k, ways in polynomial.items())
            result[cell] = Fraction(numerator, denominator)
        suffix = product(suffix, coefficients, count)
    assert suffix[count] == denominator
    assert sum(result.values()) == 3 * count
    return result


def rows_of_windows(axes):
    result = []
    for axis, starts in enumerate(axes):
        by_orientation = [defaultdict(list), defaultdict(list)]
        for (pair, column, down), cells in starts.items():
            by_orientation[down][(pair, column)[axis]].append(cells)
        result.append([tuple(tuple(line) for line in grouped.values()) for grouped in by_orientation])
    return result


def replay_panel(axes, lines, labels, setting):
    pupil, order = MENU[setting]
    roles = tuple(decode(label)[pupil] for label in labels)
    return replay_roles(axes, lines, roles, order)


def replay_roles(axes, lines, roles, order):
    accepted_axes = accepted(axes, roles, order)
    crossings = occupied(accepted_axes[0]) & occupied(accepted_axes[1])
    counts = [[sum(slot[2] == down for slot in part) for down in (0, 1)] for part in accepted_axes]
    interior = []
    crossed = []
    for axis, part in enumerate(accepted_axes):
        starts_inside = []
        crossed_inside = []
        for slot, cells in part.items():
            previous = shift(slot, axis, -1)
            if previous in axes[axis]:
                assert previous not in part
                assert tuple(roles[cell] for cell in axes[axis][previous]) != order
                starts_inside.append(cells)
                if crossings.intersection(cells):
                    crossed_inside.append(cells)
        interior.append(starts_inside)
        crossed.append(crossed_inside)
    expected = Fraction()
    for down in (0, 1):
        h = plane_coverage(lines[0][down], counts[0][down])
        v = plane_coverage(lines[1][down], counts[1][down])
        expected += sum(h[cell] * v[cell] for cell in h.keys() & v.keys())
    return counts, crossings, interior, crossed, expected, accepted_axes


def panel_fields(replayed):
    counts, crossings, interior, crossed, expectation, _ = replayed
    excess = len(crossings) - expectation
    qualifies = excess > 0 and bool(crossed[0])
    fields = [counts, len(crossings), list(map(len, interior)), list(map(len, crossed))]
    return fields, excess if qualifies else Fraction(), qualifies


def independent_draw(labels, strata, random_source):
    bags = [[labels[position] for position in positions] for positions in strata]
    for attempt in range(1, 4097):
        for bag in bags:
            random_source.shuffle(bag)
        assignments = {position: value
                       for positions, bag in zip(strata, bags)
                       for position, value in zip(positions, bag)}
        candidate = [assignments.get(position, original) for position, original in enumerate(labels)]
        if not any(candidate[i - 1] == candidate[i] for i in range(1, len(candidate))):
            return candidate, attempt
    raise RuntimeError("Independent replay capped")


def native_rings(slots):
    rings = []
    for (row, column, orientation), up in slots.items():
        if orientation == 0 and (row, column, 1) in slots:
            if (row, column - 1, 0) not in slots or (row, column - 1, 1) not in slots:
                rings.append([])
            rings[-1].append((up, slots[row, column, 1]))
    return tuple(tuple(ring) for ring in rings)


def independent_rotation(labels, rings, random_source):
    for attempt in range(1, 4097):
        candidate = labels.copy()
        offsets = [random_source.randrange(len(ring)) for ring in rings]
        for ring, offset in zip(rings, offsets):
            for index, (up, down) in enumerate(ring):
                source_up, source_down = ring[(index + offset) % len(ring)]
                candidate[up] = labels[source_up]
                candidate[down] = labels[source_down]
        if all(candidate[i] != candidate[i - 1] for i in range(1, len(candidate))):
            for ring in rings:
                before = [(labels[up], labels[down]) for up, down in ring]
                after = [(candidate[up], candidate[down]) for up, down in ring]
                assert any(after == before[k:] + before[:k] for k in range(len(ring)))
            return candidate, attempt
    raise RuntimeError("Independent rotation capped")


def local_grades(axes, lines, label, chart, phase):
    if not phase:
        detail = replay_panel(axes, lines, label, chart)
        fields, value, _ = panel_fields(detail)
        return detail, fields, value, {}
    first = chart - chart % 6
    rivals = {other: replay_panel(axes, lines, label, other) for other in range(first, first + 6)}
    grades = {other: panel_fields(value) for other, value in rivals.items()}
    fields, score, _ = grades[chart]
    margin = max(Fraction(), score - max(value for other, (_, value, _) in grades.items() if other != chart))
    return rivals[chart], fields, margin, {other: (value, grades[other]) for other, value in rivals.items()}


def verify_observed(geometry, lines, labels, receipt, phase):
    training = direct_train(geometry, labels)
    assert training == receipt["training_counts"]
    selection = training.index(max(training))
    assert selection == receipt["setting"]
    observed = []
    for axes, tuples, glyphs, row in zip(geometry[6:], lines[6:], labels[6:], receipt["heldout"]):
        detail, fields, score, rivals = local_grades(axes, tuples, glyphs, selection, phase)
        counts, crossings, interior, crossed, expectation, accepted_axes = detail
        assert fields == [row["accepted_counts_axis_by_orientation"], row["crossings"],
                          row["interior_starts"], row["crossed_interior_starts"]]
        assert expectation == Fraction(row["expected"])
        assert len(crossings) - expectation == Fraction(row["excess"])
        assert (score > 0) == row["qualifies"]
        assert sorted(crossings) == row["crossing_indices"]
        assert all({tuple(cells) for cells in saved} == set(actual.values())
                   for saved, actual in zip(row["accepted_triples"], accepted_axes))
        assert all({tuple(cells) for cells in saved} == set(actual)
                   for saved, actual in zip(row["interior_triples"], interior))
        if phase:
            assert score == Fraction(row["local_margin"])
            for saved in row["all_orders"]:
                result, (metrics, local_score, _) = rivals[saved["setting"]]
                assert Fraction(saved["expected"]) == result[4]
                assert Fraction(saved["local_score"]) == local_score
                assert metrics == [saved["accepted_counts_axis_by_orientation"], saved["crossings"],
                                   saved["interior_starts"], saved["crossed_interior_starts"]]
        observed.append(score)
    statistic = sorted(observed)[-2]
    assert statistic == Fraction(receipt["statistic"])
    return selection, statistic


def replay_eye(labels, geometry, lines, partitions, receipt, *, phase=False, rings=None):
    selection, statistic = verify_observed(geometry, lines, labels, receipt, phase)
    rng = random.Random(receipt["null_seed"])
    null_exceed = 0
    attempts_total = 0
    max_attempts = 0
    moved = [0] * 9
    for expected_chart, expected_statistic, expected_panels in receipt["null_rows"]:
        if rings is None:
            pairs = [independent_draw(panel, strata, rng) for panel, strata in zip(labels, partitions)]
        else:
            pairs = [independent_rotation(panel, row_rings, rng) for panel, row_rings in zip(labels, rings)]
        packet = [draw for draw, _ in pairs]
        attempts_total += sum(attempt for _, attempt in pairs)
        max_attempts = max(max_attempts, max(attempt for _, attempt in pairs))
        for i, (draw, original) in enumerate(zip(packet, labels)):
            for strata in partitions[i]:
                assert Counter(draw[cell] for cell in strata) == Counter(original[cell] for cell in strata)
            moved[i] += any(decode(a) != decode(b) for a, b in zip(draw, original))
        draws_training = direct_train(geometry, packet)
        chart = draws_training.index(max(draws_training))
        assert chart == expected_chart
        ranks = []
        for axes, row_lines, panel, expected_fields in zip(geometry[6:], lines[6:], packet[6:], expected_panels):
            _, fields, rank, _ = local_grades(axes, row_lines, panel, chart, phase)
            assert fields == expected_fields
            ranks.append(rank)
        null_value = sorted(ranks)[-2]
        assert null_value == Fraction(expected_statistic)
        null_exceed += null_value >= statistic
    assert receipt["null_ge_observed"] == null_exceed
    assert receipt["inclusive_p"] == (1 + null_exceed) / 400
    assert receipt["null_attempts_total"] == attempts_total and receipt["null_attempts_max"] == max_attempts
    assert receipt["null_role_movement_draws_per_panel"] == moved
    return {"selected_chart": selection, "statistic": str(statistic), "null_draws": len(receipt["null_rows"]),
            "null_tail_count": null_exceed, "inclusive_p": receipt["inclusive_p"]}


def compare_geometry(raw, geometry, slots):
    main = load_geometry()
    for index, (panel, axes, native_slots) in enumerate(zip(main, geometry, slots)):
        assert panel.name == tuple(raw)[index]
        assert set(panel.eligible) == set(native_slots.values())
        for axis, (primary, independent) in enumerate(zip(panel.windows, axes)):
            assert {(window.cells, window.orientation, window.interior) for window in primary} == {
                (cells, slot[2], shift(slot, axis, -1) in independent)
                for slot, cells in independent.items()}
    return sum(len(axis) for panel in geometry for axis in panel)


def tiny_placements():
    cases = 0
    for size in range(3, 10):
        all_starts = range(size - 2)
        for mask in range(1 << len(all_starts)):
            starts = tuple(i for i in all_starts if mask & (1 << i))
            cells = tuple(range(size))
            for n in range(1 + size // 3):
                valid = [choice for choice in combinations(starts, n)
                         if all(right - left >= 3 for left, right in zip(choice, choice[1:]))]
                if not valid:
                    continue
                observed = Counter(cell for choice in valid for start in choice for cell in range(start, start + 3))
                counts, denominator = cover_counts(cells, starts, n)
                assert +Counter(counts) == observed and denominator == len(valid)
                independent = plane_coverage((tuple(cells[i:i + 3] for i in starts),), n)
                assert {cell: p for cell, p in independent.items() if p} == {
                    cell: Fraction(weight, len(valid)) for cell, weight in observed.items()}
                cases += 1
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eye", action="store_true")
    parser.add_argument("--phase", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    raw = physical_panels()
    slots = [slots_from_rows(panel) for panel in raw.values()]
    axes = [direct_windows(panel) for panel in slots]
    lines = [rows_of_windows(panel) for panel in axes]
    strata = [[sorted(cell for slot, cell in panel.items() if slot[2] == down) for down in (0, 1)]
              for panel in slots]
    results = {"physical_cells": sum(map(len, raw.values())), "centroid_windows": compare_geometry(raw, axes, slots),
               "tiny_placements": tiny_placements()}
    labels = [[cell[3] for cell in raw[name]] for name in raw]
    if args.eye:
        receipt = json.loads((OUT / "eye.json").read_text())
        results["eye"] = replay_eye(labels, axes, lines, strata, receipt)
    if args.phase:
        receipt = json.loads((OUT / "phase_eye.json").read_text())
        rings = [native_rings(panel) for panel in slots]
        results["phase_label"] = replay_eye(labels, axes, lines, strata, receipt["label"], phase=True)
        results["phase_rotate"] = replay_eye(labels, axes, lines, strata, receipt["rotate"],
                                             phase=True, rings=rings)
    results["elapsed_seconds"] = perf_counter() - start
    write_receipt("replay.json", results)
    print(results)


if __name__ == "__main__":
    main()
