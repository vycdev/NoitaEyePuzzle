"""Audit mask attrition and calculate exact power for unanchored doublets."""

from __future__ import annotations

import itertools
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache
from time import perf_counter

from joins import NAMES, WIDTHS, geometry, prepare, write_receipt
from replay import describe_pairs, physical_replay
from run_screen import checked_scan, summary
from shorter import SHORT_WIDTHS

OPENING = frozenset(range(25))
FRAME = frozenset({0})
AUDIT_SEED = 2152334


def masks(panels):
    return {
        "frame_only": tuple(replace(panel, masked=FRAME) for panel in panels),
        "opening_only": tuple(replace(panel, masked=OPENING) for panel in panels),
        "atlas_only": tuple(replace(panel, masked=panel.masked - OPENING | FRAME)
                            for panel in panels),
        "both": panels,
    }


def longest_clean(window_records, panels):
    windows = window_records["windows"]
    a, b = [record["canonical_framed_indices"] for record in windows]
    left, right = [panels[NAMES.index(record["panel"])] for record in windows]
    labels = [left.framed[i] for i in a]
    clean = [i not in left.masked and j not in right.masked for i, j in zip(a, b)]
    best = 0
    for keep, group in itertools.groupby(zip(clean, labels), key=lambda row: row[0]):
        if keep:
            retained = Counter(value for _, value in group)
            if sum(n > 1 for n in retained.values()) >= 2:
                best = max(best, sum(retained.values()))
    brute = max(
        (stop - start for start in range(len(a)) for stop in range(start + 1, len(a) + 1)
         if all(clean[start:stop]) and
         sum(n > 1 for n in Counter(labels[start:stop]).values()) >= 2),
        default=0,
    )
    assert best == brute
    return best


def mask_attrition(panels, coordinates):
    packet = tuple(p.framed for p in panels)
    alternatives = masks(panels)
    assert sum(len(p.masked) - 1 for p in alternatives["atlas_only"]) == 363
    scopes = {}
    for name, widths in (("25_to_34", WIDTHS), ("10_to_24", SHORT_WIDTHS)):
        scans, summaries = {}, {}
        for label, variant in alternatives.items():
            sites = geometry(variant, widths=widths)
            result = checked_scan(packet, variant, sites, widths)
            scans[label] = result
            summaries[label] = summary(result, sites, widths)
        frame = scans["frame_only"]
        replay = describe_pairs(frame, alternatives["frame_only"], coordinates)
        for (pair, _), record in zip(sorted(frame.pairs.items()), replay):
            for label, variant in alternatives.items():
                one_window_masked = any(
                    set(variant[window.panel].path[window.start:window.stop])
                    & variant[window.panel].masked for window in pair
                )
                assert (pair in scans[label].pairs) == (not one_window_masked)
                if label != "frame_only":
                    record[f"blocked_{label}"] = one_window_masked
            record["longest_clean_retaining_two_repeat_types"] = longest_clean(record, panels)
            # The physical rows and the framed indices reconstruct these
            # coordinates directly. Retain the indices and checked link lists.
            for window in record["windows"]:
                del window["physical_coordinates"]
        scopes[name] = {"summaries": summaries, "frame_only_replay": replay}
    return scopes


def choose_two(n):
    return n * (n - 1) // 2


@lru_cache(maxsize=65536)
def all_matchings(width, forbidden):
    deleted_degree = Counter(v for edge in forbidden for v in edge)
    collisions = sum(choose_two(width - 1 - deleted_degree[v]) for v in range(width))
    return choose_two(choose_two(width) - len(forbidden)) - collisions


def crossing_matchings(width, left_stop, right_start, forbidden):
    left_size, right_size = left_stop, width - right_start
    deleted = [(a, b) for a, b in forbidden if a < left_stop and b >= right_start]
    collision = left_size * choose_two(right_size) + right_size * choose_two(left_size)
    for i, n in Counter(v for edge in deleted for v in edge).items():
        old_degree = right_size if i < left_stop else left_size
        collision += choose_two(old_degree - n) - choose_two(old_degree)
    return choose_two(left_size * right_size - len(deleted)) - collision


@lru_cache(maxsize=65536)
def visible_matchings(width, cuts_a, cuts_b, forbidden):
    rectangles = {(min(a, b), max(a, b)) for a, b in itertools.product(cuts_a, cuts_b)}
    rectangles = sorted(
        (left, right) for left, right in rectangles
        if not any(other_left >= left and other_right <= right
                   and (other_left, other_right) != (left, right)
                   for other_left, other_right in rectangles)
    )
    allowed = 0
    for n in range(1, len(rectangles) + 1):
        sign = 1 if n % 2 else -1
        for group in itertools.combinations(rectangles, n):
            left = min(rect[0] for rect in group)
            right = max(rect[1] for rect in group)
            allowed += sign * crossing_matchings(width, left, right, forbidden)
    count = all_matchings(width, forbidden)
    assert 0 <= allowed <= count
    return allowed, count


def enumerate_matchings(width, cuts_a, cuts_b, forbidden):
    count = allowed = 0
    for a, b, c, d in itertools.combinations(range(width), 4):
        for first, second in (((a, b), (c, d)), ((a, c), (b, d)), ((a, d), (b, c))):
            if first in forbidden or second in forbidden:
                continue
            count += 1
            start = max(first[0], second[0])
            end = min(first[1], second[1])
            if any(start < i <= end for i in cuts_a) and any(start < i <= end for i in cuts_b):
                allowed += 1
    return allowed, count


def footprints(panels):
    scopes = defaultdict(lambda: defaultdict(list))
    sites = geometry(panels)
    for window, cuts in sites.items():
        indices = panels[window.panel].path[window.start:window.stop]
        position = {i: offset for offset, i in enumerate(indices)}
        forbidden = frozenset((min(k, position[i + 1]), max(k, position[i + 1]))
                              for i, k in position.items() if i + 1 in position)
        scopes[window.width][window.panel].append((cuts, forbidden))
    return scopes


def visibility(panels, rng):
    layouts = footprints(panels)
    on_pair, on_width = defaultdict(Counter), defaultdict(Counter)
    zero_positive = Counter()
    audited = 0
    for width, by_panel in layouts.items():
        panel_pairs = tuple(itertools.combinations(sorted(by_panel), 2))
        for _ in range(6):
            a, b = rng.choice(panel_pairs)
            (left, f_left), (right, f_right) = rng.choice(by_panel[a]), rng.choice(by_panel[b])
            arguments = width, left, right, f_left | f_right
            assert visible_matchings(*arguments) == enumerate_matchings(*arguments)
            audited += 1
        for a, b in panel_pairs:
            key = NAMES[a] + "/" + NAMES[b]
            for (left, f_left), (right, f_right) in itertools.product(by_panel[a], by_panel[b]):
                forbidden = f_left | f_right
                numerator, denominator = visible_matchings(width, left, right, forbidden)
                on_pair[key][numerator, denominator] += 1
                on_width[width][numerator, denominator] += 1
                if left and right and not numerator:
                    zero_positive[key] += 1
    return on_pair, on_width, zero_positive, audited


def rate(tallies):
    n = sum(tallies.values())
    matched = sum(good * count for (good, _), count in tallies.items())
    legal = sum(total * count for (_, total), count in tallies.items())
    return {
        "placements": n,
        "placements_with_any_valid_seam_matching": sum(count for (good, _), count in tallies.items()
                                                       if good),
        "matching_placements_weighted_average": math.fsum(
            good * count / total for (good, total), count in tallies.items()) / n,
        "all_placement_matchings": legal,
        "seam_supported_placement_matchings": matched,
        "matching_pooled_fraction": matched / legal,
    }


def main():
    begun = perf_counter()
    panels, raw, _, hashes = prepare()
    coordinates = physical_replay(raw, panels)
    attrition = mask_attrition(panels, coordinates)
    write_receipt("mask_attrition.json", {"input_sha256": hashes, "menus": attrition})
    print(json.dumps({key: {
        label: [sum(arm["legal_windows_by_width"].values()),
                sum(arm["putative_pairs_by_width"].values()), arm["events"]]
        for label, arm in report["summaries"].items()}
        for key, report in attrition.items()}, sort_keys=True))

    controls = [
        (8, (4,), (4,), frozenset()),
        (8, (2,), (6,), frozenset({(1, 7)})),
        (8, (3, 5), (2, 6), frozenset({(0, 7), (1, 3), (2, 5)})),
        (10, (2, 5, 6), (3, 8), frozenset({(1, 7)})),
        (8, (1,), (1,), frozenset()),
        (8, (), (4,), frozenset()),
    ]
    assert all(visible_matchings(*args) == enumerate_matchings(*args) for args in controls)
    trials = {}
    rng = random.Random(AUDIT_SEED)
    for name, variant in masks(panels).items():
        if name in {"opening_only", "both"}:
            on_pair, on_width, zeroes, audited = visibility(variant, rng)
            overall = sum(on_pair.values(), Counter())
            trials[name] = {
                "overall": rate(overall),
                "by_panel_pair": {pair: rate(counts) for pair, counts in sorted(on_pair.items())},
                "by_width": {width: rate(counts) for width, counts in sorted(on_width.items())},
                "placements_crossing_both_joins_without_a_legal_match": dict(zeroes),
                "independently_enumerated_layouts": audited,
            }
    write_receipt("unanchored_visibility.json", {
        "input_sha256": hashes, "enumeration_seed": AUDIT_SEED,
        "hand_checked_control_layouts": len(controls), "results": trials,
    })
    print(json.dumps({name: row["overall"] for name, row in trials.items()}, sort_keys=True))
    print(f"wall_seconds={perf_counter() - begun:.4f}")


if __name__ == "__main__":
    main()
