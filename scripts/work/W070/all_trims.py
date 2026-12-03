"""Close the full aligned-subinterval geometry, allowing overlapping printed sources."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
import json
import time

from independent import ATLAS, BOOK, OUT, read_atlas, read_verse, transition_geometry
from placement import full_edition
from verse_islands import write_json


def trim_budget(early_width, late_width, gap_a, gap_b):
    shapes = Counter()
    for inside_a in range(early_width - 24):
        for inside_b in range(late_width - 24):
            extra = inside_a + inside_b
            for outside_a in range(early_width - 24 - inside_a):
                for outside_b in range(late_width - 24 - inside_b):
                    shape = (
                        early_width - inside_a - outside_a, gap_a + extra, gap_b + extra,
                        late_width - inside_b - outside_b,
                    )
                    shapes[shape] += 1
    return shapes


def aligned_subintervals(early_width, late_width, gap_a, gap_b):
    windows = []
    for core_width in (early_width, late_width):
        windows.append([
            (start, end) for start in range(core_width) for end in range(start + 25, core_width + 1)
        ])
    # The untrimmed early core begins at 0. The late core begins after it and the gap.
    shapes = Counter()
    for (a0, a1), (b0, b1) in product(*windows):
        shape = a1 - a0, early_width + gap_a + b0 - a1, early_width + gap_b + b0 - a1, b1 - b0
        shapes[shape] += 1
    return shapes


def solve(chapters, geometry):
    lengths = [tuple(len(line) for _, line in chapter) for chapter in chapters]
    single = {width for chapter in lengths for width in chapter}
    dual = {a + b for chapter in lengths for a, b in zip(chapter, chapter[1:])}
    minimum = min(single)
    minimum_double = min(dual)
    gap_lengths = single | dual | {0}
    shaped = {}
    case_records = []
    for (early, late), (gaps, early_width, late_width) in geometry.items():
        a, b = gaps
        by_budget = trim_budget(early_width, late_width, a, b)
        by_interval = aligned_subintervals(early_width, late_width, a, b)
        if by_budget != by_interval:
            raise ValueError(f"aligned subintervals disagree at {early}, {late}")
        maxima = [max(shape[1] for shape in by_budget), max(shape[2] for shape in by_budget)]
        if min(maxima) >= minimum and max(maxima) >= minimum_double:
            raise ValueError("the atlas pair could admit longer gaps than the enumerated full-line menu")
        feasible = [shape for shape in by_budget if shape[1] in gap_lengths and shape[2] in gap_lengths]
        if any(0 in shape[1:3] for shape in feasible):
            raise ValueError("the source search must be extended to handle an empty intervening gap")
        for shape in feasible:
            shaped.setdefault(shape, []).append((early, late))
        case_records.append({
            "early": early, "late": late, "full_gaps": gaps, "maximum_gaps": maxima,
            "trim_settings": sum(by_budget.values()), "distinct_shapes": len(by_budget),
            "length_feasible_shapes": len(feasible),
        })
    source = full_edition(chapters, shaped)
    return {
        "minimum_single_line": minimum,
        "minimum_consecutive_two_lines": minimum_double,
        "atlas_cases": case_records,
        "total_distinct_length_feasible_shapes": len(shaped),
        "edition_source_join": source,
        "printed_source_pair_count_regardless_of_overlap": (
            source["counts"].get("disjoint_pair_count", 0) + source["counts"].get("overlapping_pair_count", 0)
        ),
    }


def run(utc):
    started = time.monotonic()
    for early in range(25, 35):
        for late in range(25, 35):
            for a, b in ((0, 0), (1, 0), (3, 8), (9, 15)):
                assert trim_budget(early, late, a, b) == aligned_subintervals(early, late, a, b)
    _, geometry = transition_geometry(read_atlas(ATLAS))
    result = {
        "utc_from_date": utc,
        "independent_synthetic_trim_comparisons": 400,
        "geometry_with_overlaps": solve(read_verse(BOOK), geometry),
        "seconds_before_write": time.monotonic() - started,
    }
    write_json(OUT / "ALL_TRIMS.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    run(args.utc)
