#!/usr/bin/env python3
"""Screen the remaining target starts for a certified one-cell mismatch."""

import json
import random
import time
from collections import Counter
from fractions import Fraction
from itertools import product

from flanks import PREFIX, REPLICATES, draw, free_runs, geometry
from replay import graph, minimum_cover, read_atlas_columns, read_json_sequences, write_json
from screen import greedy_witness, optimal_deletions


def first_conflict(left, right, skip=-1):
    observed_left = {}
    observed_right = {}
    for cell, (x, y) in enumerate(zip(left, right)):
        if cell == skip:
            continue
        mapped_y, earlier = observed_left.setdefault(x, (y, cell))
        if mapped_y != y:
            return earlier, cell
        mapped_x, earlier = observed_right.setdefault(y, (x, cell))
        if mapped_x != x:
            return earlier, cell
    return None


def one_deletion(left, right):
    conflict = first_conflict(left, right)
    if conflict is None:
        return "exact", ()
    repairs = tuple(cell for cell in conflict if first_conflict(left, right, cell) is None)
    return ("cost_one" if repairs else "cost_more_than_one"), repairs


def classes(seq):
    masks = {}
    for cell, symbol in enumerate(seq):
        masks[symbol] = masks.get(symbol, 0) | 1 << cell
    repeats = sum(mask & (mask - 1) != 0 for mask in masks.values())
    return tuple(masks[symbol] for symbol in seq), repeats


def bitset_repair(left, right):
    common = (1 << len(left)) - 1
    has_conflict = False
    for cell, (left_class, right_class) in enumerate(zip(left, right)):
        discordant = left_class ^ right_class
        if discordant == 0:
            continue
        has_conflict = True
        # If this cell conflicts with two other cells, only deleting this cell
        # removes both edges. For one neighbor either endpoint can be deleted.
        options = 1 << cell
        if discordant & (discordant - 1) == 0:
            options |= discordant
        common &= options
        if common == 0:
            return "cost_more_than_one", ()
    if not has_conflict:
        return "exact", ()
    repairs = tuple(i for i in range(len(left)) if common & (1 << i))
    return "cost_one", repairs


def verify_class(left, right, left_classes, right_classes):
    category, repairs = one_deletion(left, right)
    other, other_repairs = bitset_repair(left_classes, right_classes)
    assert category == other and sorted(repairs) == list(other_repairs)
    return category, repairs


def check_controls():
    left = (0, 1, 0, 2, 1, 2, 0)
    exact = (9, 8, 9, 7, 8, 7, 9)
    near = exact[:-1] + (6,)
    assert verify_class(left, exact, classes(left)[0], classes(exact)[0]) == ("exact", ())
    assert verify_class(left, near, classes(left)[0], classes(near)[0]) == ("cost_one", (6,))
    counts = Counter()
    for width in range(6):
        words = [word for word in product(range(3), repeat=width)
                 if all(word[i - 1] != word[i] for i in range(1, width))]
        for left, right in product(words, repeat=2):
            category, repairs = verify_class(left, right, classes(left)[0], classes(right)[0])
            cost = minimum_cover(graph(left, right)[0])
            assert (category == "exact") == (cost == 0)
            assert (category == "cost_one") == (cost == 1) == bool(repairs)
            counts[category] += 1
    return counts


def make_menu(bodies, entries, movable):
    possible = {}
    counts = Counter()
    for id_, source, target in entries:
        source_body, start, end = source
        target_body, known_start, _ = target
        width = end - start
        for new_start in range(PREFIX, len(bodies[target_body]) - width + 1):
            counts["proposed"] += 1
            if abs(new_start - known_start) <= 2:
                counts["original_or_neighbor"] += 1
                continue
            offset = new_start - start
            same_alignment = any(
                source_body == other_source and target_body == other_target
                and offset == other_start - other_lo
                and max(start, other_lo) < min(end, other_hi)
                for _, (other_source, other_lo, other_hi), (other_target, other_start, _) in entries
            )
            if same_alignment:
                counts["aligned_with_atlas_core"] += 1
                continue
            key = (source_body, start, end, target_body, new_start, new_start + width)
            if key in possible:
                counts["duplicate_span"] += 1
                possible[key].append(id_)
            else:
                possible[key] = [id_]

    refs = []
    for span, ids in possible.items():
        source_body, lo, hi, target_body, start, end = span
        left = bodies[source_body][lo:hi]
        left_classes, repeats = classes(left)
        variable = not movable[target_body].isdisjoint(range(start, end))
        refs.append({
            "span": span,
            "atlas_ids": ids,
            "variable": variable,
            "left": left,
            "left_classes": left_classes,
            "left_repeats": repeats,
        })
        counts["mutable" if variable else "fixed"] += 1
    assert counts["proposed"] == sum(value for key, value in counts.items() if key != "proposed")
    return refs, counts


def score(packet, refs, verify_full=False):
    targets = {}
    categories = Counter()
    costs = Counter()
    hits = []
    pairs = set()
    for ref in refs:
        source, lo, hi, target, start, end = ref["span"]
        lookup = (target, start, end)
        if lookup not in targets:
            right = packet[target][start:end]
            targets[lookup] = (right, *classes(right))
        right, right_classes, right_repeats = targets[lookup]
        if min(ref["left_repeats"], right_repeats) < 2:
            categories["low_repeats"] += 1
            continue
        left = ref["left"]
        category, repairs = verify_class(left, right, ref["left_classes"], right_classes)
        categories[category] += 1
        if verify_full:
            cost = len(optimal_deletions(left, right)[0])
            assert cost == minimum_cover(graph(left, right)[0])
            assert (cost == 0) == (category == "exact") and (cost == 1) == (category == "cost_one")
            costs[cost] += 1
        if category == "cost_one":
            pairs.add((source, target))
            if verify_full:
                hits.append({
                    "span": ref["span"],
                    "atlas_ids": ref["atlas_ids"],
                    "repair_cells": repairs,
                    "disjoint_witness": greedy_witness(left, right),
                })
    result = {
        "categories": categories,
        "hits": categories["cost_one"],
        "eligible": categories["cost_one"] + categories["cost_more_than_one"],
        "hit_pairs": sorted(pairs),
    }
    if verify_full:
        result.update(cost_histogram=costs, hit_rows=hits)
    return result


def fraction(report):
    return Fraction(report["hits"], report["eligible"] or 1)


def compare_nulls(bodies, protected, runs, refs, observed):
    nulls = {}
    for mode, seed in (("rotation", 74042026), ("shuffle", 74052026)):
        rng = random.Random(seed)
        attempts_histogram = Counter()
        samples = []
        for _ in range(REPLICATES):
            packet, attempts = draw(bodies, protected, runs, mode, rng)
            attempts_histogram.update(attempts)
            samples.append(score(packet, refs))
        exceedance = sum(fraction(row) >= fraction(observed) for row in samples)
        nulls[mode] = {
            "seed": seed,
            "draws": samples,
            "shuffle_attempts": attempts_histogram,
            "exceedances": exceedance,
            "tail": str(Fraction(exceedance + 1, REPLICATES + 1)),
        }
    return nulls


def main():
    started = time.perf_counter()
    controls = check_controls()
    bodies = {body: seq[1:] for body, seq in read_json_sequences().items()}
    entries = read_atlas_columns()
    protected, _ = geometry(bodies, entries)
    runs, movable = free_runs(bodies, protected)
    refs, coverage = make_menu(bodies, entries, movable)
    mutable = [ref for ref in refs if ref["variable"]]
    fixed = [ref for ref in refs if not ref["variable"]]
    eye = score(bodies, mutable, verify_full=True)
    fixed_eye = score(bodies, fixed, verify_full=True)
    nulls = compare_nulls(bodies, protected, runs, mutable, eye)
    verdict = "NOTHING"
    if eye["hits"]:
        enough_pairs = len(eye["hit_pairs"]) >= 2
        both_pass = all(Fraction(null["tail"]) <= Fraction(1, 20) for null in nulls.values())
        verdict = "SIGNAL" if enough_pairs and both_pass else "UNCLEAR"

    report = {
        "controls": controls,
        "menu_coverage": coverage,
        "observed_mutable": eye,
        "observed_fixed": fixed_eye,
        "observed_fraction": str(fraction(eye)),
        "nulls": nulls,
        "verdict": verdict,
        "wall_seconds": round(time.perf_counter() - started, 6),
    }
    write_json("sweep.json", report)
    print(json.dumps({key: value for key, value in report.items() if key != "nulls"}))
    print(json.dumps({mode: result["tail"] for mode, result in nulls.items()}))


if __name__ == "__main__":
    main()
