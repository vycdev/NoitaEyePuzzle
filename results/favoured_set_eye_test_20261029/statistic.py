"""Step149 frozen packet-only held-out statistic, exact averaging over ties."""
from fractions import Fraction

LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
MASK = [24, 24, 24, 5, 9, 5, 20, 20, 20]
GROUPS = [[0, 1, 2], [3, 4], [5], [6, 7, 8]]
TIE_RULE = ('Top41 descending training count: weight1 above the 41st count, '
            'weight0 below, equal weight (41-number_above)/number_tied '
            'at the boundary; exact rational heldout sums, then one float conversion.')

def histogram(bodies):
    assert [len(b) for b in bodies] == LENGTHS
    h = [[0] * 83 for _ in bodies]
    for i, (b, start) in enumerate(zip(bodies, MASK)):
        assert all(type(a) is int and 0 <= a < 83 for a in b)
        for a in b[start:]:
            h[i][a] += 1
    assert sum(map(sum, h)) == 876
    return h

def selection(counts):
    boundary = sorted(counts, reverse=True)[40]
    above = [a for a, n in enumerate(counts) if n > boundary]
    tied = [a for a, n in enumerate(counts) if n == boundary]
    weight = Fraction(41 - len(above), len(tied))
    return above, tied, weight, boundary

def score(bodies):
    h = histogram(bodies)
    total = [sum(row[a] for row in h) for a in range(83)]
    hits = Fraction(0)
    folds = []
    for group in GROUPS:
        test = [sum(h[i][a] for i in group) for a in range(83)]
        train = [total[a] - test[a] for a in range(83)]
        above, tied, weight, boundary = selection(train)
        held = sum(test[a] for a in above) + weight * sum(test[a] for a in tied)
        hits += held
        folds.append(dict(group=group, above=above, tied=tied,
                          tie_weight=str(weight), boundary=boundary,
                          heldout_hits=str(held)))
    # Preserve step127 subtraction/conversion order when there is no averaging.
    value = float(hits) / 876 - 41 / 83
    return dict(T=value, heldout_hits=str(hits), denominator=876, folds=folds)
