"""Reconstruct physical W428 edges and independently replay all decisions."""

import argparse
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from math import comb, factorial

import screen
from work.W349.replay import physical


def recover_graph():
    """Use the archived rendering, explicit coordinates and its checked CSV rows."""
    raw, physical_eyes = physical()
    palette = sorted({value for wire in raw.values() for value in wire[1:]})
    raw_index = {value: i for i, value in enumerate(palette)}
    raw_edges = (defaultdict(list), defaultdict(list))
    windows = []
    atlas = json.loads(screen.ATLAS.read_bytes())["rows"]
    for row in atlas:
        src, dst = row["bodies"]
        split = None
        if {src, dst} <= {"E1", "W1", "E2", "W2", "E3", "W3"}:
            split = 0
        if {src, dst} <= {"E4", "W4", "E5"}:
            split = 1
        (lo, hi), (target_lo, target_hi) = row["coordinates"]
        literal = 0
        all_pairs = set()
        for i, j in zip(range(lo + 1, hi + 1), range(target_lo + 1, target_hi + 1)):
            a, b = raw[src][i], raw[dst][j]
            all_pairs.add((a, b))
            if a == b:
                literal += 1
            elif split is not None:
                raw_edges[split][a, b].append([row["id"], i-1, j-1])
        assert all_pairs == {tuple(edge) for edge in row["forward_map"]}
        assert literal == row["literal_equalities"]
        windows.append({
            "row": row["id"], "group": split, "panels": [src, dst], "all_cells": hi - lo,
            "literal_cells": literal, "distinct_nonliteral_in_row": sum(a != b for a, b in all_pairs),
        })
    graph = tuple(tuple((raw_index[a], raw_index[b]) for a, b in sorted(group)) for group in raw_edges)
    witnesses = [
        [{"pair": list(edge), "witnesses": group[edge]} for edge in sorted(group)] for group in raw_edges
    ]
    tags = [tuple(map(int, f"{value // 25}{value // 5 % 5}{value % 5}")) for value in palette]
    return palette, graph, witnesses, windows, tags, physical_eyes, sum(map(len, raw.values()))


def comb_moments(sizes):
    n = sum(sizes)
    edges = Fraction(sum(comb(a, 2) for a in sizes), comb(n, 2))
    wedges = Fraction(sum(comb(a, 3) for a in sizes), comb(n, 3))
    disjoint = Fraction(
        3*sum(comb(a, 4) for a in sizes) +
        sum(comb(a, 2) * comb(b, 2) for a, b in combinations(sizes, 2)),
        3*comb(n, 4),
    )
    return edges, (disjoint, wedges, edges)


def verify_moments(graph, tags, report):
    weights = [Counter(frozenset(edge) for edge in edges) for edges in graph]
    degrees = [Counter(x for edge in edges for x in edge) for edges in graph]
    bins = []
    for edges, edge_weights, deg in zip(graph, weights, degrees):
        parallel = sum(comb(w, 2) for w in edge_weights.values())
        wedge = sum(comb(d, 2) for d in deg.values()) - 2*parallel
        bins.append([comb(len(edges), 2) - wedge - parallel, wedge, parallel])
    parallel = sum(w * weights[1][e] for e, w in weights[0].items())
    wedge = sum(d * degrees[1][x] for x, d in degrees[0].items()) - 2*parallel
    bins.append([len(graph[0])*len(graph[1]) - wedge - parallel, wedge, parallel])
    assert bins == report["overlap_types_0_1_2"]

    sizes = [tuple(role.count(i) for i in range(5)) for role in zip(*tags)]
    assert [list(x) for x in sizes] == report["class_sizes"]
    for sizes_role, m in zip(sizes, report["moments"]):
        q, joint = comb_moments(sizes_role)
        assert Fraction(m["off_diagonal_rate"]) == q
        assert tuple(map(Fraction, m["joint_probability_by_overlap"])) == joint
        cov = tuple(j - q**2 for j in joint)
        assert tuple(map(Fraction, m["edge_covariance_by_overlap"])) == cov
        assert Fraction(m["cross_count_covariance"]) == sum(b*c for b, c in zip(bins[2], cov))
        for i, edges in enumerate(graph):
            size = len(edges)
            assert Fraction(m["count_means"][i]) == size*q
            second = size*q + 2*sum(b*j for b, j in zip(bins[i], joint))
            assert Fraction(m["count_variances"][i]) == second - (size*q)**2
    return sizes


def unique_reorder(values):
    counts = Counter(values)
    keys = list(counts)
    prefix = []

    def next_value():
        if len(prefix) == len(values):
            yield tuple(prefix)
            return
        for key in keys:
            if counts[key]:
                counts[key] -= 1
                prefix.append(key)
                yield from next_value()
                prefix.pop()
                counts[key] += 1

    yield from next_value()


def occupancy_profiles(total, maximum):
    if total == 0:
        yield ()
    for first in range(1, min(total, maximum) + 1):
        for rest in occupancy_profiles(total - first, first):
            yield (first, *rest)


def check_small():
    profiles = 0
    assignments = 0
    labelled = 0
    for n in range(4, 8):
        for sizes in occupancy_profiles(n, n):
            tags = tuple(j for j, a in enumerate(sizes) for _ in range(a))
            all_unique = set(unique_reorder(tags))
            weights = Counter(permutations(tags))
            mult = 1
            for a in sizes:
                mult *= factorial(a)
            assert all_unique == set(weights)
            assert set(weights.values()) == {mult}
            profiles += 1
            assignments += len(all_unique)
            labelled += factorial(n)
            q, joint = comb_moments(sizes)
            assert (q, joint) == screen.moments(sizes)
            one = sum(a == b for a, b, _, *_ in all_unique)
            two_overlap = sum(a == b == c for a, b, c, *_ in all_unique)
            disjoint = sum(a == b and c == d for a, b, c, d, *_ in all_unique)
            two_reversed = sum((a == b) and (b == a) for a, b, *_ in all_unique)
            assert Fraction(one, len(all_unique)) == q
            assert tuple(Fraction(v, len(all_unique)) for v in (disjoint, two_overlap, two_reversed)) == joint
    graph = (((0, 1), (0, 2), (1, 0), (3, 5)), ((0, 3), (2, 4), (3, 1), (0, 1), (1, 5)))
    tags = ((0, 1, 2), (0, 1, 2), (1, 1, 0), (1, 0, 0), (2, 0, 2), (2, 2, 0))
    roles = tuple(zip(*tags))
    packed = screen.score_table(roles, 3)
    direct = prepare_adj(graph, len(tags))
    unique = Counter()
    for assignment in unique_reorder(tags):
        trial = count_agreements(direct, assignment)
        role = min(range(3), key=lambda i: (-trial[0][i], i))
        unique[role, trial[1][role]] += 1
    full = Counter()
    for assignment in permutations(range(len(tags))):
        trial = screen.scores(graph, assignment, packed, 3)
        role = screen.selection(trial[0])
        full[role, trial[1][role]] += 1
    assert {k: 2*v for k, v in unique.items()} == full
    return {
        "profiles": profiles, "distinct_assignments": assignments, "labelled_permutations": labelled,
        "joint_tag_unique": sum(unique.values()), "joint_tag_labelled": sum(full.values()),
        "joint_tag_selected_score_histogram": [[r, score, n] for (r, score), n in sorted(unique.items())],
    }


def prepare_adj(graph, n):
    result = []
    for edges in graph:
        out = [0] * n
        for x, y in edges:
            out[x] |= 1 << y
        result.append(tuple((i, mask) for i, mask in enumerate(out) if mask))
    return result


def count_agreements(adjacency, tags):
    early, late = [], []
    for role in zip(*tags):
        members = [0] * 5
        for i, c in enumerate(role):
            members[c] |= 1 << i
        early.append(sum(bin(mask & members[role[x]]).count("1") for x, mask in adjacency[0]))
        late.append(sum(bin(mask & members[role[x]]).count("1") for x, mask in adjacency[1]))
    return early, late


def verify_screen(graph, tags, sizes, seed, receipt):
    direct = prepare_adj(graph, len(tags))
    obs = count_agreements(direct, tags)
    assert list(obs) == receipt["counts"]
    best = min(range(3), key=lambda r: (-obs[0][r], r))
    assert best == receipt["selected"]
    bound = comb_moments(sizes[best])[0]
    excess = [Fraction(obs[g][best], len(graph[g])) - bound for g in range(2)]
    assert list(map(str, excess)) == receipt["selected_excess"]

    rand = random.Random(seed)
    universe = tuple(tags)
    count = receipt["tail_denominator"] - 1
    digest = hashlib.sha256()
    null = [Counter() for _ in range(3)]
    for _ in range(count):
        a, b = count_agreements(direct, rand.sample(universe, len(universe)))
        role = min(range(3), key=lambda r: (-a[r], r))
        null[role][b[role]] += 1
        digest.update(("%d,%d,%d,%d,%d,%d\n" % tuple(a+b)).encode())
    assert digest.hexdigest() == receipt["all_draw_score_sha256"]
    assert [{str(key): n for key, n in cells.items()} for cells in null] == receipt["null_selected_late_histogram"]
    at_least = 1 + sum(n for cells in null for value, n in cells.items() if value >= obs[1][best])
    assert at_least == receipt["tail_numerator"]
    called = min(map(len, graph)) >= 8 and min(excess) > 0 and Fraction(at_least, count + 1) <= Fraction(1, 20)
    assert called == receipt["called"]
    return called, count


def verify_positive(plant, graph, tags):
    """Check that the foreground is a legal, graph-preserving class transport."""
    role = plant["plant_role"]
    pos, null = plant["positive_naming"], plant["null_naming"]
    for naming in (pos, null):
        assert sorted(naming) == list(range(len(tags)))
    locked = set()
    for g, included in enumerate(plant["locked"]):
        for a, b in included:
            assert (a, b) in graph[g]
            assert tags[pos[a]][role] == tags[pos[b]][role]
            assert frozenset((a, b)) not in locked
            locked.add(frozenset((a, b)))
    return len(locked)


def run(utc):
    start = time.perf_counter()
    palette, graph, witnesses, windows, tags, eyes, trigrams = recover_graph()
    primary = json.loads((screen.RESULTS / "eye.json").read_bytes())
    preflight = json.loads((screen.RESULTS / "preflight.json").read_bytes())
    assert primary["palette"] == preflight["palette"] == palette
    assert primary["windows"] == windows
    assert primary["edge_witnesses"] == witnesses
    assert primary["graph_edges"] == preflight["graph_edges"] == list(map(len, graph))
    for group, certificate in zip(witnesses, primary["disjoint_label_witnesses"]):
        allowed = {tuple(row["pair"]) for row in group}
        assert all(tuple(edge) in allowed for edge in certificate)
        assert len({v for edge in certificate for v in edge}) == 2*len(certificate)

    tiny = check_small()
    sizes = verify_moments(graph, tags, primary)
    assert verify_moments(graph, tags, preflight) == sizes
    called, evaluated = verify_screen(graph, tags, sizes, 42801001, primary["eye"])
    positives = nulls = locked_edges = 0
    for i, plant in enumerate(preflight["controls"]):
        assert plant["index"] == i and plant["plant_role"] == i % 3
        locked_edges += verify_positive(plant, graph, tags)
        for arm, seed in (("positive", 42803000), ("null", 42804000)):
            name = plant[arm + "_naming"]
            control_graph = tuple(tuple((name[a], name[b]) for a, b in group) for group in graph)
            arm_call, count = verify_screen(control_graph, tags, sizes, seed + i, plant[arm])
            evaluated += count
            if arm == "positive":
                positives += arm_call
            else:
                nulls += arm_call
    assert positives == preflight["positive_calls"]
    assert nulls == preflight["null_calls"]
    assert (positives >= 24 and nulls <= 2) == primary["preflight_qualified"]
    screen.write_receipt("replay", {
        "utc_start": utc, "physical_eyes": eyes, "physical_trigrams": trigrams, "matched_windows": len(windows),
        "replayed_randomization_draws": evaluated, "locked_plant_edges_verified": locked_edges,
        "tiny": tiny, "eye_called": called, "positive_calls": positives, "null_calls": nulls,
    }, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    run(parser.parse_args().utc)
