"""Score unequal-clock glyph returns after forks in the Noita puzzle."""

from collections import Counter
from fractions import Fraction
from itertools import product

from sc2082k_counts import copy_cells
from sp2119_score import DEPTHS


HORIZONS = (16, 32, 64, None)
PRIMARY = "full"
CHANNELS = ("neighbors", "distance_two", "full_turn")
WEIGHTS = (-10, 4, 56)
AGE_BIN = 24
AGE_MAX_SHIFT = 8


def view(horizon):
    return "full" if horizon is None else str(horizon)


def offsets(cards):
    magnitudes = ((1, cards - 1), (2, cards - 2), (cards,))
    return {sign * delta: channel for channel, distances in enumerate(magnitudes)
            for sign, delta in product((-1, 1), distances)}


def age_weight(age):
    return 1 << max(0, AGE_MAX_SHIFT - age // AGE_BIN)


def sample_rate(left, right):
    """Expected match if the two retained glyph histograms were independently shuffled."""
    counts_left = Counter(left.values())
    counts_right = Counter(right.values())
    return Fraction(sum(count * counts_right[glyph] for glyph, count in counts_left.items()),
                    len(left) * len(right))


def empty_counts():
    return [[0, 0, Fraction(0)] for _ in CHANNELS]


def summarize(values):
    total = sum(abs(w) * row[1] for w, row in zip(WEIGHTS, values, strict=True))
    centered = sum(w * (row[0] - row[2]) for w, row in zip(WEIGHTS, values, strict=True))
    score = 1000 * centered / total if total else Fraction(0)
    return dict(score=float(score), exact=[score.numerator, score.denominator], exposure=total,
                lags={name: [hits, cells, float(expected)] for name, (hits, cells, expected)
                      in zip(CHANNELS, values, strict=True)})


def measure(bodies, layout, horizons=HORIZONS, depth_bins=None):
    """Pool across the leaf pairs, with a separate expected count for each pair."""
    masks = copy_cells(layout["lengths"], layout["windows"])
    lag_channels = offsets(layout["n"])
    groups = dict(all=tuple(d for _, _, d, _ in layout["opening_pairs"]),
                  **(DEPTHS if depth_bins is None else depth_bins))
    views = {}
    for horizon in horizons:
        by_depth = {}
        for i, j, fork, _ in layout["opening_pairs"]:
            start = fork + 1
            banned = set(bodies[i][:fork])
            kept = []
            for body in (i, j):
                stop = len(bodies[body]) if horizon is None else min(len(bodies[body]), start + horizon)
                kept.append({t: bodies[body][t] for t in range(start, stop)
                             if t not in masks[body] and bodies[body][t] not in banned})
            left, right = kept
            if not left or not right:
                continue
            baseline = sample_rate(left, right)
            lag_stats = [[0, 0] for _ in CHANNELS]
            endpoints = ((t, t + lag, channel, a, right[t + lag])
                         for t, a in left.items() for lag, channel in lag_channels.items()
                         if t + lag in right)
            for t, u, channel, a, b in endpoints:
                weight = age_weight(t + u - 2 * start)
                lag_stats[channel][0] += weight * (a == b)
                lag_stats[channel][1] += weight
            totals = by_depth.setdefault(fork, empty_counts())
            for total, (hits, cells) in zip(totals, lag_stats, strict=True):
                total[0] += hits
                total[1] += cells
                total[2] += cells * baseline
        groups_view = {}
        for group, depths in groups.items():
            values = empty_counts()
            for fork in set(depths) & by_depth.keys():
                for summed, partial in zip(values, by_depth[fork], strict=True):
                    for position, component in enumerate(partial):
                        summed[position] += component
            groups_view[group] = summarize(values)
        views[view(horizon)] = groups_view
    return views


def compact(measurements):
    return {v: {group: row["score"] for group, row in groups.items()}
            for v, groups in measurements.items()}
