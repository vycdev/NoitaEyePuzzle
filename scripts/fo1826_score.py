"""Compare first-appearance orders after each Noita opening has forked."""

from fractions import Fraction
from itertools import combinations

import numpy as np

MODES = {"whole": None, "early20": 20}
CUTOFF = {"whole": Fraction(3, 100), "early20": Fraction(1, 50)}
BODY_PAIRS = tuple(combinations(range(9), 2))


def opening_cuts(pairs, message_count=9):
    cuts = [0] * message_count
    for left, right, length in pairs:
        cuts[left] = max(cuts[left], length + 1)
        cuts[right] = max(cuts[right], length + 1)
    return cuts


def ranks(cipher, cuts, alphabet_size, limit=None):
    """Mark prefix glyphs -1. Tie unseen glyphs, and ranks after the limit, last."""
    result = []
    for body, cut in zip(cipher, cuts, strict=True):
        assert cut < len(body) and all(0 <= glyph < alphabet_size for glyph in body)
        anchored = set(body[:cut])
        ordered = list(dict.fromkeys(glyph for glyph in body[cut:] if glyph not in anchored))
        if limit is not None:
            ordered = ordered[:limit]
        row = [len(ordered)] * alphabet_size
        for glyph in anchored:
            row[glyph] = -1
        for rank, glyph in enumerate(ordered):
            row[glyph] = rank
        result.append(row)
    return np.asarray(result, dtype=np.int16)


def matchup(ranked):
    comparisons = []
    for left, right in BODY_PAIRS:
        both = np.flatnonzero((ranked[left] >= 0) & (ranked[right] >= 0))
        lo, hi = np.triu_indices(len(both), 1)
        comparisons.append((left, right, both[lo], both[hi]))
    return comparisons


def totals(batch, comparisons):
    """Integer signed concordance. Each tied comparison contributes zero."""
    numerator = np.zeros(len(batch), dtype=np.int64)
    denominator = 0
    for left, right, lo, hi in comparisons:
        a = batch[:, left, lo] - batch[:, left, hi]
        b = batch[:, right, lo] - batch[:, right, hi]
        products = a * b
        numerator += np.count_nonzero(products > 0, axis=1)
        numerator -= np.count_nonzero(products < 0, axis=1)
        denominator += len(lo)
    return numerator, denominator


def scalar_oracle(ranked):
    numerator, denominator = 0, 0
    for a, b in combinations(ranked.tolist(), 2):
        for i, j in combinations([g for g in range(len(a)) if min(a[g], b[g]) >= 0], 2):
            delta = (a[i] - a[j]) * (b[i] - b[j])
            numerator += (delta > 0) - (delta < 0)
            denominator += 1
    return numerator, denominator


def score(ranked):
    num, den = totals(ranked[None, :, :], matchup(ranked))
    return int(num[0]), den


def label_null(ranked, draws, seed, tick):
    """Permute only the non-anchored labels, separately in each message."""
    rng = np.random.Generator(np.random.PCG64(seed))
    comparisons = matchup(ranked)
    eligible = [np.flatnonzero(row >= 0) for row in ranked]
    numerators = []
    for start in range(0, draws, 128):
        tick()
        size = min(128, draws - start)
        batch = np.repeat(ranked[None, :, :], size, axis=0)
        for line, glyphs in enumerate(eligible):
            values = np.broadcast_to(ranked[line, glyphs], (size, len(glyphs)))
            batch[:, line, glyphs] = rng.permuted(values, axis=1)
        out, denominator = totals(batch, comparisons)
        if start == 0:
            for row, value in zip(batch[:3], out[:3], strict=True):
                assert scalar_oracle(row) == (value, denominator)
        numerators.extend(out.tolist())
    return numerators, denominator


def estimate(ranked):
    """Average fractional debut rank over messages where the glyph is eligible."""
    blocked = len(ranked[0]) + 1
    contributions = [[] for _ in ranked[0]]
    for row in ranked.tolist():
        scale = max(1, max(row))
        for glyph, rank in enumerate(row):
            if rank >= 0:
                contributions[glyph].append(Fraction(rank, scale))
    return [sum(row) / len(row) if row else Fraction(blocked) for row in contributions]


def verify():
    sample = [[0, 1, 2, 0, 3], [0, 2, 4, 5, 0], [1, 6, 2, 0, 4]] * 3
    cuts = [2, 1, 1] * 3
    ranked = ranks(sample, cuts, 8)
    assert ranked[0].tolist() == [-1, -1, 0, 1, 2, 2, 2, 2]
    assert ranked[1].tolist() == [-1, 3, 0, 3, 1, 2, 3, 3]
    assert ranked[2].tolist() == [2, -1, 1, 4, 3, 4, 0, 4]
    assert ranks(sample, cuts, 8, 1)[0].tolist() == [-1, -1, 0, 1, 1, 1, 1, 1]
    assert opening_cuts([(0, 1, 4), (0, 2, 2), (1, 2, 2)], 3) == [5, 5, 3]
    ordered = np.tile(np.arange(8, dtype=np.int16), (9, 1))
    assert score(ordered) == (1008, 1008)
    ordered[0] = ordered[0, ::-1].copy()
    assert score(ordered) == (560, 1008)
    rng = np.random.Generator(np.random.PCG64(18260001))
    for _ in range(60):
        synthetic = rng.integers(0, 13, size=(9, 20)).tolist()
        cuts = rng.integers(0, 8, size=9).tolist()
        for limit in (None, 4):
            row = ranks(synthetic, cuts, 13, limit)
            perm = rng.permutation(13).tolist()
            relabeled = [[perm[g] for g in body] for body in synthetic]
            assert score(row) == scalar_oracle(row) == score(ranks(relabeled, cuts, 13, limit))
    null, denominator = label_null(ranked, 129, 18260002, lambda: None)
    assert len(null) == 129 and denominator == score(ranked)[1]
    assert all(abs(value) <= denominator for value in null)
    return 120
