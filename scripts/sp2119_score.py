"""Frozen equal-clock excess and four within-pair offset comparisons."""

from fractions import Fraction
from itertools import combinations

from sc2082k_counts import copy_cells

OFFSETS = (0, -1, 1, -2, 2)
WINDOWS = (16, 32)
PRIMARY_K = 32
THRESHOLD = 10  # excess per 1,000 eligible comparisons
DEPTHS = {"early": (2, 5, 9), "late": (20, 24)}
ARMS = ("SEP8", "SEP12", "SEP16", "two-mover")
KINDS = ("independent", "template")


def counts(bodies, forks, k, masks, prefix_filter=True):
    by_depth = {}
    for i, j, d, length in forks:
        start = d + 1
        stop = min(start + k, length)
        a, b = bodies[i], bodies[j]
        banned = set(a[:d]) if prefix_filter else set()
        eligible_a = [t for t in range(start, stop) if t not in masks[i] and a[t] not in banned]
        eligible_b = {t for t in range(start, stop) if t not in masks[j] and b[t] not in banned}
        rows = by_depth.setdefault(d, [[0, 0] for _ in OFFSETS])
        for delta, row in zip(OFFSETS, rows, strict=True):
            for t in eligible_a:
                u = t + delta
                if u in eligible_b:
                    row[0] += a[t] == b[u]
                    row[1] += 1
    return by_depth


def excess(rows):
    if not all(n for _, n in rows):
        return None
    coinc = [Fraction(hit, n) for hit, n in rows]
    return 1000 * (coinc[0] - sum(coinc[1:]) / 4)


def fraction(value):
    return Fraction(*value)


def pool(by_depth, depths):
    output = [[0, 0] for _ in OFFSETS]
    for depth in depths:
        for total, sample in zip(output, by_depth[depth], strict=True):
            total[0] += sample[0]
            total[1] += sample[1]
    score = excess(output)
    assert score is not None
    return dict(counts=output, exact=[score.numerator, score.denominator], excess=float(score))


def measure(bodies, layout):
    masks = copy_cells(layout["lengths"], layout["windows"])
    results = {}
    for k in WINDOWS:
        for name, cells in (("masked", masks), ("unmasked", [set() for _ in bodies])):
            by_depth = counts(bodies, layout["opening_pairs"], k, cells)
            groups = dict(all=tuple(by_depth), **DEPTHS)
            results[f"K{k}/{name}"] = {label: pool(by_depth, depths)
                                      for label, depths in groups.items()}
    return results


def value(measurements, k=PRIMARY_K, group="all", mask="masked"):
    return fraction(measurements[f"K{k}/{mask}"][group]["exact"])


def auc(positive, negative):
    return sum(2 * (a > b) + (a == b) for a in positive for b in negative) / (
        2 * len(positive) * len(negative)
    )


def eye_forks(bodies):
    return [[i, j, next(t for t, (a, b) in enumerate(zip(bodies[i], bodies[j])) if a != b),
             min(len(bodies[i]), len(bodies[j]))] for i, j in combinations(range(len(bodies)), 2)]
