"""Verify the prime-degree noncommutation graph bound and count its Eye premise."""

import argparse
import json
import math
import resource
from collections import Counter
from itertools import combinations, permutations, product
from time import process_time

from commute_linear import checkpoint
from run_commute import (
    CATALOGUE_CPU, PRIME, RECIPES, RESULTS, TARGET, catalogue_inputs, eye_inputs, save,
)
from graph import action_words, build_graph, replay_incidence


def commutes(first, second):
    return all(first[second[p]] == second[first[p]] for p in range(len(first)))


def orbit(maps):
    reached = {0}
    frontier = [0]
    while frontier:
        point = frontier.pop()
        for action in maps:
            target = action[point]
            if target not in reached:
                reached.add(target)
                frontier.append(target)
    return reached


def complete_triples(prime):
    sites = tuple(range(prime))
    maps = tuple(permutations(sites))
    assert maps[0] == sites
    table = [[not commutes(a, b) for b in maps] for a in maps]
    counts = Counter()
    for i, j, k in product(range(len(maps)), repeat=3):
        counts["ordered_triples"] += 1
        if len(orbit((maps[i], maps[j], maps[k]))) != prime:
            continue
        counts["transitive_triples"] += 1
        edges = table[i][j] + table[i][k] + table[j][k]
        if not edges:
            counts["transitive_commuting"] += 1
            continue
        counts["transitive_noncommuting"] += 1
        assert edges >= sum(index != 0 for index in (i, j, k)) - 1
    return counts


def tight_chain(size):
    sites = list(range(size))
    adjacent = []
    for i in range(size - 1):
        action = sites.copy()
        action[i], action[i + 1] = action[i + 1], action[i]
        adjacent.append(tuple(action))
    assert len(orbit(adjacent)) == size
    edges = [(i, j) for i, j in combinations(range(len(adjacent)), 2)
             if not commutes(adjacent[i], adjacent[j])]
    assert edges == [(i, i + 1) for i in range(size - 2)]
    return adjacent, edges


def controls():
    sites = tuple(range(6))
    a = tuple(2 * (1, 0, 2)[site // 2] + site % 2 for site in sites)
    b = tuple(2 * (0, 2, 1)[site // 2] + site % 2 for site in sites)
    c = tuple(site ^ 1 for site in sites)
    assert len(orbit((a, b, c))) == 6 and not commutes(a, b) and commutes(a, c) and commutes(b, c)
    chain, edges = tight_chain(PRIME)
    extra = 100
    augmented = chain + [chain[0]] * extra
    assert len(orbit(augmented)) == PRIME
    for leaf in augmented[len(chain):]:
        assert [i for i, move in enumerate(chain) if not commutes(leaf, move)] == [1]
    assert commutes(chain[0], chain[0])
    return {"prime_controls": {p: complete_triples(p) for p in (3, 5)},
            "composite_control": {"sites": 6, "nonidentity_classes": 3, "noncommuting_pairs": 1},
            "chain_control": {"sites": PRIME, "classes": len(augmented),
                              "noncommuting_pairs": len(edges) + extra}}


def run_catalogue(catalogue):
    start = process_time()
    previous = {suffix: json.loads((RESULTS / f"{catalogue}{suffix}.json").read_text())
                for suffix in ("", "_short", "_intervals", "_patterns", "_integer", "_packing")}
    remaining = math.floor(CATALOGUE_CPU - sum(item["cpu_seconds"] for item in previous.values()))
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 30
    framed, csv = eye_inputs()
    _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
    data = {"catalogue": catalogue, "scopes": {}}
    for scope in ("all", "anchor"):
        checkpoint(deadline)
        assert previous["_integer"]["scopes"][scope]["integer_forced_pairs"] > 0
        primary = build_graph(framed, patterns, scope, TARGET, False)
        other = replay_incidence(csv, patterns, scope, TARGET, False)
        assert primary.labels == other.labels and primary.components[TARGET] == (TARGET,)
        words = action_words(framed, primary.labels)
        all_classes = set().union(*words)
        forced = set()
        changed = 0
        for word, row in zip(words, framed):
            for position in range(2, len(row)):
                assert row[position] != row[position - 1]
                forced.add(word[position - 1])
                changed += 1
        classes_by_root = set()
        nonidentity_roots = set()
        for (panel, t), root in other.labels.items():
            if t > 0:
                classes_by_root.add(root)
            if t > 1 and csv[panel][t] != csv[panel][t - 1]:
                nonidentity_roots.add(root)
        assert len(classes_by_root) == len(all_classes)
        assert len(nonidentity_roots) == len(forced)
        assert changed == sum(len(row) - 2 for row in csv)
        data["scopes"][scope] = {
            "action_classes": len(all_classes), "mandatory_nonidentity": len(forced),
            "first_only_class_representatives": sorted(classes_by_root - nonidentity_roots),
            "differing_observed_tops": changed, "minimum_unordered_noncommuting_pairs": len(forced) - 1,
        }
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_connectivity", data)
    print(catalogue, {key: val["minimum_unordered_noncommuting_pairs"]
                      for key, val in data["scopes"].items()}, data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    if stage == "controls":
        started = process_time()
        results = controls()
        results["cpu_seconds"] = process_time() - started
        save("connectivity_controls", results)
    else:
        run_catalogue(stage)
