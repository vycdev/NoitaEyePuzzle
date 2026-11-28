"""Opening-deduplicated return counts and the two frozen spacing scores."""

from itertools import combinations

import numpy as np

from bg2036_profile import N, representatives
from cz1759_model import prefix_lengths


SPACINGS = range(1, 42)
GAPS = np.arange(2, 83, dtype=int)
DIFFERENCES = {s: {(s * d) % N for d in range(-26, 27)} for s in SPACINGS}
FORBIDDEN = np.array([[int(g not in DIFFERENCES[s]) for g in GAPS]
                      for s in SPACINGS], dtype=np.int64)
WEIGHTS = (1 - 0.17 * 16 / N) ** GAPS[:39]


def count_gaps(rows, forks=None):
    if forks is None:
        forks = prefix_lengths(rows)
    lengths = list(map(len, rows))
    leaders = representatives(lengths, forks)
    counts, opportunities = np.zeros((2, len(GAPS)), dtype=np.int64)
    for b, row in enumerate(rows):
        glyphs = np.asarray(row)
        represented = np.asarray(leaders[b]) == b
        for i, gap in enumerate(GAPS[:max(0, len(row) - 2)]):
            member = represented[gap:]
            opportunities[i] += np.count_nonzero(member)
            counts[i] += np.count_nonzero(member & (glyphs[gap:] == glyphs[:-gap]))
    return counts, opportunities


def unit(counts, opportunities):
    # Preserve 1323's operation order, including its finite-population sd.
    M = int(opportunities.sum())
    R = int(counts.sum())
    forbidden_opportunities = FORBIDDEN @ opportunities
    observed = FORBIDDEN @ counts
    share = forbidden_opportunities / M
    expected = R * share
    variance = R * share * (1 - share) * (M - R) / (M - 1)
    sd = np.sqrt(variance)
    z = np.divide(expected - observed, sd, out=np.zeros(41), where=sd > 0)
    return dict(total_opportunities=M, total_returns=R, overall_return_rate=R / M,
                forbidden_opportunities=forbidden_opportunities.tolist(),
                forbidden_returns=observed.tolist(), expected=expected.tolist(), sd=sd.tolist(),
                **maximum(z))


def weighted_contrast(counts, opportunities, mask, weights):
    M, R = int(opportunities.sum()), int(counts.sum())
    weighted_opportunities = opportunities * weights
    weighted_counts = counts * weights
    share = (mask @ weighted_opportunities) / weighted_opportunities.sum()
    contrast = weights * (mask - share[:, None])
    # Uniformly place R returns among M eligible pairs, conditional on R.
    variance = R * (M - R) / (M * (M - 1)) * (contrast ** 2 @ opportunities)
    expected = share * weighted_counts.sum()
    return expected - mask @ weighted_counts, variance


def survival(counts, opportunities):
    n = len(WEIGHTS)
    depletion, variance = weighted_contrast(counts[:n], opportunities[:n], FORBIDDEN[:, :n], WEIGHTS)
    sd = np.sqrt(variance)
    return maximum(np.divide(depletion, sd, out=np.zeros(41), where=sd > 0))


def maximum(z):
    top = int(np.argmax(z))
    return dict(z=z.tolist(), max_z=float(z[top]), top_spacing=top + 1,
                unique_top=bool(np.count_nonzero(z == z[top]) == 1))


def independent(rows):
    """Enumerate explicit histories of both returns and nonreturns."""
    histories = set()
    counts, opportunities = np.zeros((2, len(GAPS)), dtype=np.int64)
    for row in rows:
        for end in range(2, len(row)):
            history = tuple(row[:end + 1])
            if history in histories:
                continue
            histories.add(history)
            for gap in GAPS[:end - 1]:
                opportunities[gap - 2] += 1
                counts[gap - 2] += row[end - gap] == row[end]
    return counts, opportunities


def check_weighted_variance():
    weights = WEIGHTS[:3]
    mask = np.array([[1, 0, 1], [0, 1, 0]])
    counts = np.array([1, 0, 1])
    opportunities = np.array([2, 3, 1])
    _, variance = weighted_contrast(counts, opportunities, mask, weights)
    labels = np.repeat(np.arange(3), opportunities)
    values = [weighted_contrast(np.bincount(labels[list(pair)], minlength=3),
                                opportunities, mask, weights)[0]
              for pair in combinations(range(len(labels)), 2)]
    assert np.allclose(np.mean(values, axis=0), 0, atol=1e-14)
    assert np.allclose(np.var(values, axis=0), variance, atol=1e-14)
    return len(values)
