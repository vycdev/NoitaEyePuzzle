"""Repertoire compatibility with independently chosen resets at row-pair boundaries."""

import itertools
import json
import random
from pathlib import Path
from time import perf_counter, process_time

from . import repertoire, replay, run


SEED = 377683


def min_segments(count, compatible):
    shortest = {0: 0}
    for stop in range(1, count + 1):
        reached = [shortest[start] + 1 for start in range(stop)
                   if start in shortest and compatible[start, stop]]
        if reached:
            shortest[stop] = min(reached)
    return shortest.get(count)


def exhaustive_partitions(count, compatible):
    for cuts in range(count):
        for internal in itertools.combinations(range(1, count), cuts):
            boundaries = (0,) + internal + (count,)
            if all(compatible[a, b] for a, b in zip(boundaries, boundaries[1:])):
                return cuts + 1
    return None


def segment_bounds(groups, alphabet, palette, head):
    rows = len(groups)
    compatible = {}
    summary = []
    for start in range(rows):
        for stop in range(start + 1, rows + 1):
            body = tuple(itertools.chain.from_iterable(groups[start:stop]))
            bad = []
            for d in range(len(alphabet)):
                positions = repertoire.eligible_positions(alphabet, palette, d)
                count = repertoire.bad_minimum(body, positions, head)
                reference = repertoire.assignment_minimum(body, alphabet, palette, d, head)
                assert count == reference
                bad.append(count)
            compatible[start, stop] = sum(count == 0 for count in bad)
            summary.append({
                "start_row_pair": start, "stop_row_pair_exclusive": stop,
                "minimum_bad": min(bad), "compatible_shifts": compatible[start, stop],
            })
    minimum = min_segments(rows, compatible)
    assert minimum == exhaustive_partitions(rows, compatible)
    singletons = [row for row in summary if row["stop_row_pair_exclusive"] == row["start_row_pair"] + 1]
    return {
        "minimum_segments": minimum,
        "incompatible_row_pairs": sum(item["minimum_bad"] > 0 for item in singletons),
        "sum_row_pair_minimum_bad": sum(item["minimum_bad"] for item in singletons),
        "segment_shift_views": len(summary) * len(alphabet),
        "segments": summary,
    }


def csv_groups(panel, chart, skip_clear):
    columns, values, _, wire = panel
    rank = {label: i for i, label in enumerate(chart)}
    _, csv_columns, csv_values = replay.unpack(wire)
    assert columns == csv_columns and values == csv_values
    start = 2 if skip_clear else 1
    grouped = itertools.groupby(
        zip(wire[start:], csv_columns[start:], csv_values[start:]),
        key=lambda cell: cell[0][0],
    )
    return [tuple((col % 9, rank[c]) for _, col, c in group) for _, group in grouped]


def prove_indexing_invariance(source):
    _, alphabet, wheels = source
    checks = 0
    for wheel in wheels:
        for displacement in range(len(alphabet)):
            turned = replay.turned(wheel, displacement)
            input_from_base = dict(zip(turned, alphabet))
            conventional = {
                wheel[(wheel.index(plain) + displacement) % len(wheel)]: plain
                for plain in alphabet
            }
            for cipher in alphabet:
                plain_a = input_from_base[cipher]
                plain_b = conventional[cipher]
                assert plain_a == plain_b or plain_a in alphabet[:26] and plain_b in alphabet[:26]
                for palette in repertoire.PALETTES.values():
                    assert (plain_a in palette) == (plain_b in palette)
                    checks += 1
    return checks


def audit_controls(source):
    tiny = segment_bounds((((0, 2),), ((0, 3),)), "ABCDE", {"A"}, 2)
    assert tiny["minimum_segments"] == 2 and tiny["incompatible_row_pairs"] == 0
    rng = random.Random(SEED)
    heldout = {language: run.halves(language)[1] for language in ("EN", "FI")}
    source_checks = 0
    for language, case, panel, _, text, frame in run.plant_cases(heldout):
        widths = run.plot_widths(len(text) + 1, case + panel)
        displacements = rng.sample(range(run.MODULUS), len(widths))
        order = list(run.CANONICAL)
        rng.shuffle(order)
        for palette in repertoire.PALETTES.values():
            plain = "".join(char if char in palette else " " for char in text)
            body_offset = 0
            wire = [frame]
            for i, (count, d) in enumerate(zip(widths, displacements)):
                columns = [3 * (j // 2) + j % 2 for j in range(count)]
                if i == 0:
                    columns = columns[1:]
                chosen = plain[body_offset:body_offset + len(columns)]
                wire.extend(replay.encode(chosen, columns, d, 1, order,
                                          source[2], source[1], run.PLANT_CHART)[1:])
                body_offset += len(columns)
            assert body_offset == len(text)
            csv_wire = replay.pack(wire, widths)
            rows, columns, values = replay.unpack(csv_wire)
            assert values == wire
            groups = csv_groups((columns, values, rows, csv_wire), run.PLANT_CHART, False)
            assert len(groups) == len(displacements)
            for group, d in zip(groups, displacements):
                allowed = repertoire.eligible_positions(run.ALPHABET, palette, d)
                assert repertoire.bad_minimum(group, allowed, 26) == 0
                assert repertoire.assignment_minimum(group, run.ALPHABET, palette, d, 26) == 0
                source_checks += 1
            if panel == 0:
                full = segment_bounds(groups, run.ALPHABET, palette, 26)
                assert full["minimum_segments"] is not None
                assert full["minimum_segments"] <= len(displacements)
    return {"rng_seed": SEED, "positive_row_replays": source_checks,
            "positive_whole_panel_partition_audits": 16,
            "tiny_required_segments": tiny["minimum_segments"]}


def main():
    utc, t0, c0 = run.utc(), perf_counter(), process_time()
    source = replay.source(run.SOURCE)
    turning_equivalence = prove_indexing_invariance(source)
    controls = audit_controls(source)
    geometry, chart = run.supplied_eye()
    bounds = {}
    views = 0
    for framing, clear in (("canonical", False), ("clear66", True)):
        bounds[framing] = {}
        for name, panel in geometry.items():
            groups = csv_groups(panel, chart, clear)
            bounds[framing][name] = {}
            for key, palette in repertoire.PALETTES.items():
                bound = segment_bounds(groups, run.ALPHABET, palette, 26)
                views += bound["segment_shift_views"]
                bounds[framing][name][key] = bound
    result = {
        "start_utc": utc, "end_utc": run.utc(),
        "wall_seconds": perf_counter() - t0, "cpu_seconds": process_time() - c0,
        "code": run.pin(Path(__file__).resolve()),
        "controls": controls, "eye_segment_shift_views": views,
        "conventional_indexing_palette_checks": turning_equivalence, "bounds": bounds,
    }
    run.write_json(run.RESULTS / "row_resets.json", result)
    print(json.dumps({key: result[key] for key in ("start_utc", "end_utc", "wall_seconds",
                                                   "eye_segment_shift_views", "controls")}))


if __name__ == "__main__":
    main()
