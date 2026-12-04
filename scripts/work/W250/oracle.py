"""Exhaustive support and frequency checks for the reused Euler sampler."""

import itertools
import math
import random
from collections import Counter, defaultdict


FIXTURES = (
    (0,),
    (0, 1, 2, 3),
    (0, 1, 0, 1, 2),
    (0, 1, 0, 2, 0, 3),
    (0, 1, 0, 1, 0, 2, 0, 3),
    (0, 1, 2, 0, 2, 1, 0),
    (0, 1, 2, 0, 1, 3, 0, 2),
    (0, 1, 0, 2, 1, 2, 0, 3),
    (0, 1, 2, 1, 0, 1, 3, 1, 2, 1, 4),
    (0, 1, 2, 0, 1, 2, 0),
    (0, 1, 0, 2, 0, 3, 0, 4, 0),
    (0, 1, 2, 1, 2, 1, 3, 2, 0),
)


def unlabelled_trails(original):
    remaining = Counter(zip(original, original[1:]))
    destinations = defaultdict(list)
    for left, right in remaining:
        destinations[left].append(right)
    path = [original[0]]

    def visit():
        if len(path) == len(original):
            if path[-1] == original[-1]:
                yield tuple(path)
            return
        left = path[-1]
        for right in destinations[left]:
            edge = (left, right)
            if remaining[edge]:
                remaining[edge] -= 1
                path.append(right)
                yield from visit()
                path.pop()
                remaining[edge] += 1

    return visit()


def labelled_order_counts(original):
    adjacency = defaultdict(list)
    for edge_id, (left, right) in enumerate(zip(original, original[1:])):
        adjacency[left].append((edge_id, right))
    sources = list(adjacency)
    trails = Counter()
    for orders in itertools.product(*(itertools.permutations(adjacency[v]) for v in sources)):
        next_edge = {v: iter(order) for v, order in zip(sources, orders)}
        path = [original[0]]
        for _ in original[1:]:
            edge = next(next_edge.get(path[-1], iter(())), None)
            if edge is None:
                break
            path.append(edge[1])
        if len(path) == len(original) and path[-1] == original[-1]:
            trails[tuple(path)] += 1
    return trails


def check_sampler(sampler):
    cases = []
    for index, fixture in enumerate(FIXTURES):
        labels = sorted(set(fixture))
        relabel = dict(zip(labels, random.Random(f"W250|tiny|{index:02}").sample(
            range(83), len(labels)
        )))
        for sequence in (fixture, tuple(relabel[value] for value in fixture)):
            rng = random.Random(f"W250|tiny|{len(cases):02}")
            exact = tuple(unlabelled_trails(sequence))
            labelled = labelled_order_counts(sequence)
            multiplicity = math.prod(math.factorial(n) for n in
                                     Counter(zip(sequence, sequence[1:])).values())
            assert exact.count(sequence) == 1
            assert len(exact) == len(labelled) and set(exact) == set(labelled)
            assert set(labelled.values()) == {multiplicity}

            model = sampler(sequence)
            draws = 2048
            observed = Counter(tuple(model.draw(rng)) for _ in range(draws))
            assert observed.keys() == labelled.keys()
            probability = 1 / len(exact)
            deviation = 0.0
            if len(exact) > 1:
                sd = math.sqrt(draws * probability * (1 - probability))
                deviation = max(abs(n - draws * probability) / sd for n in observed.values())
            assert deviation <= 6
            cases.append({
                "sequence": sequence,
                "labelled_per_string": multiplicity,
                "support": len(exact),
                "draws": draws,
                "sampled_frequency_range": (min(observed.values()), max(observed.values())),
                "max_standardized_deviation": deviation,
            })
    return cases
