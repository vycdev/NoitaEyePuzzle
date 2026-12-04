#!/usr/bin/env python3
"""Independent equivariance replay of the conditional nulls and geometry bound."""

import argparse
import json
import random
from collections import Counter
from itertools import product
from time import perf_counter

import replay as literal


def write(name, result, start, tick):
    result.update(started_utc=start, finished_utc=literal.stamp(), wall_seconds=perf_counter() - tick)
    (literal.RESULTS / name).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print({k: v for k, v in result.items() if not isinstance(v, (list, dict))})


def directions(panels, rng, targets=None, dimensions=(0, 1, 2)):
    chosen = sorted(panels if targets is None else targets)
    changed = {}
    for panel in chosen:
        maps = {}
        for dimension in dimensions:
            new = [0, 1, 2, 3, 4]
            rng.shuffle(new)
            maps[dimension] = dict(enumerate(new))
        changed[panel] = [
            tuple(pupil if i not in maps else maps[i][pupil] for i, pupil in enumerate(glyph))
            for glyph in panels[panel]
        ]
    return dict(panels, **changed)


def conjugated(observations, alternate, rename_expected):
    maps = {}
    for row, batch in observations.items():
        new = []
        for side, offset, (a, i), (b, j), _, predicted_code, _, _ in batch:
            source, actual = alternate[a][i], alternate[b][j]
            expected = predicted_code
            if predicted_code is not None and rename_expected:
                expected = rename_expected[b][predicted_code]
            rule = literal.difference(None if expected is None else literal.triple(expected), actual)
            new.append((side, offset, (a, i), (b, j), literal.integer(source), expected,
                        literal.integer(actual), rule))
        maps[row] = new
    return maps


def translation(panels, alternate):
    return {
        panel: {literal.integer(old): literal.integer(new) for old, new in zip(panels[panel], changed)}
        for panel, changed in alternate.items()
    }


def pairs_for_geometry(obs, pairs, train):
    training_slots = {x[-1][0] for row in train for x in obs[row] if x[-1] is not None}
    sites = {
        row: {x[-1][0] for x in batch if x[-1] is not None} for row, batch in obs.items()
    }
    possible_pairs = [(a, b, sorted(sites[a] & sites[b]))
                      for a, b in pairs if sites[a] & sites[b]]
    after_training = [(a, b, sorted(set(slots) & training_slots))
                      for a, b, slots in possible_pairs if set(slots) & training_slots]
    return possible_pairs, after_training


def verify_widening():
    output = json.loads((literal.RESULTS / "wider.json").read_text())
    assert len(output["settings"]) == 13
    panels, face, _, _ = literal.read_native()
    atlas = literal.atlas_rows(None)
    all_cores = literal.cores(atlas, panels)
    union_refs = {row: {} for row in atlas}
    scopes = []
    geometry_invariant = []
    profile_block = literal.permutation_blocks(panels, face, atlas)
    for entry in output["settings"]:
        train, hold = tuple(entry["train"]), tuple(entry["holdout"])
        rows = {r: atlas[r] for r in train + hold}
        kept, removed = literal.mask(rows, panels, entry["training_width"], entry["holdout_width"],
                                     train, hold)
        disjoint = literal.get_disjoint(rows, hold)
        assert literal.digest((kept, removed, disjoint)) == entry["geometry_digest"]
        assert {k: len(v) for k, v in kept.items()} == entry["keep_counts"]
        actual = literal.observations(all_cores, kept, panels)
        assert literal.digest(actual) == entry["observation_digest"]
        observed, positive = literal.score(actual, disjoint, train, hold)
        assert literal.serialized(observed) == entry["selected"]
        assert literal.serialized(positive) == entry["positive_pairs"]
        support = literal.support(actual, disjoint, hold)
        assert literal.serialized(support) == entry["support"]
        candidates, post_training = pairs_for_geometry(actual, disjoint, train)
        assert literal.serialized(candidates) == entry["direction_certificate"]["disjoint_pair_common_coordinates"]
        if not post_training or not support["pass"]:
            geometry_invariant.append(entry["name"])
        targets_possible = {}
        for row in hold:
            options = set()
            for item in actual[row]:
                (panel, _), forecast, native = item[3], item[5], item[6]
                if forecast is None:
                    continue
                actual_triplet = literal.triple(native)
                group = next((xs for xs in profile_block.get(panel, []) if actual_triplet in xs), [actual_triplet])
                for candidate in group:
                    diff = literal.difference(literal.triple(forecast), candidate)
                    if diff is not None:
                        options.add(diff)
            targets_possible[row] = options
        shared = [(a, b, sorted(targets_possible[a] & targets_possible[b])) for a, b in disjoint]
        assert literal.serialized(shared) == entry["occurrence_certificate"]["shared_rules_on_disjoint_rows_upper_bound"]
        for row, refs in kept.items():
            for record in refs:
                union_refs[row][literal.digest(record)] = record
        scopes.append((train, hold, kept, disjoint, support["pass"]))

    catalog = {row: list(refs.values()) for row, refs in union_refs.items()}
    joined = literal.observations(all_cores, catalog, panels)
    indexed = {row: {
        tuple(location[:2]) + (tuple(location[2]), tuple(location[3])): i
        for i, location in enumerate(catalog[row])
    } for row in catalog}
    for model, seed in (("occurrence", 3036001), ("direction", 3036002)):
        if model == "occurrence":
            alternatives = literal.null_iterator(panels, profile_block, seed, 999)
        else:
            rng = random.Random(seed)
            alternatives = (directions(panels, rng) for _ in range(999))
        draws, maxima = [], []
        for draw, alternate in enumerate(alternatives):
            renamed = translation(panels, alternate) if model == "direction" else None
            union = conjugated(joined, alternate, renamed)
            by_scope, stats = [], []
            for train, hold, kept, disjoint, active in scopes:
                obs = {row: [union[row][indexed[row][tuple(ref[:2]) + (ref[2], ref[3])]]
                             for ref in locations]
                       for row, locations in kept.items()}
                if draw in (0, 998):
                    rebuilt = literal.observations(literal.cores(atlas, alternate, verify=False), kept, alternate)
                    assert rebuilt == obs
                    assert literal.support(rebuilt, disjoint, hold)["pass"] == active
                vector = literal.score(obs, disjoint, train, hold)[0]
                by_scope.append(vector)
                stats.append(vector[-1] if active else 0)
            draws.append(by_scope)
            maxima.append(max(stats))
        assert literal.digest(draws) == output["joint"][model]["digest"]
        assert maxima == output["joint"][model]["maxima"]

    return {"widened_settings_replayed": len(scopes), "widened_joint_vectors_replayed": 1998,
            "direction_exactly_zero_with_training_coordinate": geometry_invariant}


def verify_hard():
    reported = json.loads((literal.RESULTS / "hard.json").read_text())
    fixtures = json.loads((literal.GENERATED / "plant_packets.json").read_text())
    saved = json.loads((literal.GENERATED / "hard_packets.json").read_text())
    assert len(reported["cases"]) == len(fixtures) == len(saved) == 24
    count, flags = 0, {}
    for entry, fixture, original_hard in zip(reported["cases"], fixtures, saved):
        case = fixture["case"]
        assert case == entry["case"] == original_hard["case"]
        positive = {p: [literal.triple(g) for g in x] for p, x in fixture["positive"].items()}
        rows, keep, orient = fixture["rows"], fixture["kept"], fixture["orientation"]
        pairs = literal.get_disjoint(rows)
        hard = directions(positive, random.Random(3037100 + case),
                          {legs[1][0] for legs in rows.values()}, (fixture["true_rule"][0],))
        assert {p: [literal.integer(g) for g in line] for p, line in hard.items()} == original_hard["hard"]
        positive_obs = literal.observations(literal.cores(rows, positive), keep, positive)
        hard_obs = literal.observations(literal.cores(rows, hard), keep, hard)
        for row in keep:
            for a, b in zip(positive_obs[row], hard_obs[row]):
                assert (a[5] is None) == (b[5] is None)
                if a[5] is not None:
                    changed = []
                    for item in (a, b):
                        expected, observed = map(literal.triple, item[5:7])
                        changed.append(tuple(i for i in range(3) if expected[i] != observed[i]))
                    assert changed[0] == changed[1]
        for kind, panels, obs, base_seed in (
            ("hard", hard, hard_obs, 3037400),
            ("positive", positive, positive_obs, 3037300),
        ):
            actual, positive_pairs = literal.score(obs, pairs)
            assert literal.serialized(actual) == entry[kind]["selected"]
            assert literal.serialized(positive_pairs) == entry[kind]["positive_pairs"]
            assert literal.support(obs, pairs)["pass"]
            rng = random.Random(base_seed + case)
            draws = []
            for _ in range(399):
                alternate = directions(panels, rng)
                new = conjugated(obs, alternate, translation(panels, alternate))
                draws.append(literal.score(new, pairs)[0])
            assert literal.digest(draws) == entry[kind]["direction"]["digest"]
            count += len(draws)
            if kind == "hard":
                literal.verify_draws(entry[kind]["occurrence"], rows, keep, hard, orient, 3037200 + case)
                count += 399
            if kind == "positive":
                assert literal.serialized(actual[0]) == fixture["true_rule"]
            for name in ("occurrence", "both"):
                flags.setdefault(kind, Counter())[name] += entry[kind][f"{name}_flag"]
    assert flags == reported["counts"]
    assert count == 28728
    return {"matched_hard_cases": 24, "null_vectors_replayed": count, "flags": flags}


def bound():
    recorded = json.loads((literal.RESULTS / "bound.json").read_text())
    panels, _, _, _ = literal.read_native()
    atlas = literal.atlas_rows(None)
    all_ids = sorted(atlas)
    scopes = (("original", literal.TRAIN, literal.HOLD), ("components", all_ids[:5], all_ids[5:]))
    records, summaries = [], []
    for split, training, holdout in scopes:
        for train_reverse, hold_reverse in product((False, True), repeat=2):
            rows = {row: (atlas[row][::-1] if (train_reverse if row in training else hold_reverse)
                          else atlas[row]) for row in list(training) + list(holdout)}
            comparisons = literal.raw_pairs(rows, panels, 24)
            ids = literal.get_disjoint(rows, holdout)
            maximal = literal.observations(literal.cores(rows, panels), comparisons, panels)
            layers = {
                w: {row: [
                    item for item in batch if (-w <= item[1] < w)
                ] for row, batch in maximal.items()}
                for w in range(1, 25)
            }
            core_only = {(panel, i) for row in training for panel, lo, hi in rows[row] for i in range(lo, hi)}
            statistics, witnesses = Counter(), {}

            def eligible(data, scope, prohibited):
                used = set()
                keep = {}
                for row in scope:
                    keep[row] = []
                    for item in data[row]:
                        endpoints = frozenset(item[2:4])
                        if endpoints in used or not endpoints.isdisjoint(prohibited):
                            continue
                        used.add(endpoints)
                        if item[5] is not None:
                            keep[row].append(item)
                return keep

            for t, h in product(range(1, 25), repeat=2):
                taboo = core_only | {cell for row in training for item in layers[t][row] for cell in item[2:4]}
                train_sites = eligible(layers[t], training, set())
                hold_sites = eligible(layers[h], holdout, taboo)
                n = sum(map(len, hold_sites.values()))
                supported = n >= 8 and any(hold_sites[a] and hold_sites[b] for a, b in ids)
                _, live = pairs_for_geometry({**train_sites, **hold_sites}, ids, training)
                coords = sorted({c for _, _, slots in live for c in slots})
                records.append((split, train_reverse, hold_reverse, t, h, n, supported, coords))
                statistics["attempts"] += 1
                statistics["supported"] += supported
                statistics["geometric"] += bool(coords)
                statistics["not_ruled_out"] += supported and bool(coords)
                if supported:
                    for c in coords:
                        if c in witnesses:
                            continue
                        left, right = next((a, b) for a, b, slots in live if c in slots)
                        fit = next(p for p in training if any(x[-1] is not None and x[-1][0] == c
                                                             for x in train_sites[p]))
                        witnesses[c] = {
                            "training_width": t, "holdout_width": h, "rows": (fit, left, right),
                            "flanks": [next(item for item in sites[row] if item[-1] is not None and item[-1][0] == c)
                                       for row, sites in ((fit, train_sites), (left, hold_sites), (right, hold_sites))],
                        }
            summaries.append({"split": split, "train_reverse": train_reverse, "hold_reverse": hold_reverse,
                              "counts": statistics, "witnesses": witnesses})
    assert literal.digest(records) == recorded["digest"]
    assert literal.serialized(summaries) == recorded["buckets"]
    return {"scope_records_replayed": len(records), "exact_zero_count": recorded["exact_zero_count"]}


def run():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("wider", "hard", "bound"))
    stage = cli.parse_args().stage
    start, tick = literal.stamp(), perf_counter()
    task = {"wider": verify_widening, "hard": verify_hard, "bound": bound}[stage]
    write(f"replay_{stage}.json", task(), start, tick)


if __name__ == "__main__":
    run()
