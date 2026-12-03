"""Conditional matching likelihood for a small number of planted cycling pairs."""

from collections import Counter
from functools import lru_cache
import gzip
import hashlib
from itertools import combinations, permutations
import json
import random
from time import perf_counter

from power import ROLE_PAIRS, cycles, role_projections, selective_arm
import replay
import transport as w


BLOCKS = 192
EDGE_BITS = {edge: 1 << i for i, edge in enumerate(ROLE_PAIRS)}
PERMUTED_BITS = [
    tuple(EDGE_BITS[tuple(sorted((p[x], p[y])))] for x, y in ROLE_PAIRS)
    for p in permutations(range(6))
]
TEMPLATES = [
    [sum(EDGE_BITS[edge] for edge in edges) for edges in combinations(ROLE_PAIRS, k)
     if len({vertex for edge in edges for vertex in edge}) == 2*k]
    for k in (1, 2, 3)
]


def graph(order):
    return sum(bit for edge, bit in EDGE_BITS.items() if cycles(order, edge))


@lru_cache(maxsize=1 << 15)
def matching_sizes(graph_bits):
    return tuple(sum((graph_bits & edges) == edges for edges in family) for family in TEMPLATES)


def calibrated_scores(left, right, order_nulls):
    value = matching_sizes(left & right)
    right_indices = [i for i in range(len(ROLE_PAIRS)) if (1 << i) & right]
    maps = [matching_sizes(left & sum(p[i] for i in right_indices)) for p in PERMUTED_BITS]
    return (
        value,
        [sum(candidate[i] >= value[i] for candidate in maps) for i in range(3)],
        [1 + sum(candidate[i] >= value[i] for candidate in order_nulls) for i in range(3)],
    )


def graded(value, map_tails, order_tails):
    supplied = [score > 0 and p <= 36 and q <= 20
                for score, p, q in zip(value, map_tails, order_tails)]
    unknown = any(score > 0 and p <= 12 and q <= 6
                  for score, p, q in zip(value, map_tails, order_tails))
    return supplied, unknown


def packet(block, fixed_rows, atlas):
    row = fixed_rows[block % len(fixed_rows)]
    segments, carrier, _ = w.synthetic_pair(row, atlas, 1627000+block)
    info = role_projections(carrier, row, segments)
    arms = [selective_arm(carrier, info, k, 1628000+4*block+k)[0] for k in range(4)]
    rng = random.Random(1629000+block)
    order_nulls = []
    for _ in range(w.DRAWS):
        baseline = selective_arm(carrier, info, 0, rng.getrandbits(64))[0]
        order_nulls.append([[labels.index(baseline[name][p]) for p in sites]
                            for name, (labels, sites, _) in info.items()])
    return row, segments, arms, order_nulls


def sample(rows, log):
    row_by_id = {row.id: row for row in rows}
    fixed_rows = [row_by_id[ident] for ident in w.SYNTHETIC_ROWS]
    result = []
    for block in range(BLOCKS):
        try:
            row, segments, arms, nulls = packet(block, fixed_rows, rows)
        except TimeoutError as error:
            result.append({"block": block, "cap": str(error)})
            continue
        w.write_line(log, {"block": block, "row": row.id, "arms": arms, "site_nulls": nulls})
        order_null_values = [matching_sizes(graph(a) & graph(b)) for a, b in nulls]
        summaries = []
        for bodies in arms:
            left, right = [graph(projection) for _, _, projection in role_projections(bodies, row, segments).values()]
            values, map_tails, order_tails = calibrated_scores(left, right, order_null_values)
            supplied, corrected = graded(values, map_tails, order_tails)
            summaries.append({
                "scores": values, "map_over_720": map_tails, "site_over_400": order_tails,
                "supplied_k": supplied, "unknown_k_flag": corrected,
            })
        result.append({"block": block, "row": row.id, "arms": summaries})
    return result


def chord_edges(order):
    positions = {x: [] for x in range(6)}
    for index, role in enumerate(order):
        positions[role].append(index)
    edges = set()
    for a, b in ROLE_PAIRS:
        p, r = positions[a]
        q, s = positions[b]
        if p < q < r < s or q < p < s < r:
            edges.add((a, b))
    return frozenset(edges)


@lru_cache(maxsize=1 << 15)
def deletion_counts(edges):
    if not edges:
        return (1, 0, 0, 0)
    first = min(x for edge in edges for x in edge)
    without_first = frozenset(edge for edge in edges if first not in edge)
    coeff = list(deletion_counts(without_first))
    for a, b in edges:
        if first not in (a, b):
            continue
        remainder = frozenset(edge for edge in without_first if a not in edge and b not in edge)
        tail = deletion_counts(remainder)
        for i in range(1, 4):
            coeff[i] += tail[i-1]
    return tuple(coeff)


def permuted_tail(left, right, value):
    hits = [0, 0, 0]
    for p in permutations(range(6)):
        related = {tuple(sorted((p[a], p[b]))) for a, b in right}
        score = deletion_counts(frozenset(left.intersection(related)))[1:]
        for i in range(3):
            hits[i] += score[i] >= value[i]
    return hits


def read_projections(record, geometry):
    arms = record["arms"]
    first = arms[0]
    free = replay.masks(first, geometry, 60)
    roles, sites, per_arm = {}, {}, []
    for name, core in geometry[record["row"]]:
        roles[name] = [first[name][p] for p in list(core)[:6]]
        sites[name] = sorted(p for p in free[name, 0] + free[name, 1] if first[name][p] in roles[name])
    for k, body_map in enumerate(arms):
        projections = []
        for name, body in body_map.items():
            assert len(sites[name]) == 12
            reached = set(sites[name])
            assert all(body[p] == first[name][p] for p in range(len(body)) if p not in reached)
            assert all(a != b for a, b in zip(body, body[1:]))
            order = [roles[name].index(body[p]) for p in sites[name]]
            assert Counter(order) == dict.fromkeys(range(6), 2)
            edges = chord_edges(order)
            assert all(pair in edges for pair in ((0, 1), (2, 3), (4, 5))[:k])
            projections.append(edges)
        per_arm.append(projections)
    return first, roles, sites, per_arm


def audit(log, results):
    geometry = replay.atlas_markdown()
    num = 0
    for summary in results:
        if "cap" in summary:
            continue
        record = next(log)
        assert record["block"] == summary["block"] and record["row"] == summary["row"]
        first, roles, sites, arms = read_projections(record, geometry)
        conditioned = []
        assert len(record["site_nulls"]) == 399
        for projected in record["site_nulls"]:
            graphs = []
            for name, order in zip(first, projected):
                assert Counter(order) == dict.fromkeys(range(6), 2)
                restored = list(first[name])
                for p, role in zip(sites[name], order):
                    restored[p] = roles[name][role]
                assert all(a != b for a, b in zip(restored, restored[1:]))
                graphs.append(chord_edges(order))
            conditioned.append(deletion_counts(graphs[0] & graphs[1])[1:])
        for (left, right), grade in zip(arms, summary["arms"]):
            value = deletion_counts(left & right)[1:]
            maps = permuted_tail(left, right, value)
            occupied = [400 - sum(draw[i] < value[i] for draw in conditioned) for i in range(3)]
            assert (value, maps, occupied) == (grade["scores"], grade["map_over_720"], grade["site_over_400"])
            known = [0 < score and max(p/720, q/400) <= .05
                     for score, p, q in zip(value, maps, occupied)]
            corrected = any(0 < score and max(p/720, q/400) <= .05/3
                            for score, p, q in zip(value, maps, occupied))
            assert grade["supplied_k"] == known and grade["unknown_k_flag"] == corrected
            num += 1
    assert next(log, None) is None
    return {"arm_replays": num, "exact_map_permutations": num*720, "site_draw_pairs": num // 4 * 399}


def main():
    tick, start = perf_counter(), w.utc()
    rows = w.atlas_rows(w.ATLAS.read_bytes())
    path = w.BULK / "matching_draws.jsonl.gz"
    with gzip.open(path, "wt", encoding="utf-8", compresslevel=3) as handle:
        result = sample(rows, handle)
    with gzip.open(path, "rt") as handle:
        replayed = audit(map(json.loads, handle), result)
    w.write_json(w.OUT / "matching.json", {
        "blocks": result, "independent_replay": replayed, "bulk_bytes": path.stat().st_size,
        "bulk_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "start_utc": start, "end_utc": w.utc(), "seconds": round(perf_counter()-tick, 6),
    })


if __name__ == "__main__":
    main()
