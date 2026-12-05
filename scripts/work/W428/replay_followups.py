"""Independent native-geometry, stratification, planting and score replay."""

import argparse
import hashlib
import json
import random
import time
from collections import Counter, defaultdict, deque
from fractions import Fraction
from itertools import permutations, product

import replay
import screen


def joint_degree_bands(graph, n):
    bands = defaultdict(list)
    for vertex in range(n):
        incidences = [sum(vertex in edge for edge in group) for group in graph]
        key = tuple((degree > 0) + (degree > 2) for degree in incidences)
        bands[key].append(vertex)
    return [{"band": list(key), "vertices": bands[key]} for key in sorted(bands)]


def explicit_conditional_means(graph, tags, blocks):
    slots = [next(i for i, block in enumerate(blocks) if v in block) for v in range(len(tags))]
    expected = []
    for edges in graph:
        block_pair_counts = Counter((slots[x], slots[y]) for x, y in edges)
        sums = [Fraction(0) for _ in range(3)]
        for (i, j), weight in block_pair_counts.items():
            outcomes = permutations(blocks[i], 2) if i == j else product(blocks[i], blocks[j])
            hits = [0] * 3
            total = 0
            for x, y in outcomes:
                total += 1
                for role, (a, b) in enumerate(zip(tags[x], tags[y])):
                    hits[role] += a == b
            for role, n in enumerate(hits):
                sums[role] += weight*Fraction(n, total)
        expected.append(sums)
    return expected


def build_comparator(moments, graph):
    """Group scores by sign first, then compare squared magnitudes."""
    def value(k, role, group):
        mean = Fraction(moments[role]["count_means"][group])
        var = Fraction(moments[role]["count_variances"][group])
        difference = Fraction(k) - mean
        sign = (difference > 0) - (difference < 0)
        return sign, sign*(difference ** 2 / var)

    return [
        [[value(k, r, g) for k in range(len(edges)+1)] for r in range(3)]
        for g, edges in enumerate(graph)
    ]


def selections(counts, compare):
    early, late = counts
    raw = max(range(3), key=early.__getitem__)
    pair = [min(compare[0][r][early[r]], compare[1][r][late[r]]) for r in range(3)]
    strongest = max(range(3), key=pair.__getitem__)
    return raw, late[raw], strongest, pair[strongest]


def assignment_stream(tags, seed, count, blocks):
    chooser = random.Random(seed)
    if blocks is None:
        for _ in range(count):
            yield chooser.sample(tags, len(tags))
    else:
        for _ in range(count):
            mapped = dict(
                (slot, tags[drawn])
                for positions in blocks
                for slot, drawn in zip(positions, chooser.sample(positions, len(positions)))
            )
            yield [mapped[i] for i in range(len(tags))]


def replay_eval(graph, tags, sample, compare, moments, seed, count, blocks=None):
    adj = replay.prepare_adj(graph, len(tags))
    assert seed == sample["seed"] and count == sample["draws"]
    observed = replay.count_agreements(adj, tags)
    assert list(observed) == sample["counts"]
    role, raw, b_role, b_score = selections(observed, compare)
    assert role == sample["raw"]["selected"] and b_role == sample["balanced"]["selected"]
    assert b_score[1] == Fraction(sample["balanced"]["signed_squared_min_z"])
    tail_raw = tail_bal = 1
    counts_raw = Counter()
    counts_bal = Counter()
    digest = hashlib.sha256()
    for assignment in assignment_stream(tags, seed, count, blocks):
        trial = replay.count_agreements(adj, assignment)
        r, s, b, t = selections(trial, compare)
        tail_raw += s >= raw
        tail_bal += t >= b_score
        counts_raw[r] += 1
        counts_bal[b] += 1
        digest.update(("%d,%d,%d,%d,%d,%d\n" % tuple(trial[0]+trial[1])).encode())
    assert digest.hexdigest() == sample["all_draw_score_sha256"]
    assert tail_raw == sample["raw"]["tail_numerator"]
    assert tail_bal == sample["balanced"]["tail_numerator"]
    assert [counts_raw[i] for i in range(3)] == sample["raw"]["role_frequencies"]
    assert [counts_bal[i] for i in range(3)] == sample["balanced"]["role_frequencies"]
    exp = Fraction(moments[role]["off_diagonal_rate"])
    excess = [Fraction(observed[g][role], len(edges))-exp for g, edges in enumerate(graph)]
    assert list(map(str, excess)) == sample["raw"]["excess"]
    assert (all(x > 0 for x in excess) and Fraction(tail_raw, count+1) <= Fraction(1, 20)) == sample["raw"]["called"]
    assert (b_score[0] > 0 and Fraction(tail_bal, count+1) <= Fraction(1, 20)) == sample["balanced"]["called"]
    return count


def regenerate(graph, tags, role, dose, seed):
    rand = random.Random(seed)
    queues = []
    for edges in graph:
        order = list(edges)
        rand.shuffle(order)
        queues.append(deque(order))

    locked = [[], []]
    unbound = set(range(len(tags)))
    pairs = []
    for g in [0, 1] * dose:
        queue = queues[g]
        while queue and not set(queue[0]).issubset(unbound):
            queue.popleft()
        if not queue:
            return locked, None, None
        edge = queue.popleft()
        locked[g].append(list(edge))
        pairs.append(edge)
        unbound.difference_update(edge)

    choices = defaultdict(list)
    for i, tag in enumerate(tags):
        choices[tag[role]].append(i)
    p = {}
    for a, b in pairs:
        eligible = sorted((x, y) for vertices in choices.values() for x, y in permutations(vertices, 2) if x < y)
        if not eligible:
            return locked, None, None
        left, right = rand.choice(eligible)
        choices[tags[left][role]].remove(left)
        choices[tags[right][role]].remove(right)
        p[a], p[b] = (right, left) if rand.randrange(2) else (left, right)
    unbound = sorted(unbound)
    remaining = sorted(i for group in choices.values() for i in group)
    p.update(zip(unbound, rand.sample(remaining, len(remaining))))
    block_order = [x for e in pairs for x in e] + unbound
    null = dict(zip(block_order, rand.sample(range(len(tags)), len(tags))))
    return locked, [p[i] for i in range(len(tags))], [null[i] for i in range(len(tags))]


def run(stage, utc):
    start = time.perf_counter()
    _, graph, _, _, tags, _, _ = replay.recover_graph()
    primary = json.loads((screen.RESULTS / "eye.json").read_bytes())
    moments = primary["moments"]
    replay.verify_moments(graph, tags, primary)
    compare = build_comparator(moments, graph)
    source = screen.RESULTS / (stage + ".json")
    report = json.loads(source.read_bytes())
    draws = 0
    cases = 0
    if stage == "degree":
        independent = joint_degree_bands(graph, len(tags))
        assert independent == report["blocks"]
        blocks = [b["vertices"] for b in independent]
        means = explicit_conditional_means(graph, tags, blocks)
        assert [list(map(str, row)) for row in means] == report["conditional_means"]
        for arm, seed, strata in (("uniform", 42805001, None), ("stratified", 42805002, blocks)):
            draws += replay_eval(graph, tags, report[arm], compare, moments, seed, 9999, strata)
        chosen = report["uniform"]["balanced"]["selected"]
        conditional = [report["uniform"]["counts"][g][chosen] - means[g][chosen] for g in range(2)]
        assert list(map(str, conditional)) == report["conditional_excess_selected_count"]
        assert report["called"] == (all(v > 0 for v in conditional) and
                                    all(report[a]["balanced"]["called"] for a in ("uniform", "stratified")))
    else:
        for d, group in enumerate(report["doses"]):
            dose = group["dose_per_group"]
            assert dose == (4, 8, 12, 16)[d]
            tallies = Counter()
            for i, case in enumerate(group["cases"]):
                assert i == case["index"] and i % 3 == case["plant_role"]
                seed = 42810000 + 100*d + i
                assert seed == case["generator_seed"]
                locked, p, n = regenerate(graph, tags, i % 3, dose, seed)
                assert locked == case["locked"]
                cases += 1
                if p is None:
                    assert "positive" not in case
                    continue
                tallies["eligible"] += 1
                for arm, mapping, seed in (("positive", p, 42811000), ("null", n, 42812000)):
                    assert mapping == case[arm+"_naming"]
                    edges = tuple(tuple((mapping[x], mapping[y]) for x, y in group_edges) for group_edges in graph)
                    draws += replay_eval(edges, tags, case[arm], compare, moments, seed + 100*d + i, 1999)
                    for method in ("raw", "balanced"):
                        tallies[method, arm] += case[arm][method]["called"]
                        if arm == "positive":
                            tallies[method, "correct"] += case[arm][method]["selected"] == i % 3
            for method, stats in group["stats"].items():
                assert stats["eligible"] == tallies["eligible"]
                assert stats["positive_calls"] == tallies[method, "positive"]
                assert stats["null_calls"] == tallies[method, "null"]
                assert stats["selected_plant_role"] == tallies[method, "correct"]
                assert stats["qualified"] == (tallies["eligible"] == 32 and
                                               tallies[method, "positive"] >= 24 and tallies[method, "null"] <= 2)
            print(f"Replayed dose {dose} and tallied {tallies['eligible']} eligible twins.", flush=True)
    screen.write_receipt("replay_" + stage, {
        "utc_start": utc, "checked_draws": draws, "regenerated_twin_cases": cases, "input_sha256": screen.sha(source),
    }, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("degree", "power"))
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    args = parser.parse_args()
    run(args.stage, args.utc)
