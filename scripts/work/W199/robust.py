"""Bound how many exceptions an inventory hypothesis has to absorb."""

import random
import signal
from collections import Counter
from dataclasses import replace
from itertools import combinations
from time import perf_counter

import affine
import equations
from support import MATRIX_FORMS, PHASE_ASSIGNMENTS, euler_nulls, matrix_label
from trial import MENU, SHORT_NAMES, load_eyes, matched_nulls, now, write_json


FIELD = affine.FIELD
SIZES = (30, 43, 69)
SEED = 20261206199
ZERO = (0,) * FIELD


def tail_by_sort(counts, sizes):
    ordered = sorted(counts)
    return tuple(sum(ordered[:len(ordered) - size]) for size in sizes)


def tail_by_frequency(counts, sizes):
    frequencies = sorted(Counter(counts).items())
    tails = []
    for size in sizes:
        remaining = len(counts) - size
        excluded = 0
        for weight, multiplicity in frequencies:
            taken = min(remaining, multiplicity)
            excluded += taken * weight
            remaining -= taken
            if remaining == 0:
                break
        tails.append(excluded)
    return tuple(tails)


def projected_histogram(body, phase, matrix, independent):
    left = [0] * FIELD
    right = [0] * FIELD
    a, b, c, d = affine.inverse(matrix)
    for index in range(phase, len(body) - 1, 2):
        x, y = body[index:index + 2]
        if independent:
            u, v = equations.equation_pair((x, y), matrix, (0, 0), False)
        else:
            u, v = (a * x + b * y) % FIELD, (c * x + d * y) % FIELD
        left[u] += 1
        right[v] += 1
    return tuple(left), tuple(right)


def combine_explicit(rows, phases):
    lanes = (rows[i][phase] for i, phase in enumerate(phases))
    left, right = zip(*lanes)
    return tuple(map(sum, zip(*left))), tuple(map(sum, zip(*right)))


def combine_shared(rows, index=0, left=ZERO, right=ZERO):
    if index == len(rows):
        yield left, right
        return
    for first, second in rows[index]:
        next_left = tuple(a + b for a, b in zip(left, first))
        next_right = tuple(a + b for a, b in zip(right, second))
        yield from combine_shared(rows, index + 1, next_left, next_right)


def lane_tails(left, right, check=False):
    sorted_tails = tail_by_sort(left, SIZES), tail_by_sort(right, SIZES)
    if check:
        frequencies = tail_by_frequency(left, SIZES), tail_by_frequency(right, SIZES)
        assert sorted_tails == frequencies
    return tuple(zip(*sorted_tails))


def bound_scores(tails):
    return [sum(pair) for pair in tails], [max(pair) for pair in tails]


def certificate(packet, matrix, independent):
    rows = [tuple(projected_histogram(body, p, matrix, False) for p in (0, 1)) for body in packet]
    if independent:
        rows_check = [
            tuple(projected_histogram(body, p, matrix, True) for p in (0, 1)) for body in packet
        ]
        assert rows == rows_check
    phase_scores = []
    for phases, (left, right) in zip(PHASE_ASSIGNMENTS, combine_shared(rows)):
        if independent:
            assert (left, right) == combine_explicit(rows_check, phases)
        phase_scores.append(bound_scores(lane_tails(left, right, check=independent)))
    scores_by_kind = tuple(zip(*phase_scores))
    mins = [list(map(min, zip(*scores))) for scores in scores_by_kind]
    if not independent:
        return mins
    local = [
        tuple(zip(*(bound_scores(lane_tails(*phase, check=True)) for phase in row)))
        for row in rows
    ]
    relaxed_local = [[[min(pair) for pair in zip(*kind)] for kind in panel] for panel in local]
    return {
        "common_phase_exception_bounds": [phase_scores[i][0] for i in (0, -1)],
        "common_phase_wire_substitution_bounds": [phase_scores[i][1] for i in (0, -1)],
        "min_exception_cells": mins[0],
        "min_wire_substitutions": mins[1],
        "by_panel_with_panel_offsets": [
            {"body": name, "min_exception_cells": panel[0], "min_wire_substitutions": panel[1]}
            for name, panel in zip(SHORT_NAMES, relaxed_local)
        ],
        "summed_panel_offset_exception_bounds": list(map(sum, zip(*(p[0] for p in relaxed_local)))),
        "summed_panel_offset_wire_bounds": list(map(sum, zip(*(p[1] for p in relaxed_local)))),
    }


def fixed_phase_tails(packet, matrix, phases):
    rows = [
        (projected_histogram(body, phase, matrix, True),)
        for body, phase in zip(packet, phases)
    ]
    return combine_explicit(rows, (0,) * len(rows))


def controls():
    rng = random.Random(SEED)
    for _ in range(128):
        counts = tuple(rng.randrange(12) for _ in range(rng.randint(3, 10)))
        sizes = tuple(range(1, len(counts) + 1))
        total = sum(counts)
        exact = tuple(
            min(total - sum(subset) for subset in combinations(counts, size))
            for size in sizes
        )
        assert tail_by_sort(counts, sizes) == tail_by_frequency(counts, sizes) == exact
    records = []
    for matrix in MATRIX_FORMS:
        base = next(s for s in MENU if s.matrix == matrix and not s.swapped)
        for index in range(4):
            size = (30, 69)[index % 2]
            inventory = rng.sample(range(FIELD), size)
            vector = (rng.randrange(FIELD), rng.randrange(FIELD))
            phases = tuple(rng.randrange(2) for _ in affine.LENGTHS)
            planted = [
                equations.encode(rng.choices(inventory, k=length - phase),
                                 replace(base, phase=phase, vector=vector))
                for length, phase in zip(affine.LENGTHS, phases)
            ]
            left, right = fixed_phase_tails(planted, matrix, phases)
            assert tail_by_sort(left, (size,)) == tail_by_sort(right, (size,)) == (0,)
            eligible = [
                (panel, i)
                for panel, (wire, phase) in enumerate(zip(planted, phases))
                for i in range(phase, len(wire) - (len(wire) - phase) % 2)
            ]
            damaged = list(map(list, planted))
            changed = rng.sample(eligible, 8)
            for panel, i in changed:
                damaged[panel][i] = (damaged[panel][i] + rng.randrange(1, FIELD)) % FIELD
            projected = fixed_phase_tails(damaged, matrix, phases)
            left, right = (tail_by_frequency(row, (size,))[0] for row in projected)
            assert left + right <= 16 and max(left, right) <= 8
            scale, shift = rng.randrange(1, FIELD), rng.randrange(FIELD)
            recoded = [tuple((scale * x + shift) % FIELD for x in wire) for wire in damaged]
            check = fixed_phase_tails(recoded, matrix, phases)
            assert [sorted(lane) for lane in check] == [sorted(lane) for lane in projected]
            records.append({
                "matrix": matrix, "replicate": index, "inventory_size": size, "phases": phases,
                "corrupted_positions": changed, "common_chart_recoding": (scale, shift),
                "corruption_lane_tails": (left, right),
            })
    return records


def null_summaries(draws):
    return [
        [certificate(packet, matrix, independent=False) for matrix in MATRIX_FORMS]
        for packet, _ in draws
    ]


def main():
    signal.alarm(300)
    started = now()
    timer = perf_counter()
    plants = controls()
    packet, _, _ = load_eyes()
    eye = [certificate(packet, matrix, independent=True) for matrix in MATRIX_FORMS]
    shuffle = null_summaries(matched_nulls(packet))
    euler = null_summaries(euler_nulls(packet, len(shuffle)))
    assert len(shuffle) == len(euler) == 39
    record = {
        "started_utc": started,
        "finished_utc": now(),
        "seconds": perf_counter() - timer,
        "seed": SEED,
        "toy_histograms": 128,
        "planted_controls": plants,
        "inventory_sizes": SIZES,
        "matrix_order": [matrix_label(matrix) for matrix in MATRIX_FORMS],
        "eye": eye,
        "shuffle_minima_by_matrix_and_score": shuffle,
        "euler_minima_by_matrix_and_score": euler,
    }
    write_json("robust", record)
    print({"seconds": record["seconds"], "plants": len(plants), "eye": eye})


if __name__ == "__main__":
    main()
