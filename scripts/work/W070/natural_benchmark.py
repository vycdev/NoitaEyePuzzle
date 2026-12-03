"""Find natural strict verse edits and measure the effects of width and formula filters."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
import json
import time

from independent import BOOK, OUT, read_verse
from placement import disjoint, edits_for_gaps
from verse_islands import FORMULA, write_json

MENUS = ("25_to_34_letters", "one_or_two_lines")
MAX_SHORT_GAP = 6
ANCHOR_RADIUS = 24


@dataclass(frozen=True)
class Span:
    runo: int
    start: int
    early_end: int
    late_start: int
    end: int

    def gap(self, chapter):
        return chapter[self.early_end:self.late_start]


def island_index(chapters):
    occurrences = defaultdict(list)
    for runo, lines in enumerate(chapters):
        for start in range(len(lines)):
            width = 0
            for end in range(start + 1, len(lines) + 1):
                width += len(lines[end - 1])
                if end - start <= 2 or 25 <= width <= 34:
                    occurrences[lines[start:end]].append((runo, start, end))
                if end - start >= 2 and width >= 34:
                    break
    return occurrences


def footprints(occurrences):
    by_start = defaultdict(list)
    for island, places in occurrences.items():
        if len(places) >= 2:
            for runo, start, end in places:
                by_start[runo, start].append((end, island))
    found = defaultdict(list)
    for (runo, first_start), islands in by_start.items():
        for first_end, first in islands:
            for gap in range(MAX_SHORT_GAP + 3):
                late_start = first_end + gap
                for late_end, late in by_start.get((runo, late_start), ()):
                    found[first, late].append(Span(runo, first_start, first_end, late_start, late_end))
    return found


def span_key(span):
    return span.runo, span.start, span.end, span.early_end, span.late_start


def gap_difference(a, b):
    short, long = sorted((a, b), key=len)
    if len(short) > MAX_SHORT_GAP:
        return 0, ()
    # Independent edit classification in placement.py compares prefix and suffix
    # at each possible whole-line split.
    change, _, edits = edits_for_gaps(a, b)
    return change, edits


def anchor_feasibility(first, second, anchors):
    eligible = []
    for span in (first, second):
        candidates = []
        for center in anchors[span.runo]:
            radius = max(center - span.start, span.end - 1 - center)
            if radius <= ANCHOR_RADIUS:
                candidates.append((center, radius, span.start <= center < span.end))
        eligible.append(candidates)
    minimum, enclosed = None, False
    for (one, r1, inside1), (two, r2, inside2) in product(*eligible):
        if first.runo == second.runo and one == two:
            continue
        radius = max(r1, r2)
        minimum = radius if minimum is None else min(radius, minimum)
        enclosed |= inside1 and inside2
    return minimum, enclosed


def examine(chapters_raw):
    chapters = [tuple(line for _, line in chapter) for chapter in chapters_raw]
    anchors = [[index for index, line in enumerate(chapter) if line == FORMULA] for chapter in chapters]
    islands = island_index(chapters)
    indexed = footprints(islands)
    counts = {menu: Counter() for menu in MENUS}
    deltas = {menu: defaultdict(Counter) for menu in MENUS}
    radii = {menu: defaultdict(Counter) for menu in MENUS}
    examples = []
    for (early, late), spans in indexed.items():
        widths = tuple(sum(map(len, island)) for island in (early, late))
        menus = [
            menu
            for menu, eligible in zip(MENUS, (all(25 <= x <= 34 for x in widths), len(early) <= 2 and len(late) <= 2))
            if eligible
        ]
        for menu in menus:
            counts[menu]["footprints"] += len(spans)
        if not menus:
            continue
        for a, b in combinations(sorted(spans, key=span_key), 2):
            for menu in menus:
                counts[menu]["equal_island_pair_candidates"] += 1
            if a.runo == b.runo and not disjoint(a.start, a.end - 1, b.start, b.end - 1):
                continue
            for menu in menus:
                counts[menu]["disjoint_equal_island_pairs"] += 1
            gaps = a.gap(chapters[a.runo]), b.gap(chapters[b.runo])
            change, edits = gap_difference(*gaps)
            if not edits:
                continue
            minimum, enclosed = anchor_feasibility(a, b, anchors)
            for menu, edit in product(menus, edits):
                counts[menu][f"{edit}_witnesses"] += 1
                counts[menu][f"{edit}_different_runos"] += a.runo != b.runo
                deltas[menu][edit][change] += 1
                if minimum is not None:
                    counts[menu][f"{edit}_formula_covered"] += 1
                    counts[menu][f"{edit}_formula_enclosed"] += enclosed
                    radii[menu][edit][minimum] += 1
            if len(examples) < 10:
                examples.append({
                    "runos": [a.runo + 1, b.runo + 1],
                    "file_row_spans": [
                        [chapters_raw[s.runo][s.start][0], chapters_raw[s.runo][s.end - 1][0]]
                        for s in (a, b)
                    ],
                    "early_lines": early, "late_lines": late, "gap_lines": gaps, "widths": widths,
                    "menus": menus, "changes": change, "edits": edits, "formula_radius": minimum,
                    "both_spans_enclose_formula": enclosed,
                })
    return {
        "distinct_islands_in_union_menu": len(islands),
        "repeated_islands_in_union_menu": sum(len(places) > 1 for places in islands.values()),
        "counts": {menu: dict(value) for menu, value in counts.items()},
        "witness_change_distributions": deltas,
        "formula_covered_minimum_radius": radii,
        "first_examples": examples,
    }


def run_controls():
    early, late = "A" * 25, "Z" * 34
    common = ("H" * 13, "J" * 17)
    insertion, false_insert = "B" * 19, "C" * 19
    assert gap_difference(common, (common[0], insertion, common[1])) == (19, ("insertion_or_omission",))
    assert gap_difference(common, (false_insert, "X" * 13, "Y" * 17)) == (19, ())
    assert gap_difference(("K" * 15,), ("L" * 14,)) == (-1, ("replacement",))
    assert gap_difference(("X" * 13,) * 7, ("X" * 13,) * 8) == (0, ())
    shared = Span(0, 0, 1, 2, 3)
    shared2 = Span(0, 2, 3, 4, 5)
    assert not disjoint(shared.start, shared.end - 1, shared2.start, shared2.end - 1)
    assert anchor_feasibility(shared, shared2, [[2]]) == (None, False)
    assert anchor_feasibility(shared, shared2, [[1, 3]]) == (1, True)
    source = [
        [(1, early), (2, "K" * 15), (3, late)],
        [(4, early), (5, "L" * 14), (6, late)],
    ]
    benchmark = examine(source)
    for counts in benchmark["counts"].values():
        assert counts["replacement_witnesses"] == 1
    return {"targeted_checks": 7, "indexed_replacement_controls": 2}


def run(utc):
    started = time.monotonic()
    synthetic = run_controls()
    observed = examine(read_verse(BOOK))
    result = {
        "utc_from_date": utc,
        "controls": synthetic,
        "source_benchmark": observed,
        "seconds_before_write": time.monotonic() - started,
    }
    write_json(OUT / "NATURAL_BENCHMARK.json", result)
    print(json.dumps({key: value for key, value in observed.items() if key != "first_examples"}, ensure_ascii=False))
    print(json.dumps({"seconds": result["seconds_before_write"], "example_count": len(observed["first_examples"])}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    run(args.utc)
