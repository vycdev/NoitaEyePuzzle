"""Census of the predeclared W162 support relaxations and their nulls."""

import argparse
from collections import defaultdict, Counter
import gzip
import hashlib
from itertools import combinations
import json
import random
from time import perf_counter

import replay
import transport as w


VARIANTS = {
    "primary": (60, "row_repeat", None),
    "A1": (1027, "row_repeat", 1622100),
    "A2": (60, "dyad_repeat", 1622200),
    "A3": (1027, "dyad_repeat", 1622300),
    "all_arrows_unsplit": (1027, "all", None),
}


def aligned_arrows(rows, bodies, mode):
    dyads = defaultdict(lambda: defaultdict(set))
    per_row = {}
    for row in rows:
        (a, b), ((s, e), (t, u)) = row.dyad, row.spans
        arrow_positions = defaultdict(list)
        for i, j in zip(range(s, e), range(t, u)):
            arrow = (bodies[a][i], bodies[b][j])
            arrow_positions[arrow].append((i, j))
            dyads[row.dyad][arrow].add((i, j))
        per_row[row.id] = arrow_positions

    candidates = defaultdict(lambda: defaultdict(list))
    images = defaultdict(set)
    for row in rows:
        supported = []
        for arrow, sites in sorted(per_row[row.id].items()):
            crossrow = mode == "dyad_repeat" and any(
                i != j and k != l
                for (i, k), (j, l) in combinations(dyads[row.dyad][arrow], 2)
            )
            if mode == "all" or len(sites) >= 2 or crossrow:
                supported.append(arrow)
        images[row.dyad].update(target for _, target in supported)
        for pair in combinations(supported, 2):
            candidates[row.dyad][pair].append(row.id)
    return candidates, images


def counts_census(network, postings, active_regions):
    counts_table = []
    floor_dyads = {floor: defaultdict(set) for floor in range(2, 5)}
    for (a, b), pairs in sorted(network.items()):
        for region in active_regions:
            frequencies = Counter()
            one_leg = 0
            for pair in pairs:
                (x, y), (v, z) = pair
                counts = [len(postings.get((name, region), {}).get(glyph, ()))
                          for name, glyph in ((a, x), (a, v), (b, y), (b, z))]
                n1, n2 = sum(counts[:2]), sum(counts[2:])
                one_leg += ((min(counts[:2]) > 0 and n1 >= 4) !=
                            (min(counts[2:]) > 0 and n2 >= 4))
                if 0 in counts:
                    frequencies["absent"] += 1
                    continue
                frequencies[min(min(n1, n2), 4)] += 1
                for floor in range(2, min(min(n1, n2), 4) + 1):
                    floor_dyads[floor][a, b].add(pair)
            counts_table.append([a, b, region, len(pairs), frequencies["absent"],
                                 frequencies[2], frequencies[3], frequencies[4], one_leg])
    return {
        "columns": ["source", "target", "region", "candidate_pairs", "missing_glyph",
                    "min_leg_length_2", "min_leg_length_3", "passes_floor_4",
                    "only_one_leg_passes_floor_4"],
        "table": counts_table,
        "distinct_by_floor": {str(n): sum(map(len, dyads.values())) for n, dyads in floor_dyads.items()},
        "max_disjoint_by_floor": {str(n): w.disjoint_support(dyads) for n, dyads in floor_dyads.items()},
    }


def position_ledger(network, postings, regions):
    ledger = []
    for (a, b), pairs in sorted(network.items()):
        for region in regions:
            for ((x, y), (v, z)), rows in sorted(pairs.items()):
                sites = [list(postings.get((name, region), {}).get(glyph, ()))
                         for name, glyph in ((a, x), (a, v), (b, y), (b, z))]
                ledger.append([a, b, region, [[x, y], [v, z]], sorted(rows), sites])
    return ledger


def test_nulls(bodies, network, images, segments, scoring_segments, observed, seed, log):
    rng = random.Random(seed)
    map_rng = random.Random(rng.getrandbits(64))
    sequence_rng = random.Random(rng.getrandbits(64))
    postings = w.occurrence_index(bodies, scoring_segments)
    bins = w.image_bins(images, postings)
    map_scores, segment_scores = [], []
    for index in range(w.DRAWS):
        shuffle = w.shuffle_map(bins, map_rng)
        map_value = w.stat(network, postings, shuffle)[0]
        map_scores.append(map_value)
        try:
            draws = {name: w.shuffle_body(body, segments[name], sequence_rng)
                     for name, body in bodies.items()}
        except TimeoutError:
            w.write_line(log, {"draw": index, "cap": True})
            break
        carriers = {name: draw[0] for name, draw in draws.items()}
        segment_value = w.stat(network, w.occurrence_index(carriers, scoring_segments))[0]
        segment_scores.append(segment_value)
        w.write_line(log, {
            "draw": index, "map": [[*dyad, region, list(remap.items())]
                                   for (dyad, region), remap in shuffle.items()],
            "segment": carriers, "map_score": str(map_value), "segment_score": str(segment_value),
        })
    return [w.null_tail(x, observed) for x in (map_scores, segment_scores)], len(segment_scores)


def prepare_cases():
    rows = w.atlas_rows(w.ATLAS.read_bytes())
    with gzip.open(w.BULK / "eyes_null_draws.jsonl.gz", "rt") as log:
        bodies = json.loads(next(log))["bodies"]
    cases = {}
    initial_segments = w.free_segments(bodies, rows)
    audit = w.BULK / "support_null_draws.jsonl.gz"
    with gzip.open(audit, "wt", encoding="utf-8", compresslevel=3) as log:
        for label, (boundary, mode, seed) in VARIANTS.items():
            net, images = aligned_arrows(rows, bodies, mode)
            scoring_segments = w.free_segments(bodies, rows, boundary)
            positions = w.occurrence_index(bodies, scoring_segments)
            observed, support, witnesses = w.stat(net, positions, detail=True)
            active_regions = (0, 1) if boundary == 60 else (0,)
            census = counts_census(net, positions, active_regions)
            assert sum(map(len, support.values())) == census["distinct_by_floor"]["4"]
            tails, completed = [None, None], 0
            if seed is not None and observed is not None:
                w.write_line(log, {"variant": label})
                tails, completed = test_nulls(bodies, net, images, initial_segments, scoring_segments,
                                              observed, seed, log)
            cases[label] = {
                "census": census, "regional_witnesses": witnesses if mode != "all" else None,
                "candidate_positions": position_ledger(net, positions, active_regions)
                if label in ("primary", "A3") else None,
                "observed": str(observed) if mode != "all" else None,
                "tails_over_400": tails, "completed_draws": completed,
                "pass": bool(seed is not None and w.disjoint_support(support) >= 8 and
                             observed > 0 and all(p is not None and p <= 6 for p in tails)),
            }
    return cases, {"bytes": audit.stat().st_size, "sha256": hashlib.sha256(audit.read_bytes()).hexdigest()}


def independent_pairs(bodies, geometry, mode):
    by_row = {}
    for name, ((a, left), (b, right)) in geometry.items():
        by_row[name] = {(i, j, bodies[a][i], bodies[b][j]) for i, j in zip(left, right)}
    pairs = defaultdict(lambda: defaultdict(set))
    supported_images = defaultdict(set)
    for name, ((a, _), (b, _)) in geometry.items():
        this_row = by_row[name]
        union = this_row
        if mode == "dyad_repeat":
            union = set().union(*(by_row[ident] for ident, endpoints in geometry.items()
                                  if tuple(end[0] for end in endpoints) == (a, b)))
        left_sites, right_sites = defaultdict(set), defaultdict(set)
        for i, j, x, y in union:
            left_sites[x, y].add(i)
            right_sites[x, y].add(j)
        # If both endpoint sets have size at least two, the support graph has two disjoint edges.
        repeated = {(x, y) for _, _, x, y in this_row
                    if mode == "all" or min(len(left_sites[x, y]), len(right_sites[x, y])) >= 2}
        supported_images[a, b].update(y for _, y in repeated)
        for arrows in combinations(sorted(repeated), 2):
            pairs[a, b][arrows].add(name)
    return pairs, supported_images


def independent_census(bodies, geometry, cases, log):
    margins = replay.masks(bodies, geometry, 60)
    segments, fixed = replay.segment_margins(bodies, margins)
    verified = {}
    for label, (boundary, mode, seed) in VARIANTS.items():
        result = cases[label]
        free = replay.masks(bodies, geometry, boundary)
        pairs, target_images = independent_pairs(bodies, geometry, mode)
        postings = replay.postings(bodies, free)
        scores = replay.local_candidates(bodies, free, pairs)
        observed, witnesses = replay.pooled(scores, collect=True)
        if mode != "all":
            assert str(observed) == result["observed"] and witnesses == result["regional_witnesses"]
        if result["candidate_positions"] is not None:
            for a, b, region, [[x, y], [v, z]], rows, sites in result["candidate_positions"]:
                assert rows == sorted(pairs[a, b][((x, y), (v, z))])
                actual = [[i for i in free[name, region] if bodies[name][i] == glyph]
                          for name, glyph in ((a, x), (a, v), (b, y), (b, z))]
                assert sites == actual
        counts = result["census"]
        if result["candidate_positions"] is not None:
            assert len(result["candidate_positions"]) == sum(row[3] for row in counts["table"])
        floor_support = {floor: defaultdict(set) for floor in range(2, 5)}
        for a, b, region, n, zero, two, three, four, unbalanced in counts["table"]:
            histogram = Counter()
            one_leg = 0
            for ((x, y), (v, z)) in pairs[a, b]:
                a1, a2 = (len(postings[a, region][glyph]) for glyph in (x, v))
                b1, b2 = (len(postings[b, region][glyph]) for glyph in (y, z))
                left_capacity = a1+a2 if a1*a2 else 0
                right_capacity = b1+b2 if b1*b2 else 0
                histogram[min(left_capacity, right_capacity, 4)] += 1
                one_leg += (left_capacity >= 4) ^ (right_capacity >= 4)
                for floor in range(2, 5):
                    if min(left_capacity, right_capacity) >= floor:
                        floor_support[floor][a, b].add(((x, y), (v, z)))
            assert [sum(histogram.values()), histogram[0], histogram[2], histogram[3],
                    histogram[4], one_leg] == [n, zero, two, three, four, unbalanced]
        support = defaultdict(set)
        ids = replay.stratum_ids(scores)
        for (a, b, _), arrows in ids.items():
            support[a, b].update(arrows)
        best_disjoint = max((len(support[a])+len(support[b]) for a, b in combinations(support, 2)
                             if not set(a).intersection(b)), default=0)
        assert best_disjoint == counts["max_disjoint_by_floor"]["4"]
        assert sum(map(len, support.values())) == counts["distinct_by_floor"]["4"]
        for floor, floor_dyads in floor_support.items():
            sums = [len(floor_dyads[a])+len(floor_dyads[b]) for a, b in combinations(floor_dyads, 2)
                    if len(set((*a, *b))) == 4]
            assert max(sums, default=0) == counts["max_disjoint_by_floor"][str(floor)]
            assert sum(map(len, floor_dyads.values())) == counts["distinct_by_floor"][str(floor)]
        if seed is not None and observed is not None:
            assert next(log)["variant"] == label
            tails = replay_variant_draws(bodies, free, pairs, postings, target_images, ids, observed,
                                         segments, fixed, log, result["completed_draws"])
            assert tails == result["tails_over_400"]
        verified[label] = {
            "regional_candidates": sum(row[3] for row in counts["table"]),
            "regional_projections": len(witnesses), "null_draws": result["completed_draws"],
        }
    assert next(log, None) is None
    return verified


def replay_variant_draws(bodies, free, pairs, postings, images, ids, observed, segments, fixed, log, n):
    hits = [1, 1]
    for index in range(n):
        draw = next(log)
        assert draw["draw"] == index
        transformations = {}
        for a, b, region, mapping in draw["map"]:
            transform = dict(mapping)
            bins = {g: min(3, len(postings[b, region][g])) for g in images[a, b]}
            nonzero = {g for g, count in bins.items() if count}
            assert set(transform) == set(transform.values()) == nonzero
            assert all(bins[g] == bins[h] for g, h in transform.items())
            transformations[a, b, region] = transform
        replay.validate_segment_draw(bodies, draw["segment"], segments, fixed)
        for arm, (input_bodies, remap, key) in enumerate((
            (bodies, transformations, "map_score"), (draw["segment"], None, "segment_score")
        )):
            projected = replay.local_candidates(input_bodies, free, pairs, remap)
            assert replay.stratum_ids(projected) == ids
            score = replay.pooled(projected)[0]
            assert str(score) == draw[key]
            hits[arm] += score >= observed
    if n < w.DRAWS:
        assert next(log)["cap"]
        return [None, None]
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    start, tick = w.utc(), perf_counter()
    cases, bulk = prepare_cases()
    bodies, _ = replay.physical_bodies()
    with gzip.open(w.BULK / "support_null_draws.jsonl.gz", "rt") as log:
        checked = independent_census(bodies, replay.atlas_markdown(), cases, map(json.loads, log))
    w.write_json(w.OUT / "support.json", {
        "cases": cases, "bulk": bulk, "independent_replay": checked, "start_utc": start, "end_utc": w.utc(),
        "seconds": round(perf_counter() - tick, 6),
    })


if __name__ == "__main__":
    main()
