"""Replicated matching likelihood with exact independent recipient-map tails."""

from bisect import bisect_left
from collections import Counter
from functools import lru_cache
import gzip
import hashlib
from itertools import permutations
import json
from math import prod
import random
from time import perf_counter

import matching as m
from power import role_projections, selective_arm
import replay
import transport as w


N = 128
DEPTHS = (2, 3, 8)
ARMS = ("ordinary", "plant1", "plant2", "plant3", "crossed1", "crossed2", "crossed3")
CORRECTION = 180


def new_dyad(index, rows, geometries):
    row = geometries[index % len(geometries)]
    segments, carrier, _ = w.synthetic_pair(row, rows, 1630000+index)
    info = role_projections(carrier, row, segments)
    arms = [selective_arm(carrier, info, k, 1632000+4*index+k)[0] for k in range(4)]
    maps = [random.Random(1637000+3*index+k-1).sample(range(6), 6) for k in (1, 2, 3)]
    rng = random.Random(1641000+index)
    site_draws = []
    for _ in range(w.DRAWS):
        body = selective_arm(carrier, info, 0, rng.getrandbits(64))[0]
        site_draws.append([[labels.index(body[name][p]) for p in cells]
                           for name, (labels, cells, _) in info.items()])
    record = {"index": index, "row": row.id, "arms": arms, "site_nulls": site_draws, "cross_maps": maps}
    projections = [[order for _, _, order in role_projections(body, row, segments).values()]
                   for body in arms]
    return record, projections


@lru_cache(maxsize=16384)
def mapped_distribution(left, right):
    right_indices = [i for i in range(len(m.ROLE_PAIRS)) if (1 << i) & right]
    histograms = [Counter() for _ in range(3)]
    for permutation in m.PERMUTED_BITS:
        mapped = sum(permutation[i] for i in right_indices)
        for histogram, value in zip(histograms, m.matching_sizes(left & mapped)):
            histogram[value] += 1
    return histograms


def score_dyad(record, projections):
    scores, distributions = [], []
    for left, right in projections:
        a, b = m.graph(left), m.graph(right)
        scores.append(m.matching_sizes(a & b))
        distributions.append(mapped_distribution(a, b))
    for k, translation in enumerate(record["cross_maps"], 1):
        left, right = projections[k]
        renamed = [translation[role] for role in right]
        scores.append(m.matching_sizes(m.graph(left) & m.graph(renamed)))
        distributions.append(distributions[k])
    return {
        "scores": scores, "maps": distributions,
        "site": [m.matching_sizes(m.graph(a) & m.graph(b)) for a, b in record["site_nulls"]],
    }


def product_tail(histograms, cutoff):
    if not cutoff:
        return 720**len(histograms)
    distribution = {1: 1}
    for factor in histograms:
        next_distribution = Counter()
        for previous, n in distribution.items():
            for value, multiplicity in factor.items():
                if value:
                    next_distribution[min(cutoff, previous*value)] += n*multiplicity
        distribution = next_distribution
    return distribution.get(cutoff, 0)


def combined(dyads, calculator):
    output = []
    for depth in DEPTHS:
        batch = dyads[:depth]
        null_patterns = [tuple(prod(d["site"][i][k] for d in batch) for k in range(3))
                         for i in range(w.DRAWS)]
        denom = 720**depth
        summary = []
        for arm in range(len(ARMS)):
            values = [prod(d["scores"][arm][k] for d in batch) for k in range(3)]
            map_tails = [calculator([d["maps"][arm][k] for d in batch], value)
                         for k, value in enumerate(values)]
            site_tails = [1+sum(result[k] >= value for result in null_patterns)
                          for k, value in enumerate(values)]
            flag = any(value and p*CORRECTION <= denom and q*CORRECTION <= 400
                       for value, p, q in zip(values, map_tails, site_tails))
            summary.append([values, map_tails, site_tails, flag])
        output.append(summary)
    return output


def sample(rows, log):
    by_id = {row.id: row for row in rows}
    geometries = [by_id[ident] for ident in w.SYNTHETIC_ROWS]
    counts = [[0] * len(ARMS) for _ in DEPTHS]
    blocked = []
    for i in range(N):
        try:
            dyad_records = [new_dyad(8*i+k, rows, geometries) for k in range(8)]
        except TimeoutError as error:
            blocked.append({"panel": i, "why": str(error)})
            continue
        paired = [score_dyad(record, projections) for record, projections in dyad_records]
        stats = combined(paired, product_tail)
        for tally, group in zip(counts, stats):
            for arm, (_, _, _, flag) in enumerate(group):
                tally[arm] += flag
        w.write_line(log, {"panel": i, "dyads": [record for record, _ in dyad_records], "stats": stats})
    return counts, blocked


@lru_cache(maxsize=16384)
def named_map_histograms(left, right):
    histograms = [Counter() for _ in range(3)]
    for p in permutations(range(6)):
        related = {tuple(sorted((p[a], p[b]))) for a, b in right}
        score = m.deletion_counts(frozenset(left.intersection(related)))[1:]
        for histogram, value in zip(histograms, score):
            histogram[value] += 1
    return histograms


def independent_dyad(record, geometry):
    first, roles, sites, planted_graphs = m.read_projections(record, geometry)
    scores = [m.deletion_counts(a & b)[1:] for a, b in planted_graphs]
    distributions = [named_map_histograms(a, b) for a, b in planted_graphs]
    _, right = first
    for index, rename in enumerate(record["cross_maps"], 1):
        assert sorted(rename) == list(range(6))
        left_graph, right_graph = planted_graphs[index]
        body = list(record["arms"][index][right])
        body_roles = roles[right]
        for p in sites[right]:
            body[p] = body_roles[rename[body_roles.index(body[p])]]
        assert all(a != b for a, b in zip(body, body[1:]))
        new_graph = m.chord_edges([body_roles.index(body[p]) for p in sites[right]])
        assert new_graph == {tuple(sorted((rename[a], rename[b]))) for a, b in right_graph}
        assert m.deletion_counts(new_graph) == m.deletion_counts(right_graph)
        scores.append(m.deletion_counts(new_graph & left_graph)[1:])
        distributions.append(distributions[index])
    site = []
    for plans in record["site_nulls"]:
        graphs = []
        for name, plan in zip(first, plans):
            assert Counter(plan) == dict.fromkeys(range(6), 2)
            body = list(first[name])
            for p, role in zip(sites[name], plan):
                body[p] = roles[name][role]
            assert all(a != b for a, b in zip(body, body[1:]))
            graphs.append(m.chord_edges(plan))
        site.append(m.deletion_counts(graphs[0] & graphs[1])[1:])
    assert len(site) == 399
    return {"scores": scores, "maps": distributions, "site": site}


def product_distribution(histograms):
    distribution = {1: 1}
    for factor in histograms:
        next_distribution = Counter()
        for a, n in distribution.items():
            for b, k in factor.items():
                if b:
                    next_distribution[a*b] += n*k
        distribution = next_distribution
    return distribution


def meet_in_middle(histograms, cutoff):
    if cutoff == 0:
        return 720**len(histograms)
    mid = len(histograms)//2
    left = product_distribution(histograms[:mid])
    right = product_distribution(histograms[mid:])
    values = sorted(right)
    suffix = [0] * (len(values)+1)
    for i in reversed(range(len(values))):
        suffix[i] = suffix[i+1] + right[values[i]]
    return sum(freq*suffix[bisect_left(values, (cutoff+a-1)//a)] for a, freq in left.items())


def audit(log, counts, blocked):
    geometry = replay.atlas_markdown()
    tally = [[0] * len(ARMS) for _ in DEPTHS]
    sizes = Counter()
    completed = set()
    for packet in log:
        i = packet["panel"]
        assert [d["index"] for d in packet["dyads"]] == list(range(8*i, 8*i+8))
        dyads = [independent_dyad(record, geometry) for record in packet["dyads"]]
        independent = combined(dyads, meet_in_middle)
        assert independent == packet["stats"]
        for expected, group in zip(tally, independent):
            for arm, (_, _, _, flag) in enumerate(group):
                expected[arm] += flag
        completed.add(i)
        sizes.update(record["row"] for record in packet["dyads"])
    assert completed == set(range(N)) - {item["panel"] for item in blocked}
    assert counts == tally
    return {"independent_panels": len(completed), "independent_dyads": sum(sizes.values()),
            "site_draw_pairs_replayed": sum(sizes.values())*399, "geometries": dict(sizes)}


def main():
    tick, start = perf_counter(), w.utc()
    rows = w.atlas_rows(w.ATLAS.read_bytes())
    path = w.BULK / "joint_draws.jsonl.gz"
    with gzip.open(path, "wt", encoding="utf-8", compresslevel=3) as handle:
        counts, blocked = sample(rows, handle)
    with gzip.open(path, "rt") as handle:
        replayed = audit(map(json.loads, handle), counts, blocked)
    by_depth = {}
    for depth, tally in zip(DEPTHS, counts):
        control_ok = max(tally[0], *tally[4:]) <= 10
        by_depth[depth] = {"flags": dict(zip(ARMS, tally)),
                           "qualifying_plant_sizes": [k for k in (1, 2, 3) if control_ok and tally[k] >= 96]}
    w.write_json(w.OUT / "joint.json", {
        "by_depth": by_depth, "blocked": blocked, "replay": replayed,
        "bulk_bytes": path.stat().st_size, "bulk_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "start_utc": start, "end_utc": w.utc(), "seconds": round(perf_counter()-tick, 6),
    })


if __name__ == "__main__":
    main()
