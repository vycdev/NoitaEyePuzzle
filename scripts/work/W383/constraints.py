"""Census of the repeat constraints implied by the canonical two-hand order."""

from collections import Counter
from itertools import groupby
from time import perf_counter

from model import ALPHABET, ARMS, MODULUS, PREFIXES, RESULTS, chart_orders, from_rows, inverse
from physical_replay import replace_values, synthetic_wire, turn_forward
from trial import compare_geometry, edition_halves, read_carriers, write_json


def groups(cells):
    offset = 0
    for (pair, side), group in groupby(cells, key=lambda cell: (cell.pair, cell.side)):
        values = tuple(cell.value for cell in group)
        yield pair, side, offset, values
        offset += len(values)


def independent_inverse(panel, bank, charts, self_update):
    rank = dict(zip(bank, ALPHABET))
    result = []
    phase = 0
    old_pair = -1
    for pair, side, _, values in groups(panel.cells[2:]):
        if pair != old_pair:
            phase = 0
            old_pair = pair
        indices = [charts[side].index(rank[value]) for value in values]
        if self_update:
            previous = [0] + [q + 1 for q in indices]
            sequence = [(q - before) % MODULUS for q, before in zip(indices, previous)]
        elif side == 0:
            sequence = indices
            phase = sum(p + 1 for p in sequence)
        else:
            sequence = [(q - phase) % MODULUS for q in indices]
        result.extend(ALPHABET[p] for p in sequence)
    return "".join(result)


def width_and_pulse_checks():
    for n in range(1, 257):
        wire = synthetic_wire((2, n))
        panel = from_rows(wire.rows)
        compare_geometry(panel, wire)
        if [cell.side for cell in panel.cells[:2]] != [0, 1]:
            raise AssertionError("Two-cell indicator does not sit on the right")
        if panel.midpoint_sums != (5, 3 * n - 1):
            raise AssertionError("Incorrect physical extent formula")
        actual = [cell.side for cell in panel.cells[2:]]
        if actual != [0] * ((n + 1) // 2) + [1] * (n // 2):
            raise AssertionError("Incorrect closed-form split")
        for k, slot in enumerate(wire.slots[2:]):
            if min(x for _, x in slot.pupils) != 3 * k or 6 * k == 3 * n - 1:
                raise AssertionError("Leftmost-coordinate formula failed")

    fixture = synthetic_wire((2, 10, 2))
    bank = list(range(MODULUS))
    ranks = {number: number for number in bank}
    for arm in ARMS:
        orders = chart_orders(PREFIXES, arm.swapped)
        for rank, char in enumerate(ALPHABET):
            expected = char + "BCDEFGHIJKL"
            original, rows = turn_forward(fixture, expected, orders, bank, ALPHABET, arm.self_update)
            panel = from_rows(rows)
            if independent_inverse(panel, bank, orders, arm.self_update) != expected:
                raise AssertionError("Closed-form decoder failed on supplied plant")
            changed = original.copy()
            changed[2] = ALPHABET.index(orders[0][(rank + 1) % MODULUS])
            alternate = replace_values(fixture, changed)
            panel = from_rows(alternate.rows)
            primary = inverse(panel, ranks, orders, arm.self_update)
            secondary = independent_inverse(panel, bank, orders, arm.self_update)
            target = 1 if arm.self_update else 5
            change_indices = {0} | set(range(target, target + (1 if arm.self_update else 5)))
            if primary != secondary or {i for i in range(len(expected)) if expected[i] != primary[i]} != change_indices:
                raise AssertionError("All-rank pulse affects unexpected slots")
            replay, alternate_rows = turn_forward(alternate, primary, orders, bank, ALPHABET, arm.self_update)
            if replay != changed or alternate_rows != alternate.rows:
                raise AssertionError("All-rank pulse failed physical replay")


def pair_constraints(blocks, adjacency_only=False):
    for _, _, start, block in blocks:
        for j in range(len(block)):
            range_i = range(max(0, j - 1), j) if adjacency_only else range(j)
            for i in range_i:
                yield start + i, j - i, block[i] == block[j]


def equality_masks(text, lags):
    masks = {}
    for lag in lags:
        count = len(text) - lag
        packed = bytearray((count + 7) // 8)
        for i, (a, b) in enumerate(zip(text, text[lag:])):
            if a == b:
                packed[i // 8] |= 1 << (i % 8)
        masks[lag] = int.from_bytes(packed, "little")
    return masks


def bitset_count(text_length, payload_length, masks, constraints):
    slots = max(0, text_length - payload_length + 1)
    possible = (1 << slots) - 1
    for index, lag, equal in constraints:
        match = masks[lag] >> index
        possible &= match if equal else ~match
        if possible == 0:
            break
    return possible


def number_of_ones(bits):
    return bin(bits).count("1")


def signature(sequence):
    first = {}
    return tuple(first.setdefault(item, i) for i, item in enumerate(sequence))


def count_direct(text, length, blocks):
    regions = [(start, start + len(block), signature(block)) for _, _, start, block in blocks]
    adjacent = [(start + i, block[i] == block[i + 1]) for _, _, start, block in blocks
                for i in range(len(block) - 1)]
    # Apply one failing local requirement at a time to all candidate windows.
    # This route works with literal text indices and signatures, never packed bitsets.
    available = range(max(0, len(text) - length + 1))
    for offset, expects_equal in adjacent:
        available = [start for start in available
                     if (text[start + offset] == text[start + offset + 1]) == expects_equal]
        if not available:
            break
    matched = [start for start in available if all(
        signature(text[start + lo:start + hi]) == expected for lo, hi, expected in regions
    )]
    return available, matched


def census(text, length, blocks, masks):
    no_double = bitset_count(len(text), length, masks, pair_constraints(blocks, True))
    all_pairs = bitset_count(len(text), length, masks, pair_constraints(blocks))
    direct_adjacent, direct_full = count_direct(text, length, blocks)
    for direct, bits in ((direct_adjacent, no_double), (direct_full, all_pairs)):
        # Match the full survivor sets, including their window offsets.
        packed = bytearray((max(0, len(text) - length + 1) + 7) // 8)
        for start in direct:
            packed[start // 8] |= 1 << (start % 8)
        if int.from_bytes(packed, "little") != bits:
            raise AssertionError("Disagreement on exact surviving corpus starts")
    return {"windows": max(0, len(text) - length + 1),
            "adjacency_compatible": number_of_ones(no_double), "pattern_compatible": number_of_ones(all_pairs)}


def fixture_census():
    fixture = synthetic_wire((2, 8))
    bank = list(range(MODULUS))
    orders = chart_orders(PREFIXES)
    text = "ABACDEFG"
    values, rows = turn_forward(fixture, text, orders, bank, ALPHABET)
    physical = from_rows(rows)
    blocks = list(groups(physical.cells[2:]))
    if list(map(len, (block for _, _, _, block in blocks))) != [4, 4]:
        raise AssertionError("Wrong equality fixture geometry")
    # Remove a nonadjacent repeat in the offered plaintext while keeping all adjacent relations.
    bad = "ABQCDEFG"
    mutated = replace_values(fixture, values[:2] + [(value + 17) % MODULUS for value in values[2:]])
    renamed = list(groups(from_rows(mutated.rows).cells[2:]))
    controls = []
    for named, source, relations, expected in (
        ("synthetic-invariant", text, blocks, (1, 1)),
        ("nonadjacent-repeat-removed", bad, blocks, (1, 0)),
        ("cipher-label-permutation", text, renamed, (1, 1)),
    ):
        record = census(source, len(source), relations, equality_masks(source, range(1, 4)))
        if (record["adjacency_compatible"], record["pattern_compatible"]) != expected:
            raise AssertionError(f"Broken repeat census control: {named}")
        controls.append({"fixture": named, **record})
    return controls


def shuffle_support(blocks, bank, left_name, right_name):
    rank = {value: i for i, value in enumerate(bank)}
    left = {pair: values for pair, side, _, values in blocks if side == 0}
    right = {pair: values for pair, side, _, values in blocks if side == 1}
    left_size, right_size = len(left_name), len(right_name)
    report = []
    for pair in sorted(left.keys() | right.keys()):
        hist = Counter(rank[value] for value in left.get(pair, ()))
        shuffled_counts = [hist[i] for i in range(left_size)]
        phase_fixed = len(set(count % MODULUS for count in shuffled_counts)) == 1
        right_values = right.get(pair, ())
        report.append({
            "row_pair": pair, "left_prefix_histogram": shuffled_counts, "phase_fixed": phase_fixed,
            "left_cells": len(left.get(pair, ())), "left_order_sensitive": sum(shuffled_counts),
            "right_cells": len(right_values), "right_cells_fixed_phase": len(right_values) if phase_fixed else 0,
            "right_cells_fixed_character": sum(rank[glyph] >= right_size for glyph in right_values)
            if phase_fixed else 0,
        })
    return report


def main():
    start = perf_counter()
    width_and_pulse_checks()
    controls = fixture_census()
    panels, _, bank = read_carriers()
    ranks = {number: i for i, number in enumerate(bank)}
    blocks_by_panel = {}
    geometries = {}
    comparisons = 0
    for name, panel in panels.items():
        blocks = list(groups(panel.cells[2:]))
        for arm in ARMS:
            orders = chart_orders(PREFIXES, arm.swapped)
            closed = independent_inverse(panel, bank, orders, arm.self_update)
            if closed != inverse(panel, ranks, orders, arm.self_update):
                raise AssertionError(f"{name}: closed-form inverse mismatch")
            comparisons += len(closed)
        blocks_by_panel[name] = blocks
        geometries[name] = {
            "half_rows": len(blocks), "pairs": sum(len(values) * (len(values) - 1) // 2 for _, _, _, values in blocks),
            "adjacent": sum(len(values) - 1 for _, _, _, values in blocks),
            "equal_pairs": sum(equal for _, _, equal in pair_constraints(blocks)),
            "equal_adjacent": sum(equal for _, _, equal in pair_constraints(blocks, True)),
            "literal_prefix_support": shuffle_support(blocks, bank, *PREFIXES),
            "swapped_prefix_support": shuffle_support(blocks, bank, *PREFIXES[::-1]),
        }
    longest = max(len(block) for blocks in blocks_by_panel.values() for _, _, _, block in blocks)
    scan = {}
    for language in ("EN", "FI"):
        ordinary = edition_halves(language)[1]
        letters = "".join(c for c in ordinary if c in ALPHABET[:29])
        for mode, text in (("spaced", ordinary), ("letters", letters)):
            masks = equality_masks(text, range(1, longest))
            scan[f"{language}-{mode}"] = {
                name: census(text, len(panels[name].cells) - 2, blocks, masks)
                for name, blocks in blocks_by_panel.items()
            }
    write_json(RESULTS / "constraints.json", {
        "width_checks": 256, "all_rank_pulse_checks": MODULUS * len(ARMS),
        "closed_form_eye_characters": comparisons, "census_controls": controls,
        "geometry": geometries, "census": scan, "wall_seconds": perf_counter() - start,
    })
    for source, panels in scan.items():
        print(source, sum(row["windows"] for row in panels.values()),
              sum(row["adjacency_compatible"] for row in panels.values()),
              sum(row["pattern_compatible"] for row in panels.values()))


if __name__ == "__main__":
    main()
