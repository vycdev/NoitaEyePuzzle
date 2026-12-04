"""Certify a palette-violation lower bound without selecting a glyph ordering."""

import random
from collections import Counter, defaultdict

import orbit
import qualify
import torus
import trial

ENVELOPES = {
    "letters_and_space": frozenset(range(30)),
    "uppercase_with_printable_punctuation_and_digits": frozenset(
        rank for rank, char in enumerate(torus.ALPHABET) if not ("a" <= char <= "z")
    ),
}


def phase_images(setting):
    images = {}
    for side in (False, True):
        maps = orbit.clock_tables(setting.layout, side and setting.swap_west, setting.sign, setting.axis)
        images[side] = {
            name: [tuple(mapping[rank] for rank in sorted(ranks)) for mapping in maps]
            for name, ranks in ENVELOPES.items()
        }
    return images


def by_glyph_phase(sequences):
    counts = defaultdict(Counter)
    for name, sequence in sequences.items():
        west = name.startswith("west")
        for cell, glyph in enumerate(sequence[1:]):
            counts[glyph][west, cell % 20] += 1
    return counts


def min_violations(sequences, setting):
    images = phase_images(setting)
    lower = {label: {} for label in ENVELOPES}
    for glyph, phases in by_glyph_phase(sequences).items():
        total = sum(phases.values())
        for envelope in ENVELOPES:
            covered = [0] * 83
            for (west, phase), count in phases.items():
                for rank in images[west][envelope][phase]:
                    covered[rank] += count
            lower[envelope][glyph] = total - max(covered)
    return lower


def independent_minima(sequences, setting):
    inverse_maps = {}
    for name in sequences:
        for t in range(20):
            row, col = setting.translation(name, t)
            inverse_maps[name, t] = torus.walk_table(setting.layout, -row % 9, -col % 10)
    locations = defaultdict(list)
    for name, sequence in sequences.items():
        for i, glyph in enumerate(sequence[1:]):
            locations[glyph].append(inverse_maps[name, i % 20])
    return {
        envelope: {
            glyph: min(sum(inverse_maps_at_occurrence[candidate][0] not in allowed
                           for inverse_maps_at_occurrence in instances)
                       for candidate in range(83))
            for glyph, instances in locations.items()
        }
        for envelope, allowed in ENVELOPES.items()
    }


def totals(minima):
    return {envelope: {"minimum_violations": sum(counts.values()),
                       "glyphs_with_positive_minimum": sum(value > 0 for value in counts.values())}
            for envelope, counts in minima.items()}


def qualification(names):
    sources, _ = qualify.source_texts()
    for i, setting in enumerate(torus.PRIMARY):
        chart = list(range(83))
        random.Random(20261204275 + i).shuffle(chart)
        sequences = {}
        for b, (name, length) in enumerate(zip(names, qualify.LENGTHS)):
            source = sources["FI" if (i + b) % 2 == 0 else "EN"]
            start = 211 * i + 137 * b
            sequences[name] = [99] + orbit.encode(source[start:start + length], name.startswith("west"),
                                                    setting.layout, setting.swap_west, setting.sign,
                                                    setting.axis, chart)
        lower = min_violations(sequences, setting)
        assert lower == independent_minima(sequences, setting)
        assert all(not sum(row.values()) for row in lower.values())

    conflict = [102] + list(range(24))
    conflict[1 + 23] = conflict[1 + 2]
    assert trial.no_double(conflict[1:])
    sequences = {"east1": conflict}
    lower = min_violations(sequences, torus.PRIMARY[0])
    assert lower == independent_minima(sequences, torus.PRIMARY[0])
    assert lower["letters_and_space"][2] == 1
    return {"arbitrarily_named_positives": len(torus.PRIMARY),
            "conflict": {"cells": [2, 23], "label": 2, "bound": 1}}


def study(sequences, histogram, relabeled, qualification_receipt):
    results = {}
    for setting in torus.PRIMARY:
        lower = min_violations(sequences, setting)
        assert lower == independent_minima(sequences, setting)
        observed = totals(lower)
        for permuted in relabeled:
            assert totals(min_violations(permuted, setting)) == observed
        results[setting.label] = {
            "eye": observed, "by_glyph": lower,
            "histogram_controls": [totals(min_violations(packet, setting)) for packet in histogram],
        }
    return {"qualification": qualification_receipt, "all_common_permutations_preserve_bounds": len(relabeled),
            "settings": results}
