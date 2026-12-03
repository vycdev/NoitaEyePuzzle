"""Certify lower bounds on the source alphabet without choosing a key."""

import random
import signal
from collections import Counter
from dataclasses import replace
from itertools import product
from time import perf_counter

import affine
import equations
from trial import MENU, PREFIX, SHORT_NAMES, load_eyes, matched_nulls, now, write_json
from gate import euler_draw


PHASE_ASSIGNMENTS = tuple(product((0, 1), repeat=9))
MATRIX_FORMS = tuple(dict.fromkeys(setting.matrix for setting in MENU))
PLANT_SEED = 20261204199
EULER_SEED = 20261205199


def pairs(body, phase):
    return zip(body[phase::2], body[phase + 1::2])


def mask_projection(body, phase, inv, swapped):
    a, b, c, d = inv
    left = right = 0
    for x, y in pairs(body, phase):
        left |= 1 << ((a * x + b * y) % affine.FIELD)
        right |= 1 << ((c * x + d * y) % affine.FIELD)
    return (right, left) if swapped else (left, right)


def equation_projection(body, phase, matrix, swapped):
    left = set()
    right = set()
    for index in range(phase, len(body) - 1, 2):
        x, y = equations.equation_pair(body[index:index + 2], matrix, (0, 0), swapped)
        left.add(x)
        right.add(y)
    return left, right


def width(mask):
    return bin(mask).count("1")


def same_projection(masks, sets):
    return all(
        mask == sum(1 << value for value in support)
        for mask, support in zip(masks, sets)
    )


def certificates(packet, matrix, swapped=False):
    inv = affine.inverse(matrix)
    bit_rows = [
        tuple(mask_projection(body, phase, inv, swapped) for phase in (0, 1))
        for body in packet
    ]
    set_rows = [
        tuple(equation_projection(body, phase, matrix, swapped) for phase in (0, 1))
        for body in packet
    ]
    for mask_phases, set_phases in zip(bit_rows, set_rows):
        assert all(same_projection(masks, sets) for masks, sets in zip(mask_phases, set_phases))

    all_supports = []
    for phases in PHASE_ASSIGNMENTS:
        left = right = 0
        left_check = set()
        right_check = set()
        for phase, masks, supports in zip(phases, bit_rows, set_rows):
            left |= masks[phase][0]
            right |= masks[phase][1]
            left_check.update(supports[phase][0])
            right_check.update(supports[phase][1])
        sizes = (width(left), width(right))
        assert sizes == (len(left_check), len(right_check))
        all_supports.append(sizes)

    panel_counts = [
        [list(map(width, phase)) for phase in body]
        for body in bit_rows
    ]
    return all_supports, panel_counts


def summarize(supports, panels):
    bounds = list(map(max, supports))
    return {
        "common_phase_lane_counts": [supports[0], supports[-1]],
        "minimum_with_independent_phases": min(bounds),
        "phase_assignment_counts_by_bound": dict(sorted(Counter(bounds).items())),
        "panel_phase_lane_counts": panels,
        "panel_minimum_with_independent_phase_and_offset": [min(map(max, row)) for row in panels],
    }


def matrix_label(matrix):
    labels = [f"{s.word} {s.orientation} {s.arm}" for s in MENU
              if s.phase == 0 and not s.swapped and s.matrix == matrix]
    return " / ".join(labels)


def matrix_menu(packet):
    output = {}
    for matrix in MATRIX_FORMS:
        full, panels = certificates(packet, matrix)
        if any(s.matrix == matrix and s.swapped for s in MENU):
            reversed_pairs, reversed_panels = certificates(packet, matrix, swapped=True)
            assert reversed_pairs == [(right, left) for left, right in full]
            assert reversed_panels == [[pair[::-1] for pair in phases] for phases in panels]
        aliases = [s for s in MENU if s.phase == 0 and s.matrix == matrix and s.arm == "diagonal"]
        if aliases:
            assert len(aliases) == 2 and aliases[0].transform == aliases[1].transform
        output[matrix_label(matrix)] = summarize(full, panels)
    return output


def positive_controls():
    rng = random.Random(PLANT_SEED)
    body_checks = []
    for matrix in MATRIX_FORMS:
        base = next(s for s in MENU if s.matrix == matrix and not s.swapped)
        for index in range(8):
            size = (30, 69)[index % 2]
            alphabet = rng.sample(range(affine.FIELD), size)
            phases = tuple(rng.randrange(2) for _ in range(9))
            lengths = (n - phase for n, phase in zip(affine.LENGTHS, phases))
            source = [tuple(rng.choices(alphabet, k=length)) for length in lengths]
            common = tuple(rng.sample(range(1, affine.FIELD), 2))
            offsets = [tuple(rng.sample(range(1, affine.FIELD), 2)) for _ in phases]
            counts = []
            for vectors in ([common] * 9, offsets):
                settings = [replace(base, phase=p, vector=v) for p, v in zip(phases, vectors)]
                packet = [equations.encode(plain, s) for plain, s in zip(source, settings)]
                support, panels = certificates(packet, matrix)
                planted_count = support[PHASE_ASSIGNMENTS.index(phases)]
                assert all(max(row[phase]) <= size for row, phase in zip(panels, phases))
                counts.append(planted_count)
            assert max(counts[0]) <= size
            body_checks.append({
                "matrix": matrix, "replicate": index, "source_inventory": size,
                "source_ranks": alphabet, "true_phases": phases, "common_vector": common,
                "panel_vectors": offsets, "pooled_truth_phase_counts": counts,
            })

        source = tuple(value for i in range(affine.FIELD) for value in (i, -i % affine.FIELD))
        full = equations.encode(source, replace(base, phase=0))
        spans, _ = certificates([full] * 9, matrix)
        assert spans[0] == (affine.FIELD, affine.FIELD)
    return body_checks


def euler_nulls(packet, count):
    rng = random.Random(EULER_SEED)
    seen = {packet}
    for _ in range(count):
        for attempt in range(1, 129):
            candidate = tuple(
                body[:PREFIX - 1] + tuple(euler_draw(body[PREFIX - 1:], rng))
                for body in packet
            )
            if candidate not in seen:
                break
        else:
            raise RuntimeError("no distinct Euler null after 128 packet proposals")
        for before, after in zip(packet, candidate):
            assert len(before) == len(after) and before[:PREFIX] == after[:PREFIX]
            assert (before[0], before[-1]) == (after[0], after[-1])
            assert Counter(before) == Counter(after)
            assert Counter(zip(before, before[1:])) == Counter(zip(after, after[1:]))
            assert all(a != b for a, b in zip(after, after[1:]))
        seen.add(candidate)
        yield candidate, attempt


def null_results(nulls):
    for candidate, attempts in nulls:
        output = matrix_menu(candidate)
        yield {
            "attempts": attempts,
            "min_with_independent_phases": {
                matrix: row["minimum_with_independent_phases"] for matrix, row in output.items()
            },
        }


def main():
    signal.alarm(300)
    started = now()
    timer = perf_counter()
    plants = positive_controls()
    packet, _, _ = load_eyes()
    eye = matrix_menu(packet)
    shuffle = list(null_results(matched_nulls(packet)))
    euler = list(null_results(euler_nulls(packet, len(shuffle))))
    assert len(shuffle) == len(euler) == 39
    record = {
        "started_utc": started,
        "finished_utc": now(),
        "seconds": perf_counter() - timer,
        "body_order": SHORT_NAMES,
        "matrix_forms": len(MATRIX_FORMS),
        "phase_assignments_per_form": len(PHASE_ASSIGNMENTS),
        "plant_seed": PLANT_SEED,
        "positive_plants": plants,
        "euler_seed": EULER_SEED,
        "eye": eye,
        "shuffle": shuffle,
        "euler": euler,
    }
    write_json("support", record)
    print({"seconds": record["seconds"], "plants": len(plants), "eye": eye})


if __name__ == "__main__":
    main()
