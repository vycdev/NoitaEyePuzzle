"""Certify literal transfer capacity independently of a crib or naming chart."""

import argparse
from collections import defaultdict
from pathlib import Path
import re
import time

from scripts.work.W361.replay import arrange, load_inputs, plain
from scripts.work.W361.screen import FAMILIES, RESULTS, Placement, build_menus, load_experiment, write


WIDTHS = ((20, 21), (20, 20), (8, 8))
ATLAS_NOTE = Path(__file__).resolve().parents[3] / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"


def mismatch_row(pair, widths, bodies):
    a, b = pair
    result = []
    for (first, second), width in zip(((a.first, b.first), (a.second, b.second)), widths):
        x = bodies[a.panel][first:first + width]
        y = bodies[b.panel][second:second + width]
        assert len(x) == len(y) == width
        different = [i for i, (left, right) in enumerate(zip(x, y)) if left != right]
        first_bad = different[0] if different else None
        result.append({
            "prefix": width if first_bad is None else first_bad,
            "literal_agreements": width - len(different),
            "minimum_substitutions": len(different),
            "first_disagreement": (
                None if first_bad is None else
                [[a.panel, first + first_bad, x[first_bad]], [b.panel, second + first_bad, y[first_bad]]]
            ),
        })
    return result


def equality_positions(left, right):
    """Independent literal agreement by intersecting per-label index sets."""
    first, second = defaultdict(set), defaultdict(set)
    for i, value in enumerate(left):
        first[value].add(i)
    for i, value in enumerate(right):
        second[value].add(i)
    return set().union(*(first[glyph] & second[glyph] for glyph in first.keys() & second.keys()))


def replay_pair(pair, widths, points):
    a, b = pair
    stats = []
    for i, width in enumerate(widths, 1):
        x, y = (
            [int("".join(str(digit) for digit in cell["digits"]), 5)
             for cell in points[site[0]][site[i]:site[i] + width]]
            for site in pair
        )
        matches = equality_positions(x, y)
        first_bad = min(set(range(width)) - matches, default=width)
        stats.append({
            "prefix": first_bad, "literal_agreements": len(matches),
            "minimum_substitutions": width - len(matches),
            "first_disagreement": (
                None if first_bad == width else
                [[a[0], a[i] + first_bad, x[first_bad]], [b[0], b[i] + first_bad, y[first_bad]]]
            ),
        })
    return stats


def fixture():
    cases = []
    for label, second in (("packed", 4), ("split", 7)):
        a = Placement("E1", 1, second)
        b = Placement("W1", 1, second)
        body = (5, 6, 8, 9, 3, 10, 4, 17, 55)
        widths = (3, 2)
        same = {"E1": body, "W1": body}
        bad = list(body)
        bad[second + 1] = 62
        different = {"E1": body, "W1": tuple(bad)}
        for expected, packet in ((0, same), (1, different)):
            tally = mismatch_row((a, b), widths, packet)
            assert tally[0]["minimum_substitutions"] == 0
            assert tally[1]["minimum_substitutions"] == expected
            assert tally[1]["prefix"] == 2 - expected
        cases.append({
            "placement": label, "positive_minimum_substitutions": 0,
            "last_cell_mutation_minimum_substitutions": 1,
        })
    return cases


def summarize(rows, widths):
    """Count surviving exact pairs and prefix capacity, including empty arms."""
    prefix_ranges = [
        [min((row["lines"][line]["prefix"] for row in rows), default=None),
         max((row["lines"][line]["prefix"] for row in rows), default=None)]
        for line in (0, 1)
    ]
    differences = [sum(x["minimum_substitutions"] for x in row["lines"]) for row in rows]
    return {
        "widths": widths,
        "pairs": len(rows),
        "exact": differences.count(0),
        "minimum_differences": min(differences, default=None),
        "maximum_differences": max(differences, default=None),
        "prefix_ranges": prefix_ranges,
        "both_heads_first_literal": sum(all(line["prefix"] > 0 for line in row["lines"]) for row in rows),
        "rows": rows,
    }


def run():
    started = time.perf_counter()
    fixtures = fixture()
    _, bounds, atlas, bodies, sizes = load_experiment()
    other_bodies, intervals, other_atlas, points, _ = load_inputs()
    assert bodies == other_bodies
    assert plain(atlas) == plain(other_atlas)
    slots = {}
    for widths in WIDTHS:
        menus = build_menus(widths, sizes, bounds, atlas)
        other_menus = arrange(widths, sizes, intervals, other_atlas)
        detail = {}
        for family in FAMILIES:
            data = []
            seen = set()
            for pair, origins in sorted(menus[family].pairs.items()):
                coords = tuple(site.key() for site in pair)
                lines = mismatch_row(pair, widths, bodies)
                assert lines == replay_pair(coords, widths, points)
                assert origins == other_menus[family][1][coords]
                seen.add(coords)
                data.append({"pair": coords, "origins": origins, "lines": lines})
            assert seen == set(other_menus[family][1])
            detail[family] = summarize(data, widths)
        slots["+".join(map(str, widths))] = detail

    atlas_md = ATLAS_NOTE.read_text(encoding="utf-8")
    printed_counts = {}
    for line in atlas_md.splitlines():
        columns = [value.strip() for value in line.strip("|").split("|")]
        if len(columns) == 9 and re.fullmatch("P[0-9][0-9]", columns[0]):
            printed_counts[columns[0]] = int(columns[5])
    assert len(printed_counts) == 18
    core_checks = []
    for entry, (a, b) in atlas:
        first = bodies[a[0]][a[1]:a[2]]
        second = bodies[b[0]][b[1]:b[2]]
        assert len(first) == len(second)
        matches = [i for i, (x, y) in enumerate(zip(first, second)) if x == y]
        assert len(matches) == printed_counts[entry]
        assert set(matches) == equality_positions(other_bodies[a[0]][a[1]:a[2]],
                                                  other_bodies[b[0]][b[1]:b[2]])
        core_checks.append({
            "entry": entry, "width": len(first), "literal_matches": matches,
            "first_position_conflicts": 0 not in matches,
            "start_glyphs": [first[0], second[0]],
        })
    return {
        "controls": fixtures, "widths": slots, "atlas_cores": core_checks,
        "elapsed_seconds": time.perf_counter() - started,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="regenerate this item's own receipt")
    args = parser.parse_args()
    result = run()
    write(RESULTS / "capacity.json", result, args.force)
    for widths, families in result["widths"].items():
        print(widths, {
            family: {key: counts[key] for key in ("pairs", "exact", "minimum_differences", "prefix_ranges")}
            for family, counts in families.items()
        })
