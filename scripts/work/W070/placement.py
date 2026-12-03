"""Exhaustive exact-line source placements and formula radius sensitivity for W070."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import accumulate, combinations, product
import json
import time

from edition_formula import EDITS, compare_strict, load_shapes
from independent import BOOK, OUT, centered, char_catalog, read_verse
from verse_islands import FORMULA, Window, write_json

RADIUS_LIMIT = 24


def placements_from_gaps(chapters, shapes):
    roles = defaultdict(list)
    for spec in shapes:
        early, left_gap, right_gap, late = spec
        roles[left_gap].append((spec, 0, early, late))
        roles[right_gap].append((spec, 1, early, late))
    placements = defaultdict(list)
    for runo, chapter in enumerate(chapters, 1):
        rows, lines = zip(*chapter)
        cuts = tuple(accumulate(map(len, lines), initial=0))
        cut_to_line = {cut: i for i, cut in enumerate(cuts)}
        for gap_start in range(len(lines)):
            for gap_end in (gap_start + 1, gap_start + 2):
                if gap_end > len(lines):
                    continue
                gap_size = cuts[gap_end] - cuts[gap_start]
                for spec, side, early_width, late_width in roles.get(gap_size, ()):
                    start = cut_to_line.get(cuts[gap_start] - early_width)
                    end = cut_to_line.get(cuts[gap_end] + late_width)
                    if start is None or end is None:
                        continue
                    key = (spec, side, lines[start:gap_start], lines[gap_end:end])
                    placements[key].append((runo, rows[start], rows[gap_start], rows[gap_end], rows[end - 1]))
    return placements


def placements_from_islands(chapters, shapes):
    placements = defaultdict(list)
    widths = {spec[0] for spec in shapes}
    late_widths = {spec[3] for spec in shapes}
    by_widths = defaultdict(list)
    for spec in shapes:
        early, left_gap, right_gap, late = spec
        by_widths[early, left_gap, late].append((spec, 0))
        by_widths[early, right_gap, late].append((spec, 1))
    for runo, chapter in enumerate(chapters, 1):
        rows, lines = zip(*chapter)
        late_catalog = defaultdict(list)
        for start in range(len(lines)):
            size = 0
            for stop in range(start + 1, len(lines) + 1):
                size += len(lines[stop - 1])
                if size in late_widths:
                    late_catalog[start].append((stop, size))
                if size >= 34:
                    break
        for start in range(len(lines)):
            early_width = 0
            for middle in range(start + 1, len(lines) + 1):
                early_width += len(lines[middle - 1])
                if early_width in widths:
                    for gap_stop in range(middle + 1, min(middle + 2, len(lines)) + 1):
                        gap_width = sum(map(len, lines[middle:gap_stop]))
                        for end, late_width in late_catalog.get(gap_stop, ()):
                            for spec, side in by_widths.get((early_width, gap_width, late_width), ()):
                                key = (spec, side, lines[start:middle], lines[gap_stop:end])
                                placements[key].append((runo, rows[start], rows[middle], rows[gap_stop], rows[end - 1]))
                if early_width >= 34:
                    break
    return placements


def disjoint(a_start, a_end, b_start, b_end):
    return a_end < b_start or b_end < a_start


def full_edition(chapters, shapes):
    via_gaps = placements_from_gaps(chapters, shapes)
    via_islands = placements_from_islands(chapters, shapes)
    if {key: sorted(v) for key, v in via_gaps.items()} != {key: sorted(v) for key, v in via_islands.items()}:
        raise ValueError("two enumeration orders disagree on edition-wide replacement placements")
    counts = Counter()
    witnesses = []
    for (spec, side, early, late), left in via_gaps.items():
        counts["side_placement_count"] += len(left)
        if side:
            continue
        right = via_gaps.get((spec, 1, early, late), ())
        counts["shared_island_key_count"] += bool(right)
        for a, b in product(left, right):
            if disjoint(a[1], a[-1], b[1], b[-1]):
                counts["disjoint_pair_count"] += 1
                if len(witnesses) < 12:
                    witnesses.append({"shape": spec, "first": a, "second": b, "early": early, "late": late})
            else:
                counts["overlapping_pair_count"] += 1
    return {
        "distinct_shapes": len(shapes),
        "atlas_settings": sum(map(len, shapes.values())),
        "counts": dict(counts),
        "examples": witnesses,
    }


def formula_windows(chapters, radius):
    return [
        (runo, *centered(chapter, anchor, radius))
        for runo, chapter in enumerate(chapters, 1)
        for anchor, (_, line) in enumerate(chapter)
        if line == FORMULA
    ]


def index_occurrence_pairs(windows):
    by_content = defaultdict(list)
    for index, (_, lines, anchor, _) in enumerate(windows):
        catalog, _ = char_catalog(lines, anchor)
        for key, intervals in catalog.items():
            by_content[key].extend((index, interval) for interval in intervals)
    by_pair = defaultdict(list)
    for occurrences in by_content.values():
        for (i, a), (j, b) in combinations(occurrences, 2):
            if i != j:
                by_pair[i, j].append((a, b))
    return by_pair


def ordered_matches(matches):
    for early, late in combinations(sorted(matches), 2):
        if all(early[i][1] <= late[i][0] for i in range(2)):
            yield early, late


def edits_for_gaps(a, b):
    change = sum(map(len, b)) - sum(map(len, a))
    if not change:
        return change, False, ()
    longer, shorter = (b, a) if change > 0 else (a, b)
    arithmetic = any(
        sum(map(len, longer[i:i + count])) == abs(change)
        for count in (1, 2)
        for i in range(len(longer) + 1 - count)
    )
    count = len(longer) - len(shorter)
    insertion = count in (1, 2) and any(
        longer[:cut] == shorter[:cut] and longer[cut + count:] == shorter[cut:]
        for cut in range(len(shorter) + 1)
    )
    replacement = 1 <= len(a) <= 2 and 1 <= len(b) <= 2
    return change, arithmetic, tuple(edit for edit, yes in zip(EDITS, (insertion, replacement)) if yes)


def six_line_replay(chapters):
    windows = formula_windows(chapters, 6)
    counts = defaultdict(Counter)
    changes = defaultdict(lambda: {edit: set() for edit in EDITS})
    for i, j in combinations(range(len(windows)), 2):
        a, b = windows[i][0], windows[j][0]
        stratum = "odd" if a % 2 and b % 2 else "even" if not (a % 2 or b % 2) else "cross"
        counts[stratum]["pair_comparisons"] += 1
    for (i, j), matches in index_occurrence_pairs(windows).items():
        a, lines_a, _, _ = windows[i]
        b, lines_b, _, _ = windows[j]
        stratum = "odd" if a % 2 and b % 2 else "even" if not (a % 2 or b % 2) else "cross"
        counts[stratum]["matched_island_positions"] += len(matches)
        for early, late in ordered_matches(matches):
            counts[stratum]["ordered_island_pairs"] += 1
            g0, g1 = (lines[early[side][1]:late[side][0]] for side, lines in enumerate((lines_a, lines_b)))
            delta, arithmetic, edits = edits_for_gaps(g0, g1)
            counts[stratum]["arithmetic_witnesses"] += arithmetic
            for edit in edits:
                counts[stratum][f"{edit}_witnesses"] += 1
                changes[stratum][edit].add(delta)
    for stratum, file, field in (
        ("odd", "EDITION_TRAIN_SEAL.json", "odd_runo_calibration"),
        ("even", "EDITION_HOLDOUT.json", "even_runo_holdout"),
    ):
        original = json.loads((OUT / file).read_text(encoding="utf-8"))[field]
        for key in ("pair_comparisons", "matched_island_positions", "ordered_island_pairs", "arithmetic_witnesses",
                    *(f"{edit}_witnesses" for edit in EDITS)):
            if counts[stratum][key] != original["counts"].get(key, 0):
                raise ValueError(f"edition replay stratum {stratum!r} differs at {key}")
        for edit in EDITS:
            if sorted(changes[stratum][edit]) != original["changes"][edit]:
                raise ValueError(f"edition replay change menu {stratum!r} differs for {edit!r}")
    return {
        "counts": {stratum: dict(count) for stratum, count in counts.items()},
        "changes": {stratum: {edit: sorted(delta) for edit, delta in menu.items()} for stratum, menu in changes.items()},
    }


def radius_sensitivity(chapters):
    windows = formula_windows(chapters, RADIUS_LIMIT)
    pair_index = index_occurrence_pairs(windows)
    counts = Counter()
    seen_spans = {}
    examples = {}
    for (i, j), matches in pair_index.items():
        runo_a, lines_a, anchor_a, rows_a = windows[i]
        runo_b, lines_b, anchor_b, rows_b = windows[j]
        counts["matching_island_positions"] += len(matches)
        for early, late in ordered_matches(matches):
            counts["ordered_island_pairs"] += 1
            a_start, a_end = early[0][0], late[0][1] - 1
            b_start, b_end = early[1][0], late[1][1] - 1
            g0 = lines_a[early[0][1]:late[0][0]]
            g1 = lines_b[early[1][1]:late[1][0]]
            change, _, edits = edits_for_gaps(g0, g1)
            if not edits:
                continue
            if not disjoint(rows_a[a_start], rows_a[a_end], rows_b[b_start], rows_b[b_end]):
                counts["overlapping_edit_witnesses"] += len(edits)
                continue
            radius = max(anchor_a - a_start, a_end - anchor_a, anchor_b - b_start, b_end - anchor_b)
            encloses = a_start <= anchor_a <= a_end and b_start <= anchor_b <= b_end
            for edit in edits:
                counts["disjoint_edit_witnesses"] += 1
                counts["formula_inside_both"] += encloses
                position_key = (
                    edit, change,
                    tuple(rows_a[k] for k in (a_start, early[0][1] - 1, late[0][0], a_end)),
                    tuple(rows_b[k] for k in (b_start, early[1][1] - 1, late[1][0], b_end)),
                )
                seen_spans[position_key] = min(radius, seen_spans.get(position_key, radius))
                if (edit, radius) not in examples:
                    aa, bb = Window(lines_a, anchor_a), Window(lines_b, anchor_b)
                    _, verified = compare_strict(aa, bb)
                    if (edit, change, early, late) not in verified:
                        raise ValueError("radius witness failed replay through the primary-style matcher")
                    examples[edit, radius] = {
                        "radius": radius, "edit": edit, "change": change, "encloses_formula_both": encloses,
                        "runos": [runo_a, runo_b], "anchor_rows": [rows_a[anchor_a], rows_b[anchor_b]],
                        "island_rows": position_key[-2:],
                        "island_lines": [lines_a[slice(*early[0])], lines_a[slice(*late[0])]],
                        "gap_lines": [g0, g1],
                    }
    radius_distribution = {edit: Counter() for edit in EDITS}
    for key, radius in seen_spans.items():
        radius_distribution[key[0]][radius] += 1
    return {
        "radius_cap": RADIUS_LIMIT,
        "pair_comparisons_in_index": len(windows) * (len(windows) - 1) // 2,
        "pairs_with_matching_islands": len(pair_index),
        "counts": dict(counts),
        "distinct_positional_witnesses": len(seen_spans),
        "minimum_radius_distribution": {edit: dict(sorted(values.items())) for edit, values in radius_distribution.items()},
        "independently_replayed_examples": list(examples.values()),
    }


def controls():
    a, b = "A" * 25, "B" * 34
    chapter_pairs = [
        [(1, a), (2, "X" * 13), (3, b)],
        [(4, a), (5, "Y" * 12), (6, b)],
        [(7, a), (8, "Z" * 11), (9, b)],
        [(10, a), (11, "Y" * 12), (12, "B" * 33 + "C")],
    ]
    shapes = {(25, 13, 12, 34): [0]}
    result = full_edition(chapter_pairs, shapes)
    if result["counts"].get("disjoint_pair_count") != 1 or len(result["examples"]) != 1:
        raise ValueError("shape join did not isolate the synthetic replacement")
    if result["counts"]["side_placement_count"] != 3 or result["counts"]["shared_island_key_count"] != 1:
        raise ValueError("shape join did not separate the width and content controls")
    if disjoint(1, 3, 3, 6) or not disjoint(1, 3, 4, 6):
        raise ValueError("inclusive source-row overlap control failed")
    return result


def run(utc):
    started = time.monotonic()
    evidence = controls()
    chapters = read_verse(BOOK)
    result = {
        "utc_from_date": utc,
        "controls": evidence,
        "full_edition_shape_join": full_edition(chapters, load_shapes()),
        "six_line_independent_replay": six_line_replay(chapters),
        "radius_sensitivity": radius_sensitivity(chapters),
        "seconds_before_write": time.monotonic() - started,
    }
    write_json(OUT / "PLACEMENT.json", result)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    run(args.utc)
