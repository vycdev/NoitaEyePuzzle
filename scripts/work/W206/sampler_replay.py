"""Finite support and frequency checks for the W206 conditional samplers."""
from collections import Counter, defaultdict
from itertools import permutations, product
from math import log, sqrt
import random

import screen
import transitions
import trigrams

DRAWS = 32768


def support_fibers(length, order):
    """Independent literal words keyed by endpoints and integer-coded factors."""
    groups = defaultdict(list)
    for chars in product(range(3), repeat=length):
        word = bytes(chars)
        counts = Counter(word[j:j + order + 1] for j in range(length - order))
        key = word[:order], word[-order:], tuple(sorted(counts.items()))
        groups[key].append(word)
    panels = {}
    for kind in ("open", "closed"):
        candidates = [data for (start, end, _), data in groups.items()
                      if (start == end) == (kind == "closed")]
        words = max(candidates, key=len)
        assert len(words) > 1
        panels[kind] = words
    return panels


def raw_example():
    parent = (bytes([0, 1, 0, 2, 1, 0]), bytes([2, 1, 0, 1, 2]))
    masks = ((0, 3), (0, 4))
    layouts, candidates = [], []
    for body, fixed in zip(parent, masks):
        free = tuple(j for j in range(len(body)) if j not in fixed)
        layouts.append(screen.Layout(tuple((i, body[i]) for i in fixed), free, (), ()))
        support = set()
        for sequence in permutations(body[i] for i in free):
            trial = bytearray(body)
            for i, value in zip(free, sequence):
                trial[i] = value
            if all(trial[i] != trial[i + 1] for i in range(len(trial) - 1)):
                support.add(bytes(trial))
        candidates.append(sorted(support))
    return parent, layouts, list(product(*candidates))


def sample(condition, candidate):
    rng = random.Random(f"W206:sampler:{condition}")
    counts = Counter(candidate(rng) for _ in range(DRAWS))
    return counts


def main():
    start = screen.utc()
    parent, layout, exact = raw_example()
    checks = [("glyph_multiset", exact, sample("glyph_multiset",
                                               lambda rng: screen.uniform_control(parent, layout, rng)[0]))]
    for order, size in product((1, 2), (8, 9)):
        for kind, members in support_fibers(size, order).items():
            condition = f"order{order}:{size}:{kind}"
            first = members[0]
            if order == 1:
                graph = transitions.edges_for(first)
                counts = sample(condition, lambda rng: transitions.uniform_trail(
                    graph, first[0], first[-1], size, rng
                ))
            else:
                pairs, word, graph = trigrams.pair_graph(first)
                counts = sample(condition, lambda rng: trigrams.draw_run(pairs, word, graph, rng))
            checks.append((condition, members, counts))
    support_size = sum(len(members) for _, members, _ in checks)
    tolerance = sqrt(log(2 * support_size / 0.001) / (2 * DRAWS))
    report = {}
    for name, members, observed in checks:
        assert set(members) == set(observed), name
        probability = 1 / len(members)
        discrepancy = max(abs(observed[word] / DRAWS - probability) for word in members)
        assert discrepancy <= tolerance, (name, discrepancy)
        report[name] = {"support": len(members), "max_deviation": discrepancy,
                        "least_count": min(observed.values()), "largest_count": max(observed.values())}
    screen.save_json(screen.RESULT / "sampler_replay.json", {
        "started_utc": start, "ended_utc": screen.utc(), "draws_per_cell": DRAWS,
        "distinct_outcomes": support_size, "hoeffding_tolerance": tolerance,
        "cells": report, "status": "pass",
    })
    print(report)


if __name__ == "__main__":
    main()
