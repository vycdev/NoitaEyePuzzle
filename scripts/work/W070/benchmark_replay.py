"""Independent natural benchmark replay using repeated late verses and gap deletion keys."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
import time

from independent import BOOK, OUT, read_verse
from verse_islands import FORMULA, write_json

BAND = "25_to_34_letters"
PAIR = "one_or_two_lines"
INSERTION = "insertion_or_omission"
REPLACEMENT = "replacement"


def verse_indices(chapters):
    by_content = defaultdict(list)
    by_end = defaultdict(list)
    for book_index, lines in enumerate(chapters):
        for stop in range(1, len(lines) + 1):
            start = stop - 1
            while start >= 0:
                selected = lines[start:stop]
                size = sum(map(len, selected))
                if len(selected) > 2 and size > 34:
                    break
                if len(selected) <= 2 or 25 <= size <= 34:
                    key = "\n".join(selected)
                    by_content[key].append((book_index, start, stop))
                    by_end[book_index, stop].append((start, key))
                start -= 1
    return by_content, by_end


def footprints(by_content, by_end):
    for late_text, late_positions in by_content.items():
        if len(late_positions) < 2:
            continue
        by_early = defaultdict(list)
        for book_index, late_start, late_stop in late_positions:
            for early_stop in range(max(1, late_start - 8), late_start + 1):
                for early_start, early_text in by_end.get((book_index, early_stop), ()):
                    if len(by_content[early_text]) > 1:
                        by_early[early_text].append((book_index, early_start, early_stop, late_start, late_stop))
        for early_text, candidates in by_early.items():
            yield early_text, late_text, sorted(candidates)


def physical_overlap(a, b):
    return a[0] == b[0] and bool(range(max(a[1], b[1]), min(a[-1], b[-1])))


def gap_lines(chapters, span):
    runo, _, gap_start, gap_stop, _ = span
    return chapters[runo][gap_start:gap_stop]


def inserted_pairs(chapters, spans):
    by_gap = defaultdict(list)
    for span in spans:
        gap = gap_lines(chapters, span)
        if len(gap) <= 6:
            by_gap[gap].append(span)
    found = set()
    for longer in spans:
        gap = gap_lines(chapters, longer)
        for deletion in (1, 2):
            for start in range(len(gap) - deletion + 1):
                reduced = gap[:start] + gap[start + deletion:]
                for shorter in by_gap.get(reduced, ()):
                    if not physical_overlap(shorter, longer):
                        found.add(tuple(sorted((shorter, longer))))
    return found


def replacements(chapters, spans):
    widths = {}
    for span in spans:
        gap = gap_lines(chapters, span)
        if len(gap) in (1, 2):
            widths[span] = sum(map(len, gap))
    return {
        (a, b) for a, b in combinations(widths, 2)
        if not physical_overlap(a, b) and widths[a] != widths[b]
    }


def formula_radii(a, b, anchors):
    radii = [None, None]
    for radius in range(25):
        covered = []
        enclosed = []
        for runo, start, _, _, end in (a, b):
            possible = {center for center in anchors[runo] if end - 1 - radius <= center <= start + radius}
            covered.append({(runo, center) for center in possible})
            enclosed.append({(runo, center) for center in possible if start <= center < end})
        for i, groups in enumerate((covered, enclosed)):
            ga, gb = groups
            if radii[i] is None and ga and gb and len(ga | gb) > 1:
                radii[i] = radius
        if radii[0] is not None and radii[1] is not None:
            break
    return tuple(radii)


def run(utc):
    started = time.monotonic()
    raw = read_verse(BOOK)
    lines = [tuple(text for _, text in chapter) for chapter in raw]
    anchors = [{i for i, text in enumerate(chapter) if text == FORMULA} for chapter in lines]
    expected = json.loads((OUT / "NATURAL_BENCHMARK.json").read_text(encoding="utf-8"))["source_benchmark"]
    by_content, by_end = verse_indices(lines)
    if len(by_content) != expected["distinct_islands_in_union_menu"]:
        raise ValueError("verse inventory failed independent recount")
    if sum(len(places) > 1 for places in by_content.values()) != expected["repeated_islands_in_union_menu"]:
        raise ValueError("repeated verse inventory failed independent recount")
    counts = {menu: Counter() for menu in (BAND, PAIR)}
    changes = {menu: defaultdict(Counter) for menu in (BAND, PAIR)}
    radii = {menu: defaultdict(Counter) for menu in (BAND, PAIR)}
    selected = defaultdict(list)
    for early, late, spans in footprints(by_content, by_end):
        menus = []
        if all(25 <= len(text.replace("\n", "")) <= 34 for text in (early, late)):
            menus.append(BAND)
        if max(early.count("\n"), late.count("\n")) <= 1:
            menus.append(PAIR)
        if not menus:
            continue
        disjoint_pairs = sum(not physical_overlap(a, b) for a, b in combinations(spans, 2))
        for menu in menus:
            counts[menu]["footprints"] += len(spans)
            counts[menu]["equal_island_pair_candidates"] += len(spans) * (len(spans) - 1) // 2
            counts[menu]["disjoint_equal_island_pairs"] += disjoint_pairs
        for edit, pairs in ((INSERTION, inserted_pairs(lines, spans)), (REPLACEMENT, replacements(lines, spans))):
            for a, b in sorted(pairs):
                cover, enclose = formula_radii(a, b, anchors)
                change = sum(map(len, gap_lines(lines, b))) - sum(map(len, gap_lines(lines, a)))
                for menu in menus:
                    counts[menu][f"{edit}_witnesses"] += 1
                    counts[menu][f"{edit}_different_runos"] += a[0] != b[0]
                    changes[menu][edit][change] += 1
                    if cover is not None:
                        counts[menu][f"{edit}_formula_covered"] += 1
                        counts[menu][f"{edit}_formula_enclosed"] += enclose is not None
                        radii[menu][edit][cover] += 1
                    if menu == BAND or (enclose is not None and len(selected[menu, edit]) < 2):
                        selected[menu, edit].append({
                            "runos": [a[0] + 1, b[0] + 1],
                            "source_rows": [[raw[s[0]][s[1]][0], raw[s[0]][s[-1] - 1][0]] for s in (a, b)],
                            "islands": [early.splitlines(), late.splitlines()],
                            "gaps": [gap_lines(lines, a), gap_lines(lines, b)],
                            "signed_change": change,
                            "cover_radius": cover,
                            "enclosing_radius": enclose,
                        })
    for name, result in (
        ("counts", counts),
        ("witness_change_distributions", changes),
        ("formula_covered_minimum_radius", radii),
    ):
        if json.loads(json.dumps(result)) != expected[name]:
            raise ValueError(f"{name} differs in benchmark replay")
    record = {
        "utc_from_date": utc,
        "verified_counts": counts,
        "independently_selected_examples": [dict(menu=menu, edit=edit, witnesses=example)
                                            for (menu, edit), example in selected.items()],
        "seconds_before_write": time.monotonic() - started,
    }
    write_json(OUT / "BENCHMARK_REPLAY.json", record)
    print(json.dumps(record, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    run(args.utc)
