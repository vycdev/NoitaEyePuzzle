"""Test a common early clause under separate fixed glyph charts in four branches."""

import json
import random
from collections import Counter, defaultdict
from itertools import chain, combinations, product
from time import perf_counter

from scripts.corpus import NAMES
from scripts.work.W069.literal_extent import ROW_CAP, suffix_null
from scripts.work.W069.screen import (
    EARLY,
    NULL_DRAWS,
    PROPOSAL_CAP,
    SHUFFLED,
    STARTS,
    WIDTH,
    clock_null,
    contract_digest,
    corpus,
    has_double,
    index_windows,
    opening_depths,
    replace,
    write_receipt,
)


GROUPS = ((0, 1, 2), (3,), (4, 6, 7, 8), (5,))
BODY_CHART = (0, 0, 0, 1, 2, 3, 2, 2, 2)
PLANT_SEED = 20261203869
CLOCK_SEED = 20261203669
SUFFIX_SEED = 20261203769
PLANTS = 64


def signature(anchor, clause):
    aliases = {}
    return tuple(aliases.setdefault(symbol, len(aliases)) for symbol in (anchor,) + clause)


def pair_signature(indices):
    return tuple(left == right for left, right in combinations(indices, 2))


def group_options(bodies):
    windows = [index_windows(body, STARTS, WIDTH) for body in bodies]
    common = set.intersection(*(set(bank) for bank in windows))
    early = {body[s:s + WIDTH] for s in EARLY for body in bodies}
    options = defaultdict(list)
    for word in sorted(common - early):
        options[signature(bodies[0][0], word)].append((word, tuple(tuple(bank[word]) for bank in windows)))
    return options, len(common)


def scan(bodies):
    chart_banks = [group_options(tuple(bodies[i] for i in group)) for group in GROUPS]
    options = [bank for bank, _ in chart_banks]
    common = set.intersection(*(set(bank) for bank in options))
    witnesses = {}
    for pattern in common:
        charts = tuple(bank[pattern] for bank in options)
        starts = {s for chart in charts for _, site_vector in chart for sites in site_vector for s in sites}
        if len(starts) >= 2:
            witnesses[pattern] = charts
    counts = [{"literal_before_veto": raw, "literal_after_veto": sum(map(len, bank.values())),
               "partitions": len(bank)} for bank, raw in chart_banks]
    return witnesses, counts


def replay(bodies):
    charts = []
    for group in GROUPS:
        root = bodies[group[0]]
        options = defaultdict(dict)
        for origin in STARTS:
            def same(i, start):
                return all(root[origin + offset] == bodies[i][start + offset] for offset in range(WIDTH))

            locations = tuple(tuple(start for start in STARTS if same(i, start)) for i in group)
            if not all(locations) or any(same(i, start) for i in group for start in EARLY):
                continue
            word = tuple(root[origin + offset] for offset in range(WIDTH))
            key = pair_signature((root[0],) + word)
            options[key][word] = locations
        charts.append(options)

    witnesses = {}
    for key in charts[0]:
        choices = tuple(chart.get(key, {}) for chart in charts)
        if not all(choices):
            continue
        for option in product(*(bank.values() for bank in choices)):
            placements = tuple(chain.from_iterable(option))
            if any(left != right for first, second in combinations(placements, 2)
                   for left in first for right in second):
                witnesses[key] = tuple(sorted(bank.items()) for bank in choices)
                break
    return witnesses


def repetition(pattern):
    return WIDTH - len(set(pattern[1:]))


def analyze(bodies):
    assert len({body[0] for body in bodies}) == 1
    assert all(len({bodies[i][:6] for i in group}) == 1 for group in GROUPS)
    assert len({bodies[group[0]][:6] for group in GROUPS}) == len(GROUPS)
    signatures, counts = scan(bodies)
    independent = replay(bodies)
    assert {pair_signature(pattern): charts for pattern, charts in signatures.items()} == independent
    repetitions = Counter(map(repetition, signatures))
    highest = max(repetitions, default=-1)
    return {"score": (highest, repetitions[highest]), "repetitions": dict(repetitions),
            "group_counts": counts,
            "witnesses": [{"pattern": pattern, "repeat_cells": repetition(pattern),
                           "chart_options": signatures[pattern]} for pattern in sorted(signatures)]}


def expected_depth(i, j):
    if j <= 2:
        return 24
    if i <= 2:
        return 2
    if i >= 6:
        return 20
    if i == 4 and j >= 6:
        return 9
    return 5


def synthetic_filler():
    bodies = [[66] for _ in NAMES]
    for t in range(1, 25):
        classes = {}
        for i, body in enumerate(bodies):
            representative = next(j for j in range(i + 1) if j == i or t < expected_depth(j, i))
            ordinal = classes.setdefault(representative, len(classes))
            body.append(1 + 9 * (t % 6) + ordinal)
    return tuple(tuple(body) for body in bodies)


def control_summary():
    rng = random.Random(PLANT_SEED)
    base = synthetic_filler()
    inventory = sorted(set(range(55, 83)) - {66})
    expected_depths = tuple(expected_depth(i, j) for i, j in combinations(range(len(base)), 2))
    grades = []
    for case in range(PLANTS):
        source = [0, 0, 1, 1, 2, 3]
        rng.shuffle(source)
        while has_double(source):
            rng.shuffle(source)
        starts = ()
        while len(set(starts)) < 2:
            starts = ((rng.randint(5, 15),) * 3
                      + (rng.randint(6, 15), rng.randint(10, 15), rng.randint(6, 15))
                      + (rng.randint(10, 14),) * 3)
        charts = [rng.sample(inventory, 4) for _ in GROUPS]
        if case % 2 == 0:
            for chart in charts:
                chart[0] = 66
        words = tuple(tuple(chart[symbol] for symbol in source) for chart in charts)
        plant = tuple(replace(body, start, words[group]) for body, start, group in zip(base, starts, BODY_CHART))
        decoy = tuple(rng.sample(inventory, WIDTH))
        negative = tuple(replace(body, starts[i], decoy) if i in GROUPS[1] else body
                         for i, body in enumerate(plant))
        for packet in (plant, negative):
            with_frame = tuple((100 + i,) + body for i, body in enumerate(packet))
            assert opening_depths(with_frame) == expected_depths
            assert all(not has_double(raw) for raw in with_frame)
        result = analyze(plant)
        broken = analyze(negative)
        target = signature(66, words[0])
        witness = next(entry for entry in result["witnesses"] if entry["pattern"] == target)
        for group, word, options in zip(GROUPS, words, witness["chart_options"]):
            positions = dict(options)[word]
            assert all(starts[i] in sites for i, sites in zip(group, positions))
        assert result["score"][0] >= 2 and broken["score"][0] < 2
        grades.append({"case": case, "starts": starts, "signature": target,
                       "planted_rank": result["score"], "distinct_W2_rank": broken["score"]})
    return {"seed": PLANT_SEED, "geometry_depth_histogram": dict(Counter(expected_depths)), "grades": grades}


def null_results(packets, eye_score):
    scores = []
    attempts = []
    for tries, packet in packets:
        scores.append(analyze(tuple(row[1:] for row in packet))["score"])
        attempts.append(tries)
    extreme = sum(score >= eye_score for score in scores)
    histogram = [{"score": score, "count": count} for score, count in sorted(Counter(scores).items())]
    return {"accepted": len(scores), "scores": scores, "histogram": histogram, "attempts": attempts,
            "at_least_eye": extreme, "inclusive_tail": (1 + extreme) / (1 + NULL_DRAWS)
            if len(scores) == NULL_DRAWS else None}


def main():
    started = perf_counter()
    protocol = contract_digest("Follow-up C correction fixed before scoring: use the four verified branches")
    controls = control_summary()
    rows, _ = corpus()
    assert opening_depths(rows) == tuple(expected_depth(i, j) for i, j in combinations(range(len(rows)), 2))
    labels = sorted(set(chain.from_iterable(rows)))
    eye = analyze(tuple(row[1:] for row in rows))
    clock = clock_null(rows, labels, SHUFFLED, random.Random(CLOCK_SEED), NULL_DRAWS, PROPOSAL_CAP)
    suffix = suffix_null(rows, random.Random(SUFFIX_SEED), NULL_DRAWS, ROW_CAP)
    null_clock = null_results(clock, eye["score"])
    null_suffix = null_results(suffix, eye["score"])
    receipt = {"contract_sha256": protocol, "eye": eye, "controls": controls, "clock_null": null_clock,
               "suffix_null": null_suffix, "settings": {"groups": [[NAMES[i] for i in group] for group in GROUPS],
               "width": WIDTH, "starts_inclusive": [STARTS.start, STARTS.stop - 1], "local_windows": 99,
               "clock_seed": CLOCK_SEED, "clock_cap": PROPOSAL_CAP, "suffix_seed": SUFFIX_SEED,
               "suffix_cap_per_row": ROW_CAP, "null_draws_per_arm": NULL_DRAWS},
               "runtime_seconds": perf_counter() - started}
    write_receipt("branch_charts.json", receipt)
    print(json.dumps({"eye_score": eye["score"], "eye_repeat_histogram": eye["repetitions"],
                      "eye_group_counts": eye["group_counts"], "control_pairs": len(controls["grades"]),
                      "null_clock": null_clock["histogram"], "null_suffix": null_suffix["histogram"],
                      "clock_tail": null_clock["inclusive_tail"], "suffix_tail": null_suffix["inclusive_tail"],
                      "seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
