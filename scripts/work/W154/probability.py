"""Exact equal-label marginals for one pair of woven output triples."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import factorial, prod


@lru_cache(maxsize=None)
def partitions(size):
    if size == 0:
        return ((),)
    return tuple(prefix + (group,) for prefix in partitions(size - 1)
                 for group in range(max(prefix, default=-1) + 2))


def falling(n, k):
    return prod(range(n - k + 1, n + 1))


@lru_cache(maxsize=None)
def partition_coefficients(size, levels, bank):
    """Expand the without-replacement bank law in equality partitions."""
    cube_size = levels ** 3
    coefficient = defaultdict(Fraction)
    for indices in partitions(size):
        groups = max(indices) + 1
        if groups > bank:
            continue
        base = Fraction(falling(bank, groups), bank ** size * falling(cube_size, groups))
        for merged in partitions(groups):
            final = tuple(merged[i] for i in indices)
            block_sizes = Counter(merged).values()
            mobius = prod((-1) ** (n - 1) * factorial(n - 1) for n in block_sizes)
            coefficient[final] += base * mobius * cube_size ** len(block_sizes)
    assert sum(coefficient.values()) == 1
    return tuple((partition, p) for partition, p in coefficient.items() if p)


def event_key(left, right):
    ids = {}
    return tuple((ids.setdefault(a, len(ids)), axis, ids.setdefault(b, len(ids)), other_axis)
                 for (a, axis), (b, other_axis) in zip(left, right))


def constraints_rank(event, groups):
    representative = {}
    rank = 0

    def root(rooted):
        while rooted in representative:
            rooted = representative[rooted]
        return rooted

    for a, axis, b, other_axis in event:
        x = root(3 * groups[a] + axis)
        y = root(3 * groups[b] + other_axis)
        if x != y:
            rank += 1
            representative[x] = y
    return rank


@lru_cache(maxsize=None)
def exact_probability(event, levels=5, bank=27):
    n = 1 + max(max(a, b) for a, _, b, _ in event)
    rank_weights = [Fraction(0) for _ in range(4)]
    for partition, coefficient in partition_coefficients(n, levels, bank):
        rank_weights[constraints_rank(event, partition)] += coefficient
    value = sum(weight / levels ** rank for rank, weight in enumerate(rank_weights))
    assert 0 < value <= 1
    return value


def brute(event, levels, bank):
    """Enumerate finite banks and ordered source draws directly."""
    cube = tuple(product(range(levels), repeat=3))
    n = 1 + max(max(a, b) for a, _, b, _ in event)
    wins = total = 0
    for cells in combinations(cube, bank):
        for draws in product(cells, repeat=n):
            wins += all(draws[a][u] == draws[b][v] for a, u, b, v in event)
            total += 1
    return Fraction(wins, total)


def validation():
    checks = 0
    for bank in (2, 3, 4):
        for source_pairing in (
            ((0, 0), (1, 1), (2, 2)),
            ((0, 0), (0, 1), (0, 2)),
            ((0, 0), (2, 0), (2, 1)),
            ((3, 0), (3, 1), (2, 2)),
        ):
            for other in (((0, 0), (1, 0), (2, 0)),
                          ((1, 1), (0, 0), (2, 2)),
                          ((3, 0), (3, 1), (3, 2))):
                event = event_key(source_pairing, other)
                assert exact_probability(event, 2, bank) == brute(event, 2, bank)
                checks += 1
    left = tuple((0, axis) for axis in range(3))
    right = tuple((1, axis) for axis in range(3))
    assert exact_probability(event_key(left, right)) == Fraction(1, 27)
    assert exact_probability(event_key(left, left)) == 1
    return checks + 2
