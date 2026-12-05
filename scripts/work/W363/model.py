"""Equality-shape multinomials and two comparators."""

from collections import Counter
import math


SHAPE_SUPPORTS = (6, 2, 5)
TOLERANCE = 1e-12
METHODS = ("repeat", "distinct", "known")
FEATURE_BINS = (
    ("1", "2", "3–4", "5–8", "9+", "new"),
    ("different", "same"),
    ("AAA", "AAB", "ABA", "ABB", "ABC"),
)


def shape_counts(body):
    last_seen = {}
    lag = Counter()
    for i, value in enumerate(body):
        if value in last_seen:
            gap = i - last_seen[value]
            bin_index = (1 < gap) + (2 < gap) + (4 < gap) + (8 < gap)
        else:
            bin_index = 5
        lag[bin_index] += 1
        last_seen[value] = i
    pairs = Counter(int(a == b) for a, b in zip(body, body[1:]))
    triples = Counter()
    for a, b, c in zip(body, body[1:], body[2:]):
        if a == b:
            category = 0 if b == c else 1
        elif a == c:
            category = 2
        elif b == c:
            category = 3
        else:
            category = 4
        triples[category] += 1
    return lag, pairs, triples


def named_counts(body, vocabulary):
    tokens = tuple(ch if ch in vocabulary else "\0" for ch in body)
    return tuple(Counter(zip(*(tokens[k:] for k in range(order)))) for order in (1, 2, 3))


def distinct_counts(body):
    return (Counter({len(set(body)): 1}),)


def add_counts(rows):
    totals = None
    for features in rows:
        if totals is None:
            totals = tuple(Counter() for _ in features)
        for total, counts in zip(totals, features):
            total.update(counts)
    assert totals is not None
    return totals


class Multinomials:
    """One plus-one multinomial for each feature family."""

    def __init__(self, counts, supports):
        self.centroids = []
        for family, support in zip(counts, supports):
            denominator = sum(family.values()) + support
            unseen = -math.log(denominator)
            self.centroids.append((
                {key: math.log(count + 1) + unseen for key, count in family.items()},
                unseen,
            ))

    def score(self, features):
        return math.fsum(
            count * log_prob.get(key, unseen)
            for family, (log_prob, unseen) in zip(features, self.centroids)
            for key, count in family.items()
        )


def margin(models, features):
    en, fi = models
    return fi.score(features) - en.score(features)


def predict(value):
    return (1 if value > 0 else -1) if abs(value) > TOLERANCE else 0
