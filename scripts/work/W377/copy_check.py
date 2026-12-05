"""Check conditional exact copies against the displacement of column-selected wheels."""

import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter, process_time

from . import replay, run


REGISTERED = run.ROOT / "results/fixsize_2041_20261128/STAGE0.json"
HEAD = 26
SEED = 377246
ALL = frozenset(range(run.MODULUS))


def support(left, right, same_slot):
    if left >= HEAD and right >= HEAD:
        return {(left - right) % run.MODULUS}
    if left >= HEAD:
        differences = range(left - HEAD + 1, left + 1)
    elif right >= HEAD:
        differences = range(-right, HEAD - right)
    elif same_slot and left == right:
        return {0}
    else:
        differences = range(1 - HEAD, HEAD)
    result = {d % run.MODULUS for d in differences}
    if same_slot and left != right:
        result.discard(0)
    return result


def enumerated_support(left, right, same_slot):
    wheel_positions = tuple(range(run.MODULUS))
    left_positions = wheel_positions[:HEAD] if left < HEAD else (left,)
    right_positions = wheel_positions[:HEAD] if right < HEAD else (right,)
    return {
        (a - b) % run.MODULUS
        for a in left_positions for b in right_positions
        if not same_slot or (a == b) == (left == right)
    }


def audit_support():
    for left in range(run.MODULUS):
        for right in range(run.MODULUS):
            for same_slot in (False, True):
                assert support(left, right, same_slot) == enumerated_support(left, right, same_slot)
    assert not support(26, 27, False) & support(27, 29, False)
    assert 0 not in support(3, 5, True) and 0 in support(3, 5, False)
    assert support(3, 3, True) == {0}
    return 2 * run.MODULUS**2


def physical_plant(text, start, width, phase, frame, sign, order, source):
    middle = start + 1 + width // 2
    before = run.plot_widths(middle, phase)
    if before[-1] % 2 == 0:
        before[-1] -= 1
        before.append(1)
    widths = before + run.plot_widths(len(text) + 1 - middle, phase + len(before))
    assert sum(before) == middle and before[-1] % 2 == 1
    assert start + 1 < middle < start + width + 1
    planned_columns = [
        3 * (i // 2) + (i % 2) for length in widths for i in range(length)
    ]
    raw_wire = replay.encode(text, planned_columns[1:], frame, sign, order,
                             source[2], source[1], run.PLANT_CHART)
    wire = replay.pack(raw_wire, widths)
    _, columns, values = replay.unpack(wire)
    assert planned_columns == columns and raw_wire == values
    glyph_ranks = {glyph: rank for rank, glyph in enumerate(run.PLANT_CHART)}
    return [(columns[i + 1] % 9, glyph_ranks[values[i + 1]]) for i in range(len(text))]


def copied_plants(windows, source):
    rng = random.Random(SEED)
    controls = Counter()
    for language in ("EN", "FI"):
        text = "".join(run.ALPHABET[rank] for rank in run.halves(language)[1])
        for window in windows:
            length_a, length_b = [run.LENGTHS[panel] for panel in window["bodies"]]
            i, j = window["starts"]
            n = window["width"]
            a = rng.randrange(len(text) - length_a + 1)
            b = rng.randrange(len(text) - length_b + 1)
            left = text[a:a + length_a]
            right = text[b:b + j] + left[i:i + n] + text[b + j + n:b + length_b]
            frame_a, frame_b = rng.sample(range(125), 2)
            for mask, reverse, sign in run.MASKS:
                order = run.CANONICAL[::-1] if reverse else run.CANONICAL
                first = physical_plant(left, i, n, 0, frame_a, sign, order, source)
                second = physical_plant(right, j, n, 2, frame_b, sign, order, source)
                difference = sign * (frame_a - frame_b) % run.MODULUS
                for (u, a_rank), (v, b_rank) in zip(first[i:i + n], second[j:j + n]):
                    assert difference in support(a_rank, b_rank, u == v)
                    assert difference in enumerated_support(a_rank, b_rank, u == v)
                    controls["alignments"] += 1
                controls[f"{language}_{mask}"] += 1
    return dict(controls)


def registered_coordinates(receipt):
    windows = []
    for window in receipt["windows"]:
        a, b = [run.NAMES[index] for index in window["bodies"]]
        i, j = window["starts"]
        width = window["width"]
        assert i >= window["fork"] and j >= window["fork"]
        assert j - i == window["clock_offset"]
        windows.append([(a, i + k, b, j + k) for k in range(width)])
    assert sum(map(len, windows)) == receipt["window_occurrences"] == 281
    assert len(set(it for window in windows for it in window)) == receipt["unique_pairs"] == 246
    return windows


def check_windows(geometry, chart, windows, source, literal):
    glyph_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    by_csv = {}
    for name, (_, _, _, wire) in geometry.items():
        _, columns, ranks = replay.unpack(wire)
        by_csv[name] = (columns, [glyph_ranks[c] for c in ranks[1:]], ranks[0])

    all_pairs = sorted(set(cell for window in windows for cell in window))
    groups = defaultdict(list)
    for coordinate in all_pairs:
        a, i, b, j = coordinate
        groups[a, b].append(coordinate)

    supports = {}
    suffix_pairs = {}
    exact_literal = {row["mask"]: {} for row in literal}
    for a, i, b, j in all_pairs:
        coordinate = (a, i, b, j)
        cols_a, ranks_a, frame_a = by_csv[a]
        cols_b, ranks_b, frame_b = by_csv[b]
        ca, cb = ranks_a[i], ranks_b[j]
        sa, sb = cols_a[i + 1] % 9, cols_b[j + 1] % 9
        expected = support(ca, cb, sa == sb)
        assert expected == enumerated_support(ca, cb, sa == sb)
        supports[coordinate] = expected
        suffix_pairs[coordinate] = ca >= HEAD and cb >= HEAD
        for row, (_, _, sign) in zip(literal, run.MASKS):
            order = row["order"]
            _, alphabet, wheels = source
            pa = replay.turned(wheels[order[sa]], sign * frame_a).index(alphabet[ca])
            pb = replay.turned(wheels[order[sb]], sign * frame_b).index(alphabet[cb])
            assert alphabet[pa] == row["text"][a][i]
            assert alphabet[pb] == row["text"][b][j]
            same = pa == pb
            assert not same or sign * (frame_a - frame_b) % run.MODULUS in expected
            exact_literal[row["mask"]][coordinate] = same

    def summary(coordinates):
        compatible = set(ALL).intersection(*(supports[cell] for cell in coordinates))
        counts = Counter(d for cell in coordinates for d in supports[cell])
        return {
            "alignments": len(coordinates),
            "both_suffix": sum(suffix_pairs[cell] for cell in coordinates),
            "common_relative_displacements": len(compatible),
            "max_possible_equalities": max(counts.values(), default=0),
            "literal_equalities": {
                mask: sum(matches[cell] for cell in coordinates)
                for mask, matches in exact_literal.items()
            },
        }

    windows_result = [summary(window) for window in windows]
    panel_pairs = {f"{a}/{b}": summary(coords) for (a, b), coords in groups.items()}
    return {
        "windows": windows_result,
        "panel_pairs": panel_pairs,
        "unique_both_suffix": sum(suffix_pairs.values()),
        "literal_equalities": {mask: sum(checks.values()) for mask, checks in exact_literal.items()},
        "lower_bound_mismatches": sum(data["alignments"] - data["max_possible_equalities"]
                                      for data in panel_pairs.values()),
    }


def main():
    t0, c0, utc = perf_counter(), process_time(), run.utc()
    receipt = json.loads(REGISTERED.read_text(encoding="utf-8"))
    assert len(receipt["windows"]) == 18 and receipt["eye_glyph_reads"] == 0
    windows = registered_coordinates(receipt)
    source = replay.source(run.SOURCE)
    checked = audit_support()
    controls = copied_plants(receipt["windows"], source)
    geometry, chart = run.supplied_eye()
    literal = json.loads((run.RESULTS / "trial.json").read_text(encoding="utf-8"))["actual"]
    result = {
        "start_utc": utc, "end_utc": run.utc(),
        "wall_seconds": perf_counter() - t0, "cpu_seconds": process_time() - c0,
        "input": run.pin(REGISTERED), "code": run.pin(Path(__file__).resolve()),
        "full_support_table_checks": checked, "synthetic_seed": SEED, "plants": controls,
        **check_windows(geometry, chart, windows, source, literal),
    }
    run.write_json(run.RESULTS / "copy_check.json", result)
    print(json.dumps({key: result[key] for key in ("literal_equalities", "lower_bound_mismatches",
                                                   "unique_both_suffix", "wall_seconds")}))


if __name__ == "__main__":
    main()
