"""Repertoire bounds on local continuation and the number of phase resets."""

import itertools
import json
import math
import time
from bisect import bisect_right
from collections import Counter
from dataclasses import replace
from functools import reduce
from operator import and_

from bounds import PALETTES, SIZE, allowed_masks, derotate, plaintext_ranks
from common_naming import REPEAT_CUTS, literal_corrections, supplied_rows
from trial import LENGTHS, NAMES, NOTE, RESULT, SAMPLES, TITLES, eye_input, menu, trace

CUT = 35
CLOCKS = {"one-shot": (CUT,), "repeat-35": REPEAT_CUTS}


def columns(rows, clipped=False):
    n = (min if clipped else max)(map(len, rows))
    return tuple(tuple(row[t] for row in rows if t < len(row)) for t in range(n))


def possible_shifts(packet, palette, size=SIZE):
    masks = allowed_masks(size, palette)
    full = (1 << size) - 1
    intersection = tuple(reduce(and_, (masks[rank] for rank in words), full) for words in packet)
    reference = tuple(frozenset(phase for phase in range(size)
                                if all((rank - phase) % size in palette for rank in words))
                      for words in packet)
    assert intersection == tuple(sum(1 << phase for phase in shifts) for shifts in reference)
    return intersection, reference


def anchored_span(masks, period, cuts, size=SIZE):
    full = (1 << size) - 1
    anchor = cuts[0]

    def reach(points):
        state = {}
        length = 0
        for t in points:
            group = (bisect_right(cuts, t), t % period)
            allowed = state.get(group, full) & masks[t]
            if not allowed:
                break
            state[group] = allowed
            length += 1
        return length

    left = reach(range(anchor - 1, -1, -1))
    right = reach(range(anchor, len(masks)))
    return left + right if left and right else 0


def greedy_resets(masks, period, size=SIZE):
    state = [(1 << size) - 1] * period
    resets = 0
    for cell, allowed in enumerate(masks):
        if not allowed:
            return None
        group = cell % period
        intersection = state[group] & allowed
        if not intersection:
            resets += 1
            state = [(1 << size) - 1] * period
            intersection = allowed
        state[group] = intersection
    return resets


def reference_ends(shifts, period, cuts):
    """Find every feasible half-open interval by extending each possible left edge."""
    farthest = []
    for start in range(len(shifts)):
        domains = {}
        stop = start
        while stop < len(shifts):
            key = bisect_right(cuts, stop), stop % period
            current = domains.get(key, shifts[stop]) & shifts[stop]
            if not current:
                break
            domains[key] = current
            stop += 1
        farthest.append(stop)
    return farthest


def reference_resets(shifts, period):
    ends = reference_ends(shifts, period, ())
    fewest = [0] + [math.inf] * len(shifts)
    for start, bound in enumerate(ends):
        for end in range(start + 1, bound + 1):
            fewest[end] = min(fewest[end], fewest[start] + 1)
    return None if math.isinf(fewest[-1]) else fewest[-1] - 1


def span_with_check(masks, shifts, period, cuts):
    span = anchored_span(masks, period, cuts)
    anchor = cuts[0]
    reference = max((end - start for start, end in enumerate(reference_ends(shifts, period, cuts))
                     if start < anchor < end), default=0)
    assert span == reference
    return span


def resets_with_check(masks, shifts, period, size=SIZE):
    resets = greedy_resets(masks, period, size)
    assert resets == reference_resets(shifts, period)
    return resets


def packet_profile(rows, period, palette):
    single = [columns((row,)) for row in rows]
    pairs = [columns(pair, clipped=True) for pair in itertools.combinations(rows, 2)]
    shifts = [possible_shifts(packet, palette) for packet in [*single, *pairs]]
    spans = {
        clock: [span_with_check(masks, ref, period, cuts) for masks, ref in shifts]
        for clock, cuts in CLOCKS.items()
    }
    return {
        "reset_count_pooled": resets_with_check(*possible_shifts(columns(rows), palette), period),
        "reset_count_independent_panels": [
            resets_with_check(masks, ref, period) for masks, ref in shifts[:len(single)]
        ],
        "crossed_spans": {
            clock: {"panels": found[:len(single)], "aligned_pairs": found[len(single):]}
            for clock, found in spans.items()
        },
    }


def brute(shifts, period):
    length = len(shifts)
    for n_cuts in range(length):
        for cuts in itertools.combinations(range(1, length), n_cuts):
            ends = (0, *cuts, length)
            if all(not hits or set.intersection(*(set(choices) for choices in hits))
                   for start, stop in zip(ends, ends[1:]) for residue in range(period)
                   for hits in ([shifts[t] for t in range(start, stop) if t % period == residue],)):
                return n_cuts
    return None


def preflight(printed, cycles):
    counts = Counter()
    palette = frozenset((0, 1, 2))
    for labels in itertools.product(range(5), repeat=4):
        for packet in (tuple((label,) for label in labels),
                       tuple((label, (i + 2 * label) % 5) for i, label in enumerate(labels))):
            masks, shifts = possible_shifts(packet, palette, 5)
            for period in (1, 2):
                result = resets_with_check(masks, shifts, period, 5)
                assert result == brute(shifts, period)
                counts["tiny_exhaustive_segmentations"] += 1
    assert resets_with_check(*possible_shifts(((0, 1, 2, 3),), palette, 5), 1, 5) is None
    assert resets_with_check(*possible_shifts(((0,), (2,), (0,), (4,)), palette, 5), 1, 5) == 1
    counts["impossible_and_feasible_controls"] = 2
    for passage in SAMPLES.values():
        plaintext = plaintext_ranks(passage)
        for offer in menu()[:5]:
            if offer.name not in CLOCKS:
                continue
            cuts = CLOCKS[offer.name]
            for order, start in itertools.product((TITLES, TITLES[5:] + TITLES[:5]), (0, 17)):
                plant = replace(offer, order=order)
                rows = supplied_rows(plaintext, plant, cuts, literal_corrections(plant, cuts),
                                     start, False)
                checks = [(cycles, 14)]
                if order == TITLES:
                    checks.append((printed, 1))
                for driver, period in checks:
                    adjusted = derotate(rows, driver)
                    for palette in PALETTES:
                        result = packet_profile(adjusted, period, palette)
                        anchored = result["crossed_spans"][offer.name]
                        assert result["reset_count_pooled"] <= len(cuts)
                        assert max(result["reset_count_independent_panels"]) <= len(cuts)
                        assert anchored["panels"] == list(LENGTHS)
                        assert anchored["aligned_pairs"] == [
                            min(pair) for pair in itertools.combinations(LENGTHS, 2)
                        ]
                        counts["bilingual_checks"] += 1
    return counts


def main():
    started = time.monotonic()
    assert "Follow-up 4 as fixed before running" in NOTE.read_text(encoding="utf-8")
    regular = next(offer for offer in menu() if offer.name == "regular")
    printed = trace(regular, max(LENGTHS))
    cycles = tuple((223 * (t // 14)) % SIZE for t in range(max(LENGTHS)))
    checks = preflight(printed, cycles)
    before_target = time.monotonic()
    wires, labels, _ = eye_input()
    ranks = {label: rank for rank, label in enumerate(labels)}
    rows = tuple(tuple(ranks[label] for label in wire[2:]) for wire in wires.values())
    profiles = {
        model: {name: packet_profile(derotate(rows, driver), period, palette)
                for name, palette in zip(("strict", "expanded"), PALETTES)}
        for model, driver, period in (("printed", printed, 1), ("any_title_order", cycles, 14))
    }
    receipt = {
        "panels": NAMES, "pair_order": list(itertools.combinations(NAMES, 2)),
        "profiles": profiles, "controls": checks, "pretarget_seconds": before_target - started,
        "seconds": time.monotonic() - started,
    }
    (RESULT / "local_bounds.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"{receipt['seconds']:.3f} sec", checks)
    for model, palettes in profiles.items():
        for name, metrics in palettes.items():
            print(model, name, "resets", metrics["reset_count_pooled"],
                  metrics["reset_count_independent_panels"])
            for clock, spans in metrics["crossed_spans"].items():
                print(clock, "single spans", spans["panels"], "aligned pairs",
                      min(spans["aligned_pairs"]), max(spans["aligned_pairs"]),
                      "pairs reaching 24 or 40",
                      [sum(length >= k for length in spans["aligned_pairs"]) for k in (24, 40)])


if __name__ == "__main__":
    main()
