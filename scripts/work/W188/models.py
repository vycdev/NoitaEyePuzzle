"""Frozen within-body short and mixed position probabilities."""

from collections import Counter
from functools import lru_cache
import math

EPSILON = 1e-10
ARMS = ("short", "mixed")


class Model:
    def __init__(self, runes, alphabet):
        self.size = len(alphabet)
        self.alphabet = alphabet
        self.joint = {}
        self.prefix = {}
        for order in (3, 6):
            counts = Counter()
            for rune in runes:
                counts.update(rune[i:i + order] for i in range(len(rune) + 1 - order))
            context_counts = Counter()
            for gram, count in counts.items():
                context_counts[gram[:-1]] += count
            self.joint[order] = counts
            self.prefix[order] = context_counts

    @lru_cache(maxsize=131072)
    def probability(self, gram):
        order = len(gram)
        return (1 + self.joint[order][gram]) / (self.size + self.prefix[order][gram[:-1]])

    def logits(self, preceding, symbol):
        p3 = self.probability(preceding[-2:] + symbol)
        p6 = self.probability(preceding + symbol) if len(preceding) == 5 else p3
        return math.log(p3), math.log((p3 + p6) / 2)

    def positions(self, body):
        return [self.logits(body[max(0, i - 5):i], body[i]) for i in range(2, len(body))]

    def short_score(self, bodies):
        return math.fsum(
            math.log(self.probability(body[i - 2:i + 1]))
            for body in bodies for i in range(2, len(body))
        )

    def predictions(self, preceding):
        by_model = zip(*(self.logits(preceding, symbol) for symbol in self.alphabet))
        return [top_letters(values, self.alphabet) for values in by_model]


def top_letters(values, alphabet):
    best = max(values)
    return [letter for letter, value in zip(alphabet, values) if best - value <= EPSILON]


def position_mask(offsets):
    value = sum(1 << offset for offset in offsets)
    return format(value, "x")


def record_scores(model, packet):
    values = [model.positions(body) for body in packet]
    return {
        "scores": [math.fsum(pos[i] for row in values for pos in row) for i in range(2)],
        "positive": [position_mask(i for i, (short, mixed) in enumerate(row, 2)
                                   if mixed - short > EPSILON) for row in values],
    }


def select(records, thresholds, denominator):
    if not records:
        return {arm: {"winners": [], "accepted": []} for arm in ARMS}
    selection = {}
    for i, arm in enumerate(ARMS):
        scores = [row["scores"][i] for row in records]
        maximum = max(scores)
        selection[arm] = {
            "winners": [j for j, score in enumerate(scores) if maximum - score <= EPSILON],
            "accepted": [j for j, score in enumerate(scores) if score / denominator >= thresholds[i]],
        }
    return selection
