"""Audit literal reset words and unrestricted ordinary uses of one marker glyph."""

import json
import random
from collections import Counter, defaultdict
from time import perf_counter

from endpoint_support import component_audit, geometry, reserved_vectors
from pooled_geometry import mutable_cells, shuffled_body
from reset_clocks import (
    PACKETS, RESULTS, ROTATION_SEED, START, control_rows, distinct_comparisons,
    dump, legal_cuts, marker_stats, no_doubles, packet_max, read_inputs, readout,
    replay, rotate, tail,
)
from reset_followups import open_gaps

BASE = 125
POOLED_SEED = 800821


def pair_symbol(first, second):
    return BASE * first + second


def bigram_bodies(bodies):
    return {name: (-1,) + tuple(pair_symbol(a, b) for a, b in zip(body, body[1:]))
            for name, body in bodies.items()}


def age_support(bodies, edges, start):
    result = defaultdict(dict)
    for left, right in edges:
        lhs, rhs = bodies[left[0]], bodies[right[0]]
        for age in range(1, min(left[1], right[1]) - start + 1):
            a, b = lhs[left[1] - age], rhs[right[1] - age]
            if a == b:
                result[a].setdefault((left, right), set()).add(age)
    return dict(result)


def age_support_replay(bodies, edges, start):
    indexes = {}
    for name, body in bodies.items():
        by_symbol = defaultdict(list)
        for pos, symbol in enumerate(body[start:], start):
            by_symbol[symbol].append(pos)
        indexes[name] = by_symbol

    result = defaultdict(dict)
    for left, right in edges:
        one, two = indexes[left[0]], indexes[right[0]]
        for symbol in one.keys() & two.keys():
            left_ages = {left[1] - pos for pos in one[symbol] if pos < left[1]}
            right_ages = {right[1] - pos for pos in two[symbol] if pos < right[1]}
            if left_ages & right_ages:
                result[symbol][left, right] = left_ages & right_ages
    return dict(result)


def pair_support(rows):
    return len({(left[0], right[0]) for left, right in rows})


def bigram_trial(bodies, rows, edges):
    encoded = bigram_bodies(bodies)
    used = sorted({symbol for body in encoded.values() for symbol in body[START + 1:]})
    stats = marker_stats(encoded, edges, used, START + 1)
    assert readout(stats) == replay(encoded, rows, used, START + 1)
    upper = age_support(encoded, edges, START + 1)
    assert upper == age_support_replay(encoded, edges, START + 1)
    possible_pairs = {code: pair_support(chances) for code, chances in upper.items()}
    for value, row in stats.items():
        assert row["hit_pairs"] <= possible_pairs.get(value, 0)
    return packet_max(stats), stats, possible_pairs


def arbitrary_trial(bodies, rows, edges):
    by_pair, starts, components = geometry(rows)
    upper = age_support(bodies, edges, START)
    assert upper == age_support_replay(bodies, edges, START)
    exact = {}
    for label, witnessed in upper.items():
        supported = pair_support(witnessed)
        if supported < 4:
            continue
        choices = {name: tuple(cell for cell in range(START, starts[name][-1]) if body[cell] == label)
                   for name, body in bodies.items() if name in starts}
        vectors = {name: reserved_vectors(starts[name], choices[name]) for name in starts}
        report = component_audit(vectors, by_pair, starts, components)
        count = sum(part["best"] for part in report)
        assert count <= supported
        plan = {name: sorted(set(vector) - {-1}) for part in report for name, vector in part["winning"].items()}
        # Keep exactly the suggested active occurrences and no ordinary uses.
        marked = {
            name: tuple(label if cell in plan.get(name, ()) else -1 for cell in range(len(sequence)))
            for name, sequence in bodies.items()
        }
        check = marker_stats(marked, edges, [label])[label]
        assert check["hit_pairs"] == count and not check["conflicts"]
        exact[label] = {"pairs": count, "active_cells": plan, "pairs_upper_bound": supported}

    best = max((value["pairs"] for value in exact.values() if value["pairs"] >= 4), default=0)
    return best, exact, max((pair_support(possible) for possible in upper.values()), default=0)


def verify_controls():
    points = [("A", 35), ("B", 37), ("C", 40), ("D", 45), ("E", 48)]
    rows = control_rows(zip(points, points[1:]))
    edges = distinct_comparisons(rows)
    carriers = {name: tuple((cell + i) % 79 for cell in range(60)) for i, (name, _) in enumerate(points)}

    def plant(changes):
        works = {name: list(body) for name, body in carriers.items()}
        for name, cell, value in changes:
            works[name][cell] = value
        assert all(no_doubles(series) for series in works.values())
        return {name: tuple(body) for name, body in works.items()}

    word_plants = [(name, start - age, value) for name, start in points for age, value in ((10, 80), (9, 81))]
    code = pair_symbol(80, 81)
    _, words, upper = bigram_trial(plant(word_plants), rows, edges)
    assert words[code]["qualified"] and words[code]["hit_pairs"] == upper[code] == 4
    _, corrupt, corrupt_upper = bigram_trial(plant(word_plants + [("E", 39, 82)]), rows, edges)
    assert not corrupt[code]["qualified"] and corrupt_upper[code] == 3

    ordinary = [(name, start - 9, 82) for name, start in points] + [("E", 45, 82), ("E", 47, 82)]
    correct = plant(ordinary)
    normal = marker_stats(correct, edges, [82])[82]
    assert normal["hit_pairs"] == 3 and not normal["qualified"]
    _, recovered, _ = arbitrary_trial(correct, rows, edges)
    assert recovered[82]["pairs"] == 4
    assert recovered[82]["active_cells"]["E"] == [39]
    shifted = plant(ordinary + [("E", 39, carriers["E"][39]), ("E", 38, 82)])
    _, missing, _ = arbitrary_trial(shifted, rows, edges)
    assert 82 not in missing
    return {"two_glyph_plant_pairs": 4, "two_glyph_corrupt_upper": 3,
            "arbitrary_marker_witness": recovered[82], "arbitrary_marker_corrupt_qualified": False}


def trial(bodies, rows, edges):
    strict, _, upper = bigram_trial(bodies, rows, edges)
    relaxed, _, simple_upper = arbitrary_trial(bodies, rows, edges)
    return {"strict_bigram": strict, "arbitrary_use_one_label": relaxed,
            "any_bigram_upper": max(upper.values(), default=0), "any_single_label_upper": simple_upper}


def main():
    before = perf_counter()
    controls = verify_controls()
    rows, bodies, _, labels = read_inputs()
    edges = distinct_comparisons(rows)
    assert len(labels) * (len(labels) - 1) == 6806
    bigram_score, bigrams, upper = bigram_trial(bodies, rows, edges)
    relaxed, details, uses = arbitrary_trial(bodies, rows, edges)
    observed = {"strict_bigram": bigram_score, "arbitrary_use_one_label": relaxed,
                "any_bigram_upper": max(upper.values(), default=0), "any_single_label_upper": uses}

    original = json.loads((RESULTS / "primary.json").read_text())
    cuts = {name: legal_cuts(body) for name, body in bodies.items()}
    rotation_rng = random.Random(ROTATION_SEED)
    gaps = mutable_cells(open_gaps(bodies, rows))
    pooled_rng = random.Random(POOLED_SEED)
    summaries = {"rotation": [], "pooled": []}
    for i in range(PACKETS):
        choices = {name: rotation_rng.choice(options) for name, options in cuts.items()}
        assert list(choices.values()) == original["null_packets"][i]["cuts"]
        rotations = {name: rotate(body, choices[name]) for name, body in bodies.items()}
        pooled = {name: shuffled_body(body, gaps[name], pooled_rng)[0] for name, body in bodies.items()}
        for key, packet in (("rotation", rotations), ("pooled", pooled)):
            summaries[key].append(trial(packet, rows, edges))

    tests = ["strict_bigram", "arbitrary_use_one_label"]
    tails = {null: {setting: tail(observed[setting], [row[setting] for row in values])
                    for setting in tests} for null, values in summaries.items()}
    result = {
        "controls": controls,
        "scanned_literal_word_suffixes": 6806,
        "observed": observed,
        "observed_two_glyph_qualifiers": [divmod(code, BASE) for code, data in bigrams.items() if data["qualified"]],
        "observed_any_occurrence_pair_histogram": dict(sorted(Counter(upper.values()).items())),
        "observed_top_two_glyph_suffixes": [divmod(code, BASE) for code, pair_count in sorted(upper.items())
                                           if pair_count == observed["any_bigram_upper"]],
        "observed_arbitrary_use_exact": details,
        "observed_arbitrary_use_any_occurrence_upper": uses,
        "pooled_seed": POOLED_SEED,
        "null_packets_per_family": PACKETS,
        "null_histograms": {
            name: {setting: dict(sorted(Counter(row[setting] for row in trials).items()))
                   for setting in observed} for name, trials in summaries.items()
        },
        "inclusive_tails": tails,
        "worst_family_tails": {setting: max(null[setting] for null in tails.values()) for setting in tests},
        "elapsed_seconds": perf_counter() - before,
    }
    dump("literal_marker_variants.json", result)
    print(result)


if __name__ == "__main__":
    main()
