"""W428 follow-ups for occupancy correction, joint-degree null, and sparse power."""

import argparse
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb

import screen


DOSES = (4, 8, 12, 16)
POWER_DRAWS = 1999


def degree_blocks(graph, n):
    incidences = [Counter(v for edge in edges for v in edge) for edges in graph]
    by_band = defaultdict(list)
    for vertex in range(n):
        band = tuple(0 if col[vertex] == 0 else 1 if col[vertex] <= 2 else 2 for col in incidences)
        by_band[band].append(vertex)
    return dict(sorted(by_band.items()))


def conditional_means(graph, roles, blocks):
    vertices = {v: i for i, block in enumerate(blocks) for v in block}
    counts = [[Counter(role[v] for v in block) for block in blocks] for role in roles]
    probability = []
    for classes in counts:
        prob = {}
        for i, block in enumerate(blocks):
            n = len(block)
            for j, other in enumerate(blocks):
                m = len(other)
                if i == j:
                    if n > 1:
                        prob[i, j] = Fraction(sum(k * (k-1) for k in classes[i].values()), n * (n-1))
                else:
                    prob[i, j] = Fraction(sum(k * classes[j][c] for c, k in classes[i].items()), n*m)
        probability.append(prob)
    return [[sum(prob[vertices[x], vertices[y]] for x, y in half) for prob in probability] for half in graph]


def rank_table(sizes, moment_rows):
    """Finite monotone ranks for exactly comparing signed squared z scores."""
    values = []
    for g, n in enumerate(sizes):
        middle = []
        for moment in moment_rows:
            mu = Fraction(moment["count_means"][g])
            variance = Fraction(moment["count_variances"][g])
            assert variance > 0
            middle.append(tuple((k-mu)*abs(k-mu)/variance for k in range(n + 1)))
        values.append(middle)
    ordered = sorted({x for group in values for role in group for x in role})
    rank = {value: i for i, value in enumerate(ordered)}
    return tuple(tuple(tuple(rank[x] for x in role) for role in group) for group in values), ordered


def balanced(early, late, ranks):
    training, holdout = ranks
    individual = tuple(min(training[r][early[r]], holdout[r][late[r]]) for r in range(3))
    best = screen.selection(individual)
    return best, individual[best]


def evaluate(graph, roles, priors, ranks, ordered, seed, count, blocks=None):
    sizes = list(map(len, graph))
    shift = max(1, max(sizes).bit_length())
    table = screen.score_table(roles, shift)
    observed = screen.scores(graph, range(len(roles[0])), table, shift)
    raw_role = screen.selection(observed[0])
    bal_role, bal_score = balanced(*observed, ranks)
    target_raw = observed[1][raw_role]
    raw_counts = [0] * 3
    bal_counts = [0] * 3
    tail_raw = tail_bal = 0
    digest = hashlib.sha256()
    for permutation in screen.draws(len(roles[0]), seed, count, blocks):
        early, late = screen.scores(graph, permutation, table, shift)
        r = screen.selection(early)
        b, score = balanced(early, late, ranks)
        raw_counts[r] += 1
        bal_counts[b] += 1
        tail_raw += late[r] >= target_raw
        tail_bal += score >= bal_score
        digest.update(("%d,%d,%d,%d,%d,%d\n" % (early + late)).encode())
    raw_excess, raw_call = screen.call_rule(observed, sizes, priors, tail_raw, count)
    bal_positive = ordered[bal_score] > 0
    return {
        "counts": observed, "draws": count, "seed": seed, "all_draw_score_sha256": digest.hexdigest(),
        "raw": {
            "selected": raw_role, "excess": list(map(str, raw_excess)), "tail_numerator": tail_raw+1,
            "role_frequencies": raw_counts, "called": raw_call,
        },
        "balanced": {
            "selected": bal_role, "signed_squared_min_z": str(ordered[bal_score]),
            "tail_numerator": tail_bal+1, "role_frequencies": bal_counts,
            "called": min(sizes) >= 8 and bal_positive and 20 * (tail_bal + 1) <= count + 1,
        },
    }


def sparse_transport(graph, role, dose, seed):
    rng = random.Random(seed)
    streams = [list(edges) for edges in graph]
    for edges in streams:
        rng.shuffle(edges)
    streams = [iter(edges) for edges in streams]
    used = set()
    locked = [[], []]
    vertices = []
    for _ in range(dose):
        for g in range(2):
            edge = next((e for e in streams[g] if used.isdisjoint(e)), None)
            if edge is None:
                return None, None, locked
            locked[g].append(edge)
            used.update(edge)
            vertices.extend(edge)

    labels = set(range(len(role)))
    assignment = {}
    for a, b in zip(vertices[::2], vertices[1::2]):
        choices = [(x, y) for x, y in combinations(sorted(labels), 2) if role[x] == role[y]]
        if not choices:
            return None, None, locked
        x, y = rng.choice(choices)
        if rng.randrange(2):
            x, y = y, x
        assignment[a], assignment[b] = x, y
        labels.difference_update((x, y))
    open_vertices = sorted(set(range(len(role))) - used)
    assignment.update(zip(open_vertices, rng.sample(sorted(labels), len(labels))))
    null = dict(zip(vertices + open_vertices, rng.sample(range(len(role)), len(role))))
    return [assignment[v] for v in range(len(role))], [null[v] for v in range(len(role))], locked


def binomial_tail(p, n, k):
    return sum(comb(n, x) * p**x * (1-p)**(n-x) for x in range(k, n+1))


def binomial_interval(k, n):
    def invert(target, cutoff):
        lo, hi = 0.0, 1.0
        for _ in range(44):
            mid = (lo + hi) / 2
            if binomial_tail(mid, n, cutoff) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi)/2
    return (invert(.025, k) if k else 0.0, invert(.975, k+1) if k < n else 1.0)


def uniform_and_degree(graph, roles, priors, ranks, ordered):
    blocks = degree_blocks(graph, len(roles[0]))
    means = conditional_means(graph, roles, list(blocks.values()))
    whole = evaluate(graph, roles, priors, ranks, ordered, 42805001, screen.DRAWS)
    strat = evaluate(graph, roles, priors, ranks, ordered, 42805002, screen.DRAWS, list(blocks.values()))
    assert whole["counts"] == strat["counts"]
    assert whole["balanced"]["selected"] == strat["balanced"]["selected"]
    chosen = whole["balanced"]["selected"]
    conditional_excess = [whole["counts"][g][chosen] - means[g][chosen] for g in range(2)]
    return {
        "blocks": [{"band": k, "vertices": b} for k, b in blocks.items()],
        "conditional_means": [list(map(str, row)) for row in means],
        "conditional_excess_selected_count": list(map(str, conditional_excess)),
        "uniform": whole, "stratified": strat,
        "called": all(v > 0 for v in conditional_excess) and whole["balanced"]["called"] and strat["balanced"]["called"],
    }


def calibrate(graph, roles, priors, ranks, ordered):
    all_doses = []
    for d, dose in enumerate(DOSES):
        cases = []
        for i in range(screen.CASES):
            role = i % 3
            gen_seed = 42810000 + 100*d + i
            pos, null, locked = sparse_transport(graph, roles[role], dose, gen_seed)
            case = {"index": i, "plant_role": role, "generator_seed": gen_seed, "locked": locked}
            if pos is not None:
                assert all(roles[role][pos[a]] == roles[role][pos[b]] for edges in locked for a, b in edges)
                for arm, naming, seed in (("positive", pos, 42811000), ("null", null, 42812000)):
                    case[arm + "_naming"] = naming
                    case[arm] = evaluate(screen.rename_graph(graph, naming), roles, priors, ranks, ordered,
                                         seed + 100*d + i, POWER_DRAWS)
            cases.append(case)
        eligible = sum("positive" in case for case in cases)
        stats = {}
        for method in ("raw", "balanced"):
            p = sum(case["positive"][method]["called"] for case in cases if "positive" in case)
            n = sum(case["null"][method]["called"] for case in cases if "null" in case)
            correct_role = sum(case["positive"][method]["selected"] == case["plant_role"]
                               for case in cases if "positive" in case)
            interval = [binomial_interval(k, eligible) if eligible else None for k in (p, n)]
            stats[method] = {
                "eligible": eligible, "positive_calls": p, "null_calls": n, "selected_plant_role": correct_role,
                "qualified": eligible == screen.CASES and p >= 24 and n <= 2,
                "intervals": interval,
            }
        all_doses.append({"dose_per_group": dose, "cases": cases, "stats": stats})
        print(f"Dose {dose}: {stats}", flush=True)
    return {"doses": all_doses}


def run(stage, utc):
    start = time.perf_counter()
    palette, graph, _, _ = screen.digraph()
    roles = tuple(zip(*(screen.digits(x) for x in palette)))
    priors = [screen.moments(s) for s in screen.partition_sizes(roles)]
    primary_path = screen.RESULTS / "eye.json"
    primary = json.loads(primary_path.read_bytes())
    ranks, ordered = rank_table(list(map(len, graph)), primary["moments"])
    if stage == "degree":
        receipt = uniform_and_degree(graph, roles, priors, ranks, ordered)
        print(f"Balanced tail numerators: {receipt['uniform']['balanced']['tail_numerator']} uniform, "
              f"{receipt['stratified']['balanced']['tail_numerator']} stratified", flush=True)
    else:
        receipt = calibrate(graph, roles, priors, ranks, ordered)
    receipt.update({"utc_start": utc, "primary_sha256": screen.sha(primary_path)})
    screen.write_receipt(stage, receipt, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("degree", "power"))
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    args = parser.parse_args()
    run(args.stage, args.utc)
