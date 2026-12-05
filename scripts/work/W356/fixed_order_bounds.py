"""Verify chart-independent lower bounds with the literal block order fixed."""

import itertools
import json
import random
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from order_and_nulls import EMIT, PRIMARY, blocks, emit_encode, local_draws, original_draws
from physical_audit import reference_route
import replay
from support_bounds import PALETTES, PALETTE_STRINGS
from trial import (
    ALPHABET, PLANT_CHART, RANK, RESULTS, decode_plan, pin, read_eyes, synthetic_panel, write_json,
)

SETTINGS = (*PRIMARY, *EMIT)
SIZE = len(ALPHABET)


def shift_histograms(panels, setting):
    observed = defaultdict(Counter)
    for panel in panels:
        if setting.mode == "emit_clock":
            shifts = [RANK[setting.add_key[(clock + i) % len(setting.add_key)]]
                      for start, end, clock in blocks(panel, setting.reset) for i in range(end - start)]
        else:
            shifts = [shift for _, shift in decode_plan(setting, panel.pairs[2:])]
        reference = [shift for _, shift in reference_route(setting, panel.raw_widths)]
        assert shifts == reference and len(shifts) == len(panel.raw) - 2
        for glyph, shift in zip(panel.raw[2:], shifts):
            observed[glyph][shift] += 1
    return observed


@lru_cache(maxsize=131072)
def cost_row(histogram, palette):
    total = sum(count for _, count in histogram)
    costs = [total] * SIZE
    for shift, count in histogram:
        for letter in palette:
            costs[(letter + shift) % SIZE] -= count
    direct = [sum(count for shift, count in histogram if (rank - shift) % SIZE not in palette)
              for rank in range(SIZE)]
    assert costs == direct
    return tuple(costs)


def count_bits(value):
    return bin(value).count("1")


def masks_for_thresholds(costs, highest):
    by_cost = [0] * (highest + 1)
    for rank, count in enumerate(costs):
        by_cost[count] |= 1 << rank
    masks = []
    current = 0
    for mask in by_cost[:-1]:
        current |= mask
        masks.append(current)
    return masks


def best_cut(domains):
    ordered = sorted(domains, key=lambda glyph: (count_bits(domains[glyph]), glyph))
    union = 0
    largest, n_labels, best_union = 0, 0, 0
    for length, glyph in enumerate(ordered, 1):
        union |= domains[glyph]
        deficit = length - count_bits(union)
        if deficit > largest:
            largest, n_labels, best_union = deficit, length, union
    if not largest:
        return None
    return ordered[:n_labels], best_union, largest


def threshold_certificate(costs, highest):
    masks = {glyph: masks_for_thresholds(row, highest) for glyph, row in costs.items()}
    total_bound, cuts = 0, []
    for threshold in range(1, highest + 1):
        cut = best_cut({glyph: masks[glyph][threshold - 1] for glyph in costs})
        if cut is None:
            continue
        glyphs, union, deficit = cut
        direct = sorted({rank for glyph in glyphs for rank, count in enumerate(costs[glyph])
                         if count < threshold})
        assert union == sum(1 << rank for rank in direct)
        assert deficit == len(glyphs) - len(direct)
        total_bound += deficit
        cuts.append({"at_least_this_many_violations": threshold, "labels": glyphs,
                     "ranks_with_fewer_violations": direct, "label_deficit": deficit})
    return total_bound, cuts


def support_profile(panels, setting, chart):
    hist = shift_histograms(panels, setting)
    ranked = {glyph: rank for rank, glyph in enumerate(chart)}
    maximum_occurrences = max(sum(row.values()) for row in hist.values())
    report = {}
    for (name, _), palette in zip(PALETTE_STRINGS, PALETTES):
        costs = {glyph: cost_row(tuple(sorted(counts.items())), palette) for glyph, counts in hist.items()}
        bound, cuts = threshold_certificate(costs, maximum_occurrences)
        direct_sorted_chart = sum(costs[glyph][ranked[glyph]] for glyph in costs)
        assert bound <= direct_sorted_chart
        report[name] = {"min_outside_cells": bound, "fixed_chart_outside_cells": direct_sorted_chart,
                        "positive_threshold_cuts": cuts}
    return report


def controls():
    rng = random.Random(202612033565)
    matrices = []
    for n, entries in ((2, range(3)), (3, range(2))):
        matrices.extend(dict(enumerate(tuple(values[i:i + n] for i in range(0, n * n, n))))
                        for values in itertools.product(entries, repeat=n * n))
    for size, draws in ((4, 256), (5, 128)):
        for _ in range(draws):
            matrices.append({i: tuple(rng.randrange(6) for _ in range(size)) for i in range(size)})
    tight = 0
    for matrix in matrices:
        optimum = min(sum(matrix[i][j] for i, j in enumerate(order))
                      for order in itertools.permutations(range(len(matrix))))
        lower, _ = threshold_certificate(matrix, max(max(row) for row in matrix.values()))
        assert 0 <= lower <= optimum
        tight += lower == optimum
    toy_costs = {11: cost_row(((0, 1), (27, 1)), frozenset({29}))}
    toy_outside, _ = threshold_certificate(toy_costs, 2)
    assert toy_outside == min(toy_costs[11]) == 1
    english = "WE WALKED PAST THE OLD MILL, AND THE KEEPER OPENED THE GATE."
    finnish = "KULJIMME VANHAN MYLLYN OHI, JA MYLLÄRI AVASI PORTIN."
    chart = tuple(reversed(PLANT_CHART))
    plants = 0
    for setting in SETTINGS:
        for text in (english, finnish):
            widths = (8, 13, len(text) + 2 - 21)
            encode = emit_encode if setting.mode == "emit_clock" else replay.encode
            raw = encode(text, setting, chart, widths, 124)
            panel = synthetic_panel("positive", raw, widths)
            report = support_profile([panel], setting, chart)
            for name in ("with_prose_punctuation", "also_digits", "also_w004_lowercase"):
                assert report[name]["min_outside_cells"] == report[name]["fixed_chart_outside_cells"] == 0
            assert report["letters_space"]["fixed_chart_outside_cells"] == 2
            plants += 1
    return {"tiny_exhaustive_matrices": len(matrices), "tight_tiny_bounds": tight,
            "toy_unavoidable_outside_cells": toy_outside, "scrambled_chart_plant_panels": plants}


def compact(profile):
    return {name: record["min_outside_cells"] for name, record in profile.items()}


def check_sorted_chart(literal_counts, panel_names, label, packet, per_panel):
    by_panel = literal_counts[label]
    for i, (name, _) in enumerate(PALETTE_STRINGS):
        assert packet[name]["fixed_chart_outside_cells"] == sum(by_panel[panel][i] for panel in panel_names)
        assert all(per_panel[panel][name] <= by_panel[panel][i] for panel in panel_names)


def main():
    start = time.perf_counter()
    control_report = controls()
    panels, chart = read_eyes()
    literal = json.loads((RESULTS / "support_bounds.json").read_text(encoding="utf-8"))
    literal_counts = literal["literal_counts_by_panel"]
    eye = {}
    for setting in SETTINGS:
        packet = support_profile(panels, setting, chart)
        per_panel = {panel.name: compact(support_profile([panel], setting, chart)) for panel in panels}
        check_sorted_chart(literal_counts, [p.name for p in panels], setting.label, packet, per_panel)
        for palette, report in packet.items():
            # The two bounds both apply to a common chart. Keep the stronger one.
            report["sum_of_independent_panel_bounds"] = sum(row[palette] for row in per_panel.values())
            report["combined_lower_bound"] = max(report["min_outside_cells"],
                                                 report["sum_of_independent_panel_bounds"])
        eye[setting.label] = {"packet": packet, "per_panel": per_panel}
    null_tables = {}
    for name, draws in (("original", original_draws), ("block_preserving", local_draws)):
        result = []
        for draw, _, control, _ in draws(panels):
            row = {"draw": draw, "status": "UNKNOWN"}
            if control is not None:
                row = {"draw": draw, "settings": {
                    setting.label: compact(support_profile(control, setting, chart)) for setting in SETTINGS
                }}
            result.append(row)
        null_tables[name] = result
    receipt = {"command": "python3 -B scripts/work/W356/fixed_order_bounds.py",
               "source": pin(Path(__file__)), "controls": control_report, "eye": eye,
               "nulls": null_tables, "distinct_cost_rows": cost_row.cache_info().misses,
               "seconds": time.perf_counter() - start}
    write_json(RESULTS / "fixed_order_bounds.json", receipt)
    print(json.dumps({"controls": control_report, "seconds": receipt["seconds"], "eye": {
        setting: compact(values["packet"]) for setting, values in eye.items()
    }}, indent=2))


if __name__ == "__main__":
    main()
