"""Certify minimum glyph corrections forced by the unchanged W314 frame."""

import itertools
import random
import time
from collections import Counter

from replay import (
    CHALLENGE, PANELS, PREPARATION, RESULTS, SOLUTION, TICKET, base5, csv_cells, fixture,
    frozen, physical_cells, pin, read_eyes, synthetic_rows, walk,
)

ALL_DIGITS = tuple((digits, int("".join(map(str, digits)), 5))
                   for digits in itertools.product(range(5), repeat=3))


def max_arc(values, modulus, width):
    ordered = sorted(values)
    wrapped = ordered + [value + modulus for value in ordered]
    right, best = 0, 0
    for left, start in enumerate(ordered):
        while right < left + len(ordered) and wrapped[right] < start + width:
            right += 1
        best = max(best, right - left)
    return best


def literal_max_arc(values, modulus, width):
    return max(sum((value - start) % modulus < width for value in values)
               for start in range(modulus))


def clock_geometry(settings):
    modulus, increments = settings["modulus"], settings["increments"]
    palettes = {language: set(palette) for language, palette in settings["palettes"].items()}
    width = max(palettes["FI"]) + 1
    assert palettes["EN"] <= palettes["FI"] == set(range(width))
    assert 2 * width <= modulus
    return modulus, increments, palettes, width


def check_arc_oracles(settings):
    small = 0
    for modulus in range(2, 9):
        for width in range(1, modulus + 1):
            for count in range(modulus + 1):
                for values in itertools.combinations(range(modulus), count):
                    assert max_arc(values, modulus, width) == literal_max_arc(values, modulus, width)
                    small += 1
    modulus, _, palettes, width = clock_geometry(settings)
    rng = random.Random("W331|physical-bound|arcs")
    for case in range(128):
        values = [rng.randrange(modulus) for _ in range(case)]
        assert max_arc(values, modulus, width) == literal_max_arc(values, modulus, width)
    impossible = set()
    for a, b in itertools.product(range(modulus), repeat=2):
        incompatible = width <= (b - a) % modulus <= modulus - width
        assert incompatible == (not any((a - shift) % modulus in palettes["FI"]
                                        and (b - shift) % modulus in palettes["FI"]
                                        for shift in range(modulus)))
        if incompatible:
            assert not any((a - shift) % modulus in palettes["EN"]
                           and (b - shift) % modulus in palettes["EN"] for shift in range(modulus))
            impossible.add((a, b))
    return impossible, {"small_arcs": small, "seeded_multisets": 128, "ordered_pairs": modulus ** 2}


def distance(a, b):
    return sum(x != y for x, y in zip(a, b))


def fixed_distance(digits, phase, palette, increments, modulus):
    legal = [base5((plain + sum(increments[:phase])) % modulus) for plain in palette]
    target = min(distance(digits, other) for other in legal)
    baseline = tuple(itertools.accumulate((0, *increments[:-1])))[phase]
    for edits in range(4):
        if any(rank < modulus and (rank - baseline) % modulus in palette
               and distance(digits, possible) == edits for possible, rank in ALL_DIGITS):
            assert edits == target
            return edits
    raise AssertionError("Empty legal fixed encodings")


def certificate(triangles, raw, settings, impossible, first_raw):
    modulus, increments, palettes, width = clock_geometry(settings)
    cells = list(physical_cells(triangles, increments, modulus))
    assert cells == list(csv_cells(raw, increments, modulus))
    first = {language: Counter() for language in palettes}
    later = [[] for _ in increments]
    for panel, raw_index, bank, phase, rank, _ in cells:
        if raw_index < first_raw:
            continue
        glyph = triangles[PANELS.index(panel)][raw_index]
        if bank == 0:
            for language, palette in palettes.items():
                first[language][fixed_distance(glyph.digits, phase, palette, increments, modulus)] += 1
        else:
            later[phase].append((panel, raw_index, rank, glyph.digits, glyph.coordinates))

    results = []
    for phase, entries in enumerate(later):
        ranks = [entry[2] for entry in entries]
        compatible_limit = max_arc(ranks, modulus, width)
        assert compatible_limit == literal_max_arc(ranks, modulus, width)
        pairs = [(a, b) for a, b in itertools.combinations(entries, 2) if (a[2], b[2]) in impossible]
        assert not pairs or compatible_limit < len(ranks)
        witness = None
        if pairs:
            left, right = pairs[0]
            witness = {"cells": [left, right], "modular_difference": (right[2] - left[2]) % modulus}
        results.append({"phase": phase, "cells": len(entries), "max_unchanged_in_arc": compatible_limit,
                        "minimum_changes": len(entries) - compatible_limit,
                        "incompatible_pairs": len(pairs), "first_pair": witness})
    totals = {language: sum(count * edits for edits, count in tally.items()) for language, tally in first.items()}
    later_total = sum(row["minimum_changes"] for row in results)
    return {"first_raw": first_raw, "first_half_edit_histogram": first, "first_half_digit_minimum": totals,
            "second_half": results, "second_half_rank_minimum": later_total,
            "total_physical_digit_lower_bound": {language: fixed + later_total for language, fixed in totals.items()}}


def fixture_checks(settings, impossible):
    active = dict.fromkeys((0, 4, 8, 16), 45)
    configurations = (
        ("english", "EN", active), ("finnish-only", "FI", active), ("first-half", "EN", active),
        ("five-phases", "EN", {**active, 1: 45}), ("different-offsets", "EN", {**active, 16: 54}),
    )
    checks = {}
    for name, language, shifts in configurations:
        _, raw = fixture(name, language, shifts, settings)
        if name == "first-half":
            candidates = [(t + 2, (30 + settings["baseline"][t % 17]) % 83) for t in range(34, 51)]
            index, rank = next((index, rank) for index, rank in candidates
                               if rank not in (raw[0][index - 1], raw[0][index + 1]))
            raw[0][index] = rank
        result = certificate([list(walk(synthetic_rows(body))) for body in raw], raw, settings, impossible, 2)
        assert result["second_half_rank_minimum"] == 0
        bound = result["total_physical_digit_lower_bound"][language]
        assert bound == (1 if name == "first-half" else 0)
        checks[name] = {"palette": language, "lower_bound": bound}
    return checks


def main():
    if not __debug__:
        raise RuntimeError("Run without Python optimization so replay checks remain active")
    settings, clock, _ = frozen()
    started, cpu_started = clock.gear.utc(), time.process_time()
    impossible, oracle = check_arc_oracles(settings)
    controls = fixture_checks(settings, impossible)
    preparation = clock.gear.read(PREPARATION)
    original_audit = clock.gear.read(RESULTS / "eye_audit.json")
    assert original_audit["output"] == pin(SOLUTION) and original_audit["diagnostics"]["status"] == "complete"
    assert preparation["challenge"] == pin(CHALLENGE)
    triangles, raw = read_eyes()
    assert [body[1:] for body in raw] == clock.gear.read(CHALLENGE)["packets"][TICKET]
    full, past_24 = (certificate(triangles, raw, settings, impossible, first) for first in (2, 25))
    for language, histogram in full["first_half_edit_histogram"].items():
        original = original_audit["palettes"][language]
        assert sum(histogram.values()) - histogram[0] == original["fixed_violations"]
        tail = past_24["first_half_edit_histogram"][language]
        assert sum(tail.values()) - tail[0] == original["after_first_24_canonical"]
    receipt = {"started_utc": started, "finished_utc": clock.gear.utc(),
               "cpu_seconds": time.process_time() - cpu_started, "oracle": oracle, "controls": controls,
               "challenge": pin(CHALLENGE), "full": full, "past_first_24": past_24}
    clock.gear.write(RESULTS / "physical_bound.json", receipt)
    for region in ("full", "past_first_24"):
        print(region, receipt[region]["total_physical_digit_lower_bound"])


if __name__ == "__main__":
    main()
