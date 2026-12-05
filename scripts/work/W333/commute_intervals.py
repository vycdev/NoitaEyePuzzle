"""Reproduce the four-row displacement witnesses with independent interval keys."""

import argparse
import json
import math
import resource
from collections import Counter, defaultdict
from itertools import combinations
from time import process_time

from commute_linear import BudgetReached, checkpoint, independent_prefix_replay
from commute_short import projections
from run_commute import (
    CATALOGUE_CPU, PRIME, RECIPES, RESULTS, TARGET, catalogue_inputs, eye_inputs, save,
)
from graph import action_words, build_graph, replay_incidence


def projected_groups(words, prime):
    projected = projections(words, sorted(set().union(*words)), prime)
    buckets = defaultdict(list)
    offset = 0
    for panel, word in enumerate(words):
        for i, j in combinations(range(len(word)), 2):
            key = tuple((d - c) % prime for c, d in zip(projected[offset + i], projected[offset + j]))
            buckets[key].append((panel, i + 1, j + 1))
        offset += len(word)
    return buckets


def exact_groups(words, prime, deadline):
    actions = {action: i for i, action in enumerate(sorted(set().union(*words)))}
    buckets = defaultdict(list)
    for panel, word in enumerate(words):
        checkpoint(deadline)
        for i in range(len(word)):
            counts = bytearray(len(actions))
            for j in range(i + 1, len(word)):
                col = actions[word[j]]
                counts[col] = (counts[col] + 1) % prime
                buckets[bytes(counts)].append((panel, i + 1, j + 1))
    return buckets


def interval_counter(interval, words, prime):
    panel, i, j = interval
    counts = Counter(words[panel][i:j])
    return {action: number % prime for action, number in counts.items() if number % prime}


def ends(interval, rows):
    panel, i, j = interval
    return rows[panel][i - 1], rows[panel][j - 1]


def algebraic_certificate(a, b, rows, prime):
    u, v = ends(a, rows)
    x, y = ends(b, rows)
    coeffs = Counter((v, x))
    coeffs.subtract((u, y))
    residual = {glyph: value % prime for glyph, value in coeffs.items() if value % prime}
    if len(residual) != 2:
        return None
    first, second = sorted(residual)
    scale = pow(residual[first], -1, prime)
    terms = Counter()
    for (panel, i, j), sign in ((a, 1), (b, -1)):
        terms[panel, j] += sign * scale
        terms[panel, i] -= sign * scale
    return {"cards": [first, second],
            "terms": [[p, t, c % prime] for (p, t), c in sorted(terms.items()) if c % prime]}


def literal_collision(a, b, rows):
    u, v = ends(a, rows)
    x, y = ends(b, rows)
    if u == v or x == y:
        return (u == v) != (x == y)
    return ((u == x and v != y) or (v == y and u != x) or (u == y and v == x))


def evaluate_intervals(words, rows, other_words, other_rows, prime, deadline=float("inf")):
    projected = projected_groups(words, prime)
    matches, projected_false_matches = 0, 0
    witnesses = {}
    for group in projected.values():
        if len(group) < 2:
            continue
        counters = {interval: interval_counter(interval, words, prime) for interval in group}
        for a, b in combinations(group, 2):
            if counters[a] != counters[b]:
                projected_false_matches += 1
                continue
            matches += 1
            cert = algebraic_certificate(a, b, rows, prime)
            if cert:
                witnesses[a, b] = cert
    exact = exact_groups(other_words, prime, deadline)
    independently = {pair for group in exact.values() for pair in combinations(group, 2)
                     if literal_collision(*pair, other_rows)}
    assert independently == set(witnesses)
    assert matches == sum(len(group) * (len(group) - 1) // 2 for group in exact.values())
    return witnesses, {
        "intervals": sum(map(len, exact.values())), "equal_count_interval_pairs": matches,
        "collision_interval_pairs": len(witnesses), "projection_false_matches": projected_false_matches,
    }


def span(pair):
    spans = tuple(j - i for _, i, j in pair)
    return sum(spans), max(spans), pair


def interval_links(pair, words, primary, incidence, prime):
    sides = []
    for panel, i, j in pair:
        sites = defaultdict(list)
        for t in range(i + 1, j + 1):
            sites[words[panel][t - 1]].append((panel, t))
        sides.append(sites)
    routes, excess = [], []
    for action in sorted(sides[0].keys() | sides[1].keys()):
        left, right = (side.get(action, []) for side in sides)
        for a, b in zip(left, right):
            path = primary.route(a, b)
            assert path and incidence.distance(a, b) == len(path) - 1
            origins = []
            for u, v in zip(path, path[1:]):
                declared = primary.edges[tuple(sorted((u, v)))]
                assert declared == incidence.origins(u, v)
                origins.append(min(declared))
            routes.append({"action": action, "path": path, "origins": origins})
        if len(left) != len(right):
            assert (len(left) - len(right)) % prime == 0
            common = min(len(left), len(right))
            excess.append({"action": action, "left": left[common:], "right": right[common:]})
    return {"matched_actions": routes, "unmatched_multiples": excess}


def controls():
    words = ((9, 0, 1), (8, 1, 0))
    chosen = ((0, 1, 3), (1, 1, 3))
    setup = (
        ("reordered", words, ((2, 3, 4), (2, 0, 1)), True),
        ("different", ((9, 0, 1), (8, 1, 2)), ((2, 3, 4), (2, 0, 1)), False),
        ("both_return", words, ((2, 3, 2), (4, 0, 4)), False),
        ("one_return", words, ((2, 3, 2), (4, 0, 1)), True),
    )
    results = {}
    for label, sequence, rows, expected in setup:
        witnesses, stats = evaluate_intervals(sequence, rows, sequence, rows, 5)
        assert (chosen in witnesses) == expected
        if expected:
            stats["certificate"] = witnesses[chosen]
            assert independent_prefix_replay([witnesses[chosen]], sequence, rows, 5) == 4
        results[label] = stats
    return results


def run_catalogue(catalogue):
    start = process_time()
    original, short = [json.loads((RESULTS / f"{catalogue}{suffix}.json").read_text())
                       for suffix in ("", "_short")]
    remaining = math.floor(CATALOGUE_CPU - original["cpu_seconds"] - short["cpu_seconds"])
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 30
    data = {"catalogue": catalogue, "capped": False, "scopes": {}}
    try:
        framed, csv = eye_inputs()
        _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
        rows = tuple(row[1:] for row in framed)
        other_rows = tuple(row[1:] for row in csv)
        for scope in ("all", "anchor"):
            primary = build_graph(framed, patterns, scope, TARGET, False)
            incidence = replay_incidence(csv, patterns, scope, TARGET, False)
            assert primary.labels == incidence.labels and primary.components[TARGET] == (TARGET,)
            words = action_words(framed, primary.labels)
            other_words = action_words(csv, incidence.labels)
            witnesses, stats = evaluate_intervals(words, rows, other_words, other_rows, PRIME, deadline)
            if witnesses:
                shortest = min(witnesses, key=span)
                smallest = min(witnesses, key=lambda pair: (len(witnesses[pair]["terms"]), span(pair)))
                selected = []
                for pair in dict.fromkeys((shortest, smallest)):
                    cert = witnesses[pair]
                    checked = independent_prefix_replay([cert], other_words, other_rows, PRIME)
                    selected.append({"intervals": pair, "glyph_endpoints": [ends(i, rows) for i in pair],
                                     "certificate": cert, "prefix_rows": checked,
                                     **interval_links(pair, words, primary, incidence, PRIME)})
                stats["selected"] = selected
                shorter = short["scopes"][scope]["short_support"]
                if not shorter["two_row_certificates"] and not shorter["nondegenerate_three_row_certificates"]:
                    assert len(witnesses[smallest]["terms"]) == 4
                    stats["minimum_prefix_rows"] = 4
            data["scopes"][scope] = stats
    except BudgetReached:
        data["capped"] = True
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_intervals", data)
    print(catalogue, {key: (val["collision_interval_pairs"], val.get("minimum_prefix_rows"))
                      for key, val in data["scopes"].items()}, data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    if stage == "controls":
        save("interval_controls", controls())
    else:
        run_catalogue(stage)
