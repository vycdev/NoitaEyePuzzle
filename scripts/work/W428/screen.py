"""Frozen W428 graph, synthetic preflight, and three-role holdout screen."""

import argparse
import csv
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
MESSAGES = ROOT / "data/derived/messages.json"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
RESULTS = ROOT / "results/work/W428"
GROUPS = (("E1", "W1", "E2", "W2", "E3", "W3"), ("E4", "W4", "E5"))
DRAWS = 9999
EYE_SEED = 42801001
CASES = 32

sys.path.insert(0, str(ROOT / "scripts"))
from corpus import triangles


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_receipt(name, report, start):
    report["elapsed_seconds"] = time.perf_counter() - start
    path = RESULTS / (name + ".json")
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{path.name}: {report['elapsed_seconds']:.3f}s", flush=True)


def digraph():
    """Rebuild the panel bodies, then retain all witnesses for each directed pair."""
    packet = json.loads(MESSAGES.read_text(encoding="utf-8"))
    rows = defaultdict(list)
    with TRIGRAMS.open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            assert int(record["index"]) == len(rows[record["message"]])
            rows[record["message"]].append(record)
    bodies = {}
    for name, message in packet["messages"].items():
        physical = triangles(message["rows"])
        assert physical == message["trigrams"]
        assert [t["value"] for t in physical] == message["values"]
        assert len(rows[name]) == len(physical)
        for record, cell in zip(rows[name], physical):
            assert record["digits_base5"] == "".join(map(str, cell["digits"]))
            assert int(record["value"]) == cell["value"]
            assert int(record["row_pair"]) == cell["row_pair"]
            assert record["type"] == cell["type"]
        bodies[name[0].upper() + name[-1]] = message["values"][1:]

    palette = sorted({x for body in bodies.values() for x in body})
    index = {x: i for i, x in enumerate(palette)}
    by_group = [defaultdict(list), defaultdict(list)]
    windows = []
    for row in json.loads(ATLAS.read_text(encoding="utf-8"))["rows"]:
        a, b = row["bodies"]
        (i, end_a), (j, end_b) = row["coordinates"]
        assert end_a - i == end_b - j == row["length"]
        assert j - i == row["offset"]
        wire_a, wire_b = bodies[a][i:end_a], bodies[b][j:end_b]
        assert len(wire_a) == len(wire_b) == row["length"]
        local_edges = list(zip(wire_a, wire_b))
        assert sorted(set(local_edges)) == [tuple(edge) for edge in row["forward_map"]]
        group = next((k for k, members in enumerate(GROUPS) if a in members and b in members), None)
        literal = sum(x == y for x, y in local_edges)
        assert literal == row["literal_equalities"]
        windows.append({
            "row": row["id"], "group": group, "panels": [a, b], "all_cells": len(local_edges),
            "literal_cells": literal, "distinct_nonliteral_in_row": len({(x, y) for x, y in local_edges if x != y}),
        })
        if group is None:
            continue
        for offset, (x, y) in enumerate(local_edges):
            if x != y:
                by_group[group][index[x], index[y]].append([row["id"], i + offset, j + offset])
    graph = tuple(tuple(sorted(witness)) for witness in by_group)
    return palette, graph, by_group, windows


def digits(value):
    return value // 25, value // 5 % 5, value % 5


def falling(x, k):
    value = 1
    for i in range(k):
        value *= x - i
    return value


def moments(sizes):
    n = sum(sizes)
    pair = sum(falling(a, 2) for a in sizes)
    q = Fraction(pair, falling(n, 2))
    one_shared = Fraction(sum(falling(a, 3) for a in sizes), falling(n, 3))
    disjoint = Fraction(
        sum(falling(a, 4) for a in sizes) +
        sum(falling(a, 2) * falling(b, 2) for i, a in enumerate(sizes) for j, b in enumerate(sizes) if i != j),
        falling(n, 4),
    )
    return q, (disjoint, one_shared, q)


def overlap_types(edges, other_edges=None):
    if other_edges is None:
        pairs = combinations(edges, 2)
    else:
        pairs = product(edges, other_edges)
    overlap = Counter(len(set(e).intersection(f)) for e, f in pairs)
    return [overlap[k] for k in range(3)]


def graph_moments(graph, priors):
    early, late = graph
    bins = [overlap_types(early), overlap_types(late), overlap_types(early, late)]
    summary = []
    for q, joint in priors:
        cov = [value - q*q for value in joint]
        means = [q * len(edges) for edges in graph]
        sums = [sum(n * c for n, c in zip(types, cov)) for types in bins]
        variances = [joint[2] * (1-q) * len(edges) + 2 * total for edges, total in zip(graph, sums[:2])]
        summary.append({
            "off_diagonal_rate": str(q), "joint_probability_by_overlap": list(map(str, joint)),
            "edge_covariance_by_overlap": list(map(str, cov)),
            "count_means": list(map(str, means)), "count_variances": list(map(str, variances)),
            "cross_count_covariance": str(sums[2]),
        })
    return bins, summary


def partition_sizes(roles):
    return [tuple(roles[j].count(i) for i in range(5)) for j in range(3)]


def score_table(roles, shift):
    return [
        [sum((1 << (j*shift)) for j, role in enumerate(roles) if role[x] == role[y])
         for y in range(len(roles[0]))]
        for x in range(len(roles[0]))
    ]


def scores(graph, naming, table, shift):
    mask = (1 << shift) - 1
    result = []
    for edges in graph:
        packed = sum(table[naming[x]][naming[y]] for x, y in edges)
        result.append(tuple((packed >> (j*shift)) & mask for j in range(3)))
    return result


def selection(training):
    return training.index(max(training))


def draws(n, seed, count, blocks=None):
    rng = random.Random(seed)
    universe = tuple(range(n))
    if blocks is None:
        for _ in range(count):
            yield rng.sample(universe, n)
    else:
        assert sorted(v for block in blocks for v in block) == list(universe)
        for _ in range(count):
            naming = list(universe)
            for block in blocks:
                for x, y in zip(block, rng.sample(block, len(block))):
                    naming[x] = y
            yield naming


def call_rule(observed, floor, priors, exceedance, count):
    selected = selection(observed[0])
    q = priors[selected][0]
    excess = [Fraction(obs[selected], size) - q if size else None for obs, size in zip(observed, floor)]
    return excess, min(floor) >= 8 and all(x > 0 for x in excess) and 20 * (1 + exceedance) <= count + 1


def evaluate(graph, roles, priors, seed, count=DRAWS, blocks=None):
    n = len(roles[0])
    floor = list(map(len, graph))
    shift = max(1, max(floor).bit_length())
    table = score_table(roles, shift)
    observed = scores(graph, range(n), table, shift)
    selected = selection(observed[0])
    late = observed[1][selected]
    distribution = [Counter() for _ in range(3)]
    digest = hashlib.sha256()
    for permutation in draws(n, seed, count, blocks):
        trial = scores(graph, permutation, table, shift)
        role = selection(trial[0])
        distribution[role][trial[1][role]] += 1
        digest.update((",".join(str(x) for half in trial for x in half) + "\n").encode())
    hits = sum(freq for hist in distribution for value, freq in hist.items() if value >= late)
    excess, called = call_rule(observed, floor, priors, hits, count)
    return {
        "counts": observed, "selected": selected, "selected_excess": [str(x) for x in excess],
        "tail_numerator": 1 + hits, "tail_denominator": count + 1, "called": called,
        "null_selected_late_histogram": [dict(h) for h in distribution], "all_draw_score_sha256": digest.hexdigest(),
    }


def transport(graph, classes, rng):
    n = len(classes)
    class_labels = [[v for v, c in enumerate(classes) if c == i] for i in range(5)]
    free = set(range(n))
    locked = [[], []]
    blocks = []
    positive = [-1] * n
    for kind in rng.sample(range(5), 5):
        block = []
        current = set()
        for _ in class_labels[kind]:
            frontier = [
                [(x, y) for x, y in edges if (x in current and y in free) or (y in current and x in free)]
                for edges in graph
            ]
            preferred = 0 if len(locked[0])*len(graph[1]) <= len(locked[1])*len(graph[0]) else 1
            if not frontier[preferred]:
                preferred = 1 - preferred
            if frontier[preferred]:
                edge = rng.choice(frontier[preferred])
                vertex = next(v for v in edge if v in free)
                locked[preferred].append(edge)
            else:
                vertex = rng.choice(sorted(free))
            block.append(vertex)
            current.add(vertex)
            free.remove(vertex)
        blocks.extend(block)
        for vertex, label in zip(block, rng.sample(class_labels[kind], len(block))):
            positive[vertex] = label
    null = dict(zip(blocks, rng.sample(range(n), n)))
    return positive, [null[x] for x in range(n)], locked


def rename_graph(graph, naming):
    assert sorted(naming) == list(range(len(naming)))
    return tuple(tuple(sorted((naming[x], naming[y]) for x, y in edges)) for edges in graph)


def disjoint_witness(edges):
    used = set()
    witness = []
    for x, y in edges:
        if x not in used and y not in used:
            witness.append((x, y))
            used.update((x, y))
    return witness


def run(stage, utc):
    start = time.perf_counter()
    palette, graph, by_group, windows = digraph()
    roles = tuple(zip(*(digits(x) for x in palette)))
    sizes = partition_sizes(roles)
    priors = [moments(size) for size in sizes]
    bins, m = graph_moments(graph, priors)
    report = {
        "utc_start": utc, "python": sys.version.split()[0], "palette": palette, "class_sizes": sizes,
        "graph_edges": list(map(len, graph)), "overlap_types_0_1_2": bins, "moments": m,
        "sources": {str(p.relative_to(ROOT)): sha(p) for p in (ATLAS, MESSAGES, TRIGRAMS, Path(__file__))},
    }
    if stage == "preflight":
        controls = []
        for i in range(CASES):
            role = i % 3
            positive, null, locked = transport(graph, roles[role], random.Random(42802000 + i))
            assert all(roles[role][positive[x]] == roles[role][positive[y]] for edges in locked for x, y in edges)
            arms = [
                evaluate(rename_graph(graph, naming), roles, priors, seed + i)
                for naming, seed in ((positive, 42803000), (null, 42804000))
            ]
            controls.append({
                "index": i, "plant_role": role, "positive_naming": positive, "null_naming": null,
                "locked": locked, "positive": arms[0], "null": arms[1],
            })
        pos = sum(row["positive"]["called"] for row in controls)
        null = sum(row["null"]["called"] for row in controls)
        report.update({"controls": controls, "positive_calls": pos, "null_calls": null, "qualified": pos >= 24 and null <= 2})
        print(f"Preflight calls: positive {pos}/{CASES}, null {null}/{CASES}", flush=True)
    else:
        preflight = RESULTS / "preflight.json"
        report["preflight_sha256"] = sha(preflight)
        report["preflight_qualified"] = json.loads(preflight.read_bytes())["qualified"]
        report["eye"] = evaluate(graph, roles, priors, EYE_SEED)
        report["windows"] = windows
        report["edge_witnesses"] = [
            [{"pair": [palette[x], palette[y]], "witnesses": d[x, y]} for x, y in edges]
            for d, edges in zip(by_group, graph)
        ]
        report["disjoint_label_witnesses"] = [
            [(palette[x], palette[y]) for x, y in disjoint_witness(edges)] for edges in graph
        ]
        eye = report["eye"]
        print(f"Eye edges {report['graph_edges']}, counts {eye['counts']}, role {eye['selected']+1}, "
              f"tail {eye['tail_numerator']}/{eye['tail_denominator']}, call {eye['called']}", flush=True)
    write_receipt(stage, report, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("preflight", "eye"))
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    args = parser.parse_args()
    run(args.stage, args.utc)
