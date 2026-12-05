"""Exact shared-shuffle covariance and perfect-transport capacity certificates."""

import argparse
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from math import ceil, sqrt
from statistics import mean, stdev

import screen


def joint_probabilities(first, second):
    """Joint event counts for same edge, one common vertex, and disjoint edges."""
    n = len(first)
    counts_a, counts_b = Counter(first), Counter(second)
    cross = Counter(zip(first, second))
    two = sum(k*(k-1) for k in cross.values())
    one = sum(k*((counts_a[a]-1)*(counts_b[b]-1)-(k-1)) for (a, b), k in cross.items())
    pairs_a = sum(k*(k-1) for k in counts_a.values())
    pairs_b = sum(k*(k-1) for k in counts_b.values())
    zero_subtractive = pairs_a*pairs_b - 4*one - 2*two

    zero_sequential = 0
    for (a, b), ka in cross.items():
        for (c, d), kc in cross.items():
            if a != c:
                continue
            remaining = Counter(counts_b)
            remaining.subtract((b, d))
            zero_sequential += ka*(kc-((a, b) == (c, d))) * sum(k*(k-1) for k in remaining.values())
    assert zero_sequential == zero_subtractive
    return tuple(Fraction(count, screen.falling(n, 4-i)) for i, count in enumerate((zero_sequential, one, two)))


def covariance(graph, roles):
    priors = [Fraction(sum(k*(k-1) for k in Counter(role).values()), screen.falling(len(role), 2)) for role in roles]
    pair_cov = {
        (i, j): [p - priors[i]*priors[j] for p in joint_probabilities(r, s)]
        for i, r in enumerate(roles) for j, s in enumerate(roles)
    }
    within = []
    for edge_set in graph:
        a, b, c = screen.overlap_types(edge_set)
        within.append([2*a, 2*b, 2*c+len(edge_set)])
    across = screen.overlap_types(*graph)
    bins = ((within[0], across), (across, within[1]))
    means = [len(edges)*q for edges in graph for q in priors]
    matrix = [
        [sum(n*c for n, c in zip(bins[g][h], pair_cov[i, j])) for h in range(2) for j in range(3)]
        for g in range(2) for i in range(3)
    ]
    assert all(matrix[i][j] == matrix[j][i] for i in range(6) for j in range(6))
    return means, matrix, pair_cov


def small_joint_oracle():
    rng = random.Random(42815001)
    checked = 0
    assignments = 0
    for n in range(4, 8):
        for _ in range(12):
            tags = tuple(tuple(rng.randrange(3) for _ in range(3)) for _ in range(n))
            roles = tuple(zip(*tags))
            universe = list(permutations(range(n), 2))
            graph = tuple(tuple(rng.sample(universe, n+2)) for _ in range(2))
            mu, cov, _ = covariance(graph, roles)

            sums = [0] * 6
            cross = [[0] * 6 for _ in range(6)]
            trials = 0
            for names in permutations(tags):
                vec = tuple(sum(names[a][r] == names[b][r] for a, b in edges) for edges in graph for r in range(3))
                for i, x in enumerate(vec):
                    sums[i] += x
                    for j, y in enumerate(vec[i:], i):
                        cross[i][j] += x*y
                trials += 1
            assert mu == list(Fraction(v, trials) for v in sums)
            for i, row in enumerate(cross):
                assert all(Fraction(row[j], trials) - mu[i]*mu[j] == cov[i][j] for j in range(i, 6))
            assignments += trials
            checked += 1
    return checked, assignments


def components(edges, n):
    neighbors = [set() for _ in range(n)]
    for x, y in edges:
        neighbors[x].add(y)
        neighbors[y].add(x)
    visited = set()
    found = []
    for x in range(n):
        if x in visited:
            continue
        members = {x}
        todo = [x]
        visited.add(x)
        while todo:
            u = todo.pop()
            new = neighbors[u] - visited
            todo.extend(new)
            members.update(new)
            visited.update(new)
        found.append(tuple(sorted(members)))

    labels = list(range(n))
    for a, b in edges:
        x, y = labels[a], labels[b]
        if x != y:
            labels = [x if v == y else v for v in labels]
    independently = {tuple(i for i, w in enumerate(labels) if w == v) for v in set(labels)}
    assert independently == set(found)
    return found


def pack(sizes, capacities):
    orders = tuple(sorted(sizes, reverse=True))
    assert sum(orders) == sum(capacities)

    @lru_cache(maxsize=None)
    def visit(i, remaining):
        if i == len(orders) or orders[i] == 1:
            return True
        effect = orders[i]
        for j, capacity in enumerate(remaining):
            if capacity < effect:
                break
            if j and remaining[j-1] == capacity:
                continue
            updated = list(remaining)
            updated[j] -= effect
            if visit(i+1, tuple(sorted(updated, reverse=True))):
                return True
        return False

    return visit(0, tuple(sorted(capacities, reverse=True)))


def oracle_pack(sizes, capacities):
    n = len(sizes)
    full = (1 << n) - 1
    sums = [sum(x for i, x in enumerate(sizes) if mask >> i & 1) for mask in range(full+1)]
    reachable = {0}
    for size in capacities:
        fits = [mask for mask, w in enumerate(sums) if w == size]
        reachable = {old | new for old in reachable for new in fits if not (old & new)}
    return full in reachable


def small_packing_oracle():
    rng = random.Random(42815002)
    checked = 0
    feasible = 0
    for i in range(128):
        n = 4 + i % 7
        hidden = Counter(rng.randrange(5) for _ in range(n))
        edges = [(x, y) for x, y in combinations(range(n), 2) if rng.random() < 0.19]
        sizes = list(map(len, components(edges, n)))
        capacities = [hidden[r] for r in range(5)]
        expected = oracle_pack(sizes, capacities)
        assert expected == pack(sizes, capacities)
        feasible += expected
        checked += 1
    return checked, feasible


def transport_capacity(palette, graph, witnesses, windows, sizes):
    panel = {row["row"]: "/".join(row["panels"]) for row in windows}
    separate = defaultdict(set)
    for half, by_pair in zip(graph, witnesses):
        for x, y in half:
            for ident, _, _ in by_pair[x, y]:
                separate[panel[ident]].add((x, y))
    groups = {"early": graph[0], "late": graph[1], "joint": set().union(*graph), **dict(sorted(separate.items()))}
    results = {}
    n = len(palette)
    for label, half in groups.items():
        node_sets = components(half, n)
        counts = sorted((len(c) for c in node_sets), reverse=True)
        results[label] = {
            "directed_edges": len(half), "component_sizes": counts,
            "nontrivial_component_sizes": [c for c in counts if c>1],
            "perfect_transport_capacity_feasible": [pack(counts, cap) for cap in sizes],
            "directed_cut_lower_bounds": [sum(ceil(c/max(cap))-1 for c in counts) for cap in sizes],
        }
    return results


def monte_carlo(graph, roles, mu, cov, expected_digest):
    n = len(roles[0])
    shift = max(map(len, graph)).bit_length()
    table = screen.score_table(roles, shift)
    draws = []
    digest = hashlib.sha256()
    for assignment in screen.draws(n, screen.EYE_SEED, screen.DRAWS):
        early, late = screen.scores(graph, assignment, table, shift)
        values = early + late
        draws.append(values)
        digest.update(("%d,%d,%d,%d,%d,%d\n" % values).encode())
    assert digest.hexdigest() == expected_digest

    def audit(series, expected):
        center = mean(series)
        deviation = center-float(expected)
        se = stdev(series) / sqrt(len(draws))
        return {"empirical": center, "error": deviation, "se": se, "error_in_se": deviation/se if se else 0.0}

    count_moments = [audit(col, expected) for col, expected in zip(zip(*draws), mu)]
    cross_moments = []
    for i in range(6):
        for j in range(i, 6):
            by_draw = [(row[i]-float(mu[i])) * (row[j]-float(mu[j])) for row in draws]
            cross_moments.append({"indices": [i, j], **audit(by_draw, cov[i][j])})
    return {
        "draws": len(draws), "count_moments": count_moments, "cross_moments": cross_moments,
        "max_mean_error_in_se": max(abs(x["error_in_se"]) for x in count_moments),
        "max_covariance_error_in_se": max(abs(x["error_in_se"]) for x in cross_moments),
    }


def run(utc):
    start = time.perf_counter()
    palette, graph, witnesses, windows = screen.digraph()
    roles = tuple(zip(*(screen.digits(x) for x in palette)))
    sizes = screen.partition_sizes(roles)
    source = screen.RESULTS / "eye.json"
    rec = json.loads(source.read_bytes())
    mu, cov, per_overlap = covariance(graph, roles)
    for r, old in enumerate(rec["moments"]):
        assert [mu[r], mu[r+3]] == list(map(Fraction, old["count_means"]))
        assert [cov[r][r], cov[r+3][r+3]] == list(map(Fraction, old["count_variances"]))
        assert cov[r][r+3] == Fraction(old["cross_count_covariance"])
    small, total_assign = small_joint_oracle()
    packing, feasible = small_packing_oracle()
    mc = monte_carlo(graph, roles, mu, cov, rec["eye"]["all_draw_score_sha256"])
    cap = transport_capacity(palette, graph, witnesses, windows, sizes)
    print(f"Joint role audits: {small} tiny graphs, {total_assign} assignments, "
          f"max MC errors {mc['max_mean_error_in_se']:.3f}, {mc['max_covariance_error_in_se']:.3f} SE.", flush=True)
    print("Perfect transport components:", {key: value["nontrivial_component_sizes"] for key, value in cap.items()}, flush=True)
    screen.write_receipt("dependence", {
        "utc_start": utc, "eye_source_sha256": screen.sha(source), "means": list(map(str, mu)),
        "joint_covariance": [list(map(str, row)) for row in cov],
        "role_pair_covariance_by_overlap": [
            {"roles": [a+1, b+1], "covariances": list(map(str,c))} for (a, b), c in per_overlap.items()
        ],
        "tiny_graph_checks": small, "labelled_tiny_assignments": total_assign,
        "tiny_pack_checks": packing, "tiny_feasible_packs": feasible,
        "monte_carlo": mc, "capacity": cap,
    }, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    run(parser.parse_args().utc)
