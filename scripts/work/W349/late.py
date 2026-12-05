"""Check whether choosing an overlay only on the late atlas changes W349."""

import argparse
import json
import math
import random
import time
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import replay
import screen
import sparse


OUT = screen.ROOT / "results/work/W349/late.json"


def organize(cells):
    groups = defaultdict(list)
    for ident, a, b in cells:
        groups[a[0], b[0]].append((ident, a, b))
    edges = list(sorted(groups))
    matches = [(i, j) for i, j in combinations(range(len(edges)), 2) if len(set(edges[i] + edges[j])) == 4]
    assert len(edges) == 6 and len(matches) == 3
    return edges, matches, groups


def maxima(matrix, matches, weights):
    totals = [sum(col) for col in zip(*matrix)]
    highest_total = max(totals)
    best_total = totals.index(highest_total)
    highest_balanced = -1
    best_setting = best_matching = None
    for k in range(len(totals)):
        for m, (i, j) in enumerate(matches):
            value = min(matrix[i][k] * weights[i], matrix[j][k] * weights[j])
            if value > highest_balanced:
                highest_balanced, best_setting, best_matching = value, k, m
    return [highest_total, best_total, highest_balanced, best_setting, best_matching]


def evaluate(bodies, edges, matches, groups, palette, collisions, bijections, detail):
    ids = {x: j for j, x in enumerate(palette)}
    rates_den = math.lcm(*(len(groups[e]) for e in edges))
    weights = [rates_den // len(groups[e]) for e in edges]
    counts = [screen.edge_counts(screen.labels_for(bodies, groups[edge]), ids) for edge in edges]

    def aggregate(renaming):
        gain = [screen.train(count, renaming, collisions) for count in counts]
        return maxima(gain, matches, weights), gain

    observed, matrix = aggregate(range(len(palette)))
    nulls = [aggregate(rename)[0] for rename in bijections]
    total_p = 1 + sum(row[0] >= observed[0] for row in nulls)
    balanced_p = 1 + sum(row[2] >= observed[2] for row in nulls)
    denominator = len(nulls) + 1
    result = {
        "nomination": observed,
        "balanced_rate_common_denominator": rates_den,
        "total_tail_numerator": total_p,
        "balanced_tail_numerator": balanced_p,
        "tail_denominator": denominator,
        "called": max(total_p, balanced_p) * 40 <= denominator and observed[2] > 0,
    }
    if detail:
        result.update(per_pair_scores=matrix, null_maxima=nulls)
    return result


def independent(primary, eye):
    bodies, _ = replay.physical()
    stages = replay.coordinates()
    edges, matches, groups = organize(stages[1])
    palette = sorted({v for row in bodies.values() for v in row[1:]})
    projections = [{v: tuple(sorted(row[v])) for v in palette} for row in replay.geometry(primary)]
    rng = random.Random(34907001)
    denom = eye["balanced_rate_common_denominator"]
    lists = []
    for which in edges:
        values = [(bodies[a][j], bodies[b][k]) for _, (a, j), (b, k) in groups[which]]
        lists.append([(a, b) for a, b in values if a != b])
    denoms = [len(groups[edge]) for edge in edges]
    assert denom == math.lcm(*denoms)
    total_max, balance_max = [], []
    for i in range(2000):
        rename = dict(zip(palette, rng.sample(palette, len(palette)))) if i else {v: v for v in palette}
        remapped = [[(rename[a], rename[b]) for a, b in pairs] for pairs in lists]
        by_setting = [[sum(m[a] == m[b] for a, b in pairs) for pairs in remapped] for m in projections]
        total_score = max((sum(row), -s) for s, row in enumerate(by_setting))
        balance_score = max(
            (min(Fraction(row[a], denoms[a]), Fraction(row[b], denoms[b])), -s, -p)
            for s, row in enumerate(by_setting) for p, (a, b) in enumerate(matches)
        )
        counts = [total_score[0], -total_score[1], int(balance_score[0] * denom), -balance_score[1], -balance_score[2]]
        if i:
            assert counts == eye["null_maxima"][i - 1]
        else:
            assert counts == eye["nomination"]
            assert [list(col) for col in zip(*by_setting)] == eye["per_pair_scores"]
        total_max.append(counts[0])
        balance_max.append(counts[2])
    assert sum(x >= total_max[0] for x in total_max) == eye["total_tail_numerator"]
    assert sum(x >= balance_max[0] for x in balance_max) == eye["balanced_tail_numerator"]
    return len(total_max) - 1


def run(utc):
    start = time.perf_counter()
    primary = json.loads(screen.OUTPUT.read_text(encoding="utf-8"))
    bodies = screen.read_bodies()
    (_, holdout), _ = screen.get_cells(screen.read_windows(), bodies)
    edges, matches, groups = organize(holdout)
    palette = primary["palette"]
    mapping = [[r[v] for v in palette] for r in screen.project_table()]
    collisions = screen.collision_index(mapping)
    bijections = screen.relabelings(palette, 1999, 34907001)
    eye = evaluate(bodies, edges, matches, groups, palette, collisions, bijections, True)
    assert eye["nomination"][0] == max(primary["eye"]["holdout_gains"])
    audited_nulls = independent(primary, eye)
    sparse_results = json.loads(sparse.OUT.read_text(encoding="utf-8"))
    assert screen.sha(sparse.PACKETS) == sparse_results["regenerable_sparse_packet_sha256"]
    packets = json.loads(sparse.PACKETS.read_text(encoding="utf-8"))
    controls = []
    for dose in ([2, 3], [8, 12]):
        scores = []
        for case in packets:
            if case["dose"] == dose:
                scores.append({"index": case["index"], **{
                    arm: evaluate(wire, edges, matches, groups, palette, collisions, bijections[:399], False)
                    for arm, wire in case["packets"].items()
                }})
        positives = sum(s["positive"]["called"] for s in scores)
        wrongs = sum(s["wrong"]["called"] for s in scores)
        controls.append({
            "dose": dose, "count": len(scores), "positives": positives, "false_calls": wrongs,
            "qualified": len(scores) == 32 and positives >= 26 and wrongs <= 4, "scores": scores,
        })
    top = {
        "utc_before_run": utc,
        "holdout_body_pair_sizes": {"/".join(e): len(groups[e]) for e in edges},
        "matchings": [[edges[i], edges[j]] for i, j in matches],
        "independent_eye_nulls_checked": audited_nulls,
        "eye": eye,
        "controls": controls,
        "source_hashes": {str(file.relative_to(screen.ROOT)): screen.sha(file)
                          for file in (Path(__file__), screen.OUTPUT, sparse.OUT, screen.ATLAS_NOTE,
                                       screen.TRIGRAMS, screen.MESSAGES)},
        "elapsed_seconds": time.perf_counter() - start,
    }
    OUT.write_text(json.dumps(top, separators=(",", ":")) + "\n", encoding="utf-8")
    print({k: v for k, v in eye.items() if k not in ("per_pair_scores", "null_maxima")})
    print({k: v for k, v in top.items() if k not in ("eye", "controls", "source_hashes")})
    for row in controls:
        print({k: v for k, v in row.items() if k != "scores"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    run(parser.parse_args().utc)
