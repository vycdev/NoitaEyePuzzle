"""Hierarchical local equality-event models for anonymous prefixes."""

from collections import Counter
import math

from model import Multinomials, SHAPE_SUPPORTS, add_counts, distinct_counts, margin, shape_counts


HISTORY = 7
PRIOR = 16


def canonical(body):
    classes = {}
    return bytes(classes.setdefault(value, len(classes)) for value in body)


class LocalModel:
    def __init__(self, counts):
        self.counts = counts
        self.totals = Counter()
        for key, n in counts.items():
            self.totals[key[:-1]] += n
        self.cache = {}

    def outcomes(self, context):
        if context in self.cache:
            return self.cache[context]
        num_classes = 1 + max(context)
        histories = [context + bytes([i]) for i in range(num_classes + 1)]
        if len(context) == 1:
            prior = [0.5, 0.5]
        else:
            shorter = self.outcomes(canonical(context[1:]))
            projection = [canonical(key[1:])[-1] for key in histories]
            counts = Counter(projection)
            prior = [shorter[i] / counts[i] for i in projection]
        denominator = self.totals[context] + PRIOR
        values = tuple((self.counts[key] + PRIOR * p) / denominator for key, p in zip(histories, prior))
        assert abs(sum(values) - 1.0) < 1e-12
        self.cache[context] = values
        return values


def train_local(texts):
    counts = Counter()
    for text in texts:
        for i in range(1, len(text)):
            for h in range(1, min(i, HISTORY) + 1):
                counts[canonical(text[i-h:i+1])] += 1
    return counts


def local_log_table(models):
    tables = [{}, {}]
    log_odds = {}

    def multiplier(key):
        if key not in log_odds:
            for tab, model in zip(tables, models):
                tab[key] = model.outcomes(key[:-1])[key[-1]]
            log_odds[key] = math.log(tables[1][key] / tables[0][key])
        return log_odds[key]
    return multiplier


def score_local(body, lookup):
    return math.fsum(lookup(canonical(body[max(0, i-HISTORY):i+1])) for i in range(1, len(body)))


def train_baseline(batches, width):
    baseline_counts = {
        "pooled": [add_counts(map(shape_counts, batch)) for batch in batches],
        "distinct": [add_counts(map(distinct_counts, batch)) for batch in batches],
    }
    models = {
        "pooled": [Multinomials(counts, SHAPE_SUPPORTS) for counts in baseline_counts["pooled"]],
        "distinct": [Multinomials(counts, (width,)) for counts in baseline_counts["distinct"]],
    }
    return models, baseline_counts


def score_baseline(body, models):
    return (margin(models["pooled"], shape_counts(body)),
            margin(models["distinct"], distinct_counts(body)))
