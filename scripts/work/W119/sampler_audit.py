#!/usr/bin/env python3
"""Independently verify the exact law of the two residual capacity samplers."""

import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product

from boundary import RESULTS, save
from capacity import allowed_pairs


class MoreChoices(Exception):
    pass


class EnumerateRNG:
    def __init__(self, path):
        self.path = iter(path)

    def randrange(self, size):
        pick = next(self.path, None)
        if pick is None:
            raise MoreChoices(size)
        assert 0 <= pick < size
        return pick


def enacted(fixture, law):
    traces = [((), Fraction(1))]
    result = defaultdict(Fraction)
    while traces:
        partial, mass = traces.pop()
        rng = EnumerateRNG(partial)
        try:
            outcome = allowed_pairs(*fixture, law, rng)
        except MoreChoices as requested:
            size = requested.args[0]
            for choice in range(size):
                traces.append((partial + (choice,), mass / size))
        else:
            result[outcome] += mass
    return dict(result)


def reference(fixture, law):
    words, neighbors, inventories, cells, (forward, inverse) = fixture
    # Enumerate multiplicity-expanded physical tokens, then aggregate their labels.
    left, right = [list(h.elements()) for h in inventories]
    valid = Counter()
    for x, y in product(left, right):
        pair = x, y
        if any(words[side][i] == value for side, value in enumerate(pair)
               for i in neighbors[side] if abs(i - cells[side]) == 1):
            continue
        if x in forward or y in inverse:
            if (x, y) not in forward.items():
                continue
        valid[pair] += 1
    if not valid:
        return {None: Fraction(1)}
    if law == 'pair':
        denominator = sum(valid.values())
        return {pair: Fraction(weight, denominator) for pair, weight in valid.items()}
    active = {x for x, _ in valid}
    source_tokens = sum(inventories[0][x] for x in active)
    conditional = Counter()
    for (x, y), weight in valid.items():
        conditional[x] += weight
    return {(x, y): Fraction(inventories[0][x], source_tokens) * Fraction(weight, conditional[x])
            for (x, y), weight in valid.items()}


def main():
    start = time.perf_counter()
    rng = random.Random(120231226)
    checks = Counter()
    size_hist = {law: Counter() for law in ('pair', 'source')}
    for _ in range(512):
        palette = (0, 1, 2)
        chart_size = rng.randrange(4)
        keys = rng.sample(palette, chart_size)
        values = rng.sample(palette, chart_size)
        chart = dict(zip(keys, values)), dict(zip(values, keys))
        words = [[rng.randrange(3), None, rng.randrange(3)] for side in range(2)]
        assigned = [{i for i in (0, 2) if rng.random() < 0.6} for side in range(2)]
        inventories = [Counter({x: rng.randrange(3) for x in palette}) for side in range(2)]
        fixture = words, assigned, inventories, (1, 1), chart
        dist = {}
        for law in size_hist:
            actual = enacted(fixture, law)
            target = reference(fixture, law)
            assert actual == target, (fixture, law, actual, target)
            assert sum(actual.values()) == 1
            size_hist[law][0 if None in actual else len(actual)] += 1
            dist[law] = actual
        checks['fixtures'] += 1
        checks['different_laws'] += dist['pair'] != dist['source']
    out = {'seed': 120231226, 'checks': checks, 'support_size_histograms': size_hist,
           'wall_seconds': round(time.perf_counter() - start, 6)}
    save(RESULTS / 'sampler_audit.json', out)
    print(out)


if __name__ == '__main__':
    main()
