#!/usr/bin/env python3
"""Replay sparse control edits and both nulls via literal pupil differences."""

import json
import random
from collections import Counter
from time import perf_counter

import replay as literal
from replay_followups import directions, write

SEEDS = {
    "positive": (3039500, 3039800),
    "nuisance": (3039600, 3039900),
    "negative": (3039700, 3040000),
}


def sample_assignments(blocks, rng):
    altered = {}
    for panel, strata in blocks.items():
        lookup = {}
        for source in strata:
            target = source[:]
            rng.shuffle(target)
            lookup.update(zip(source, target))
        altered[panel] = lookup
    return altered


def compare_nulls(data, scores, observed, name, case, blocks, panels, pairs):
    seeds = SEEDS[name]
    occurrences, directions_rng = [random.Random(seed + case) for seed in seeds]
    shared_blocks = sorted(panels)
    both = {"occurrence": [], "direction": []}
    for _ in range(399):
        mapping = sample_assignments(blocks, occurrences)
        named = {}
        for p in shared_blocks:
            named[p] = [list(range(5)) for _ in range(3)]
            for coordinate in named[p]:
                directions_rng.shuffle(coordinate)
        profile, geometry = {}, {}
        for row, batch in data.items():
            profile[row], geometry[row] = [], []
            for target, predicted, actual, original in batch:
                changed = mapping[target].get(actual, actual)
                profile[row].append((literal.difference(predicted, changed),))
                if original is not None:
                    c, a, b = original
                    geometry[row].append(((c, named[target][c][a], named[target][c][b]),))
        both["occurrence"].append(literal.score(profile, pairs)[0])
        both["direction"].append(literal.score(geometry, pairs)[0])
    for kind, choices in both.items():
        expect = scores[kind]
        assert literal.digest(choices) == expect["digest"]
        assert Counter(s[-1] for s in choices) == {int(k): v for k, v in expect["histogram"].items()}
        assert 1 + sum(s[-1] >= observed[-1] for s in choices) == expect["numerator"]


def run():
    start, tick = literal.stamp(), perf_counter()
    report = json.loads((literal.RESULTS / "sparse.json").read_text())
    fixtures = json.loads((literal.GENERATED / "sparse_packets.json").read_text())
    assert len(report["cases"]) == len(fixtures) == 24
    exposures = Counter()
    fully_scored = 0
    for result, fixture in zip(report["cases"], fixtures):
        case = result["case"]
        assert fixture["case"] == case
        orientation = fixture["orientation"]
        truth = tuple(result["true_rule"])
        rows, kept = fixture["rows"], fixture["kept"]
        pairs = literal.get_disjoint(rows)
        variants = {
            name: {p: [literal.triple(g) for g in body] for p, body in fixture[name].items()}
            for name in SEEDS
        }
        original = variants["positive"]
        matched = directions(original, random.Random(3039400 + case),
                             {pair[1][0] for pair in rows.values()}, (truth[0],))
        assert matched == variants["negative"]
        for name, panels in variants.items():
            assert all(a != b for panel in panels.values() for a, b in zip(panel, panel[1:]))
            assert all(len(set(panels[legs[1][0]])) == 83 for legs in rows.values())
            core = literal.cores(rows, panels)
            components = literal.observations(core, kept, panels)
            support = literal.support(components, pairs)
            assert support["counts"] == report["eligibility"]
            assert support["holdout_total"] == 8 and support["pass"]
            observed, positive_pairs = literal.score(components, pairs)
            archived = result[name]
            assert literal.serialized(observed) == archived["picked"]
            assert literal.serialized(positive_pairs) == archived["positive_pairs"]
            assert archived["selected_truth"] == (observed[0] == truth)
            assert {row: sum(rec[-1] == truth for rec in comps)
                    for row, comps in components.items()} == archived["literal_true_hits"]
            spots = {
                row: [(a, b, x, y, edit) for (_, _, a, b, _, x, y, edit) in batch if x is not None]
                for row, batch in components.items()
            }
            if name != "negative":
                for row, (i, j, expected, actual) in result["signals"].items():
                    assert any(a[1] == i and b[1] == j and x == expected and y == actual and edit == truth
                               for a, b, x, y, edit in spots[row])
            if name == "nuisance":
                for row, (i, j, rule) in result["nuisance_sites"].items():
                    assert any(a[1] == i and b[1] == j and edit == tuple(rule)
                               for a, b, _, _, edit in spots[row])
            reduced = {
                row: [(target[0], literal.triple(x), literal.triple(y), edit)
                      for _, target, x, y, edit in batch]
                for row, batch in spots.items()
            }
            strata = literal.permutation_blocks(panels, orientation, rows)
            compare_nulls(reduced, archived, observed, name, case, strata, panels, pairs)
            exposures[name] += len(components)
            fully_scored += 798
    write("replay_sparse.json", {"cases": len(fixtures), "native_geometry_batches": exposures,
                                "regraded_conditional_draws": fully_scored},
          start, tick)


if __name__ == "__main__":
    run()
