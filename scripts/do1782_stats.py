"""Count fork-local glyph coincidences for the Noita puzzle."""

from collections import Counter
from itertools import product
from statistics import median

from pg1781_stats import CELLS, DRAWS, REQUIRED

MENU = tuple(product((6, 12), (1, 2)))
MAX_NULL_SMALL = 8


def cells(length_a, length_b, fork, horizon, delta, excluded_a, excluded_b):
    # Canonical A/B coordinates. Either message can supply the clock in the
    # fork window, and a coordinate pair eligible from both ends counts once.
    for a in range(max(0, -delta, fork - max(delta, 0)),
                   min(length_a, length_b - delta, fork + horizon + max(-delta, 0))):
        b = a + delta
        if a not in excluded_a and b not in excluded_b:
            yield a, b


def counts(cipher, pairs, masked, horizons=(6, 12), offsets=(-2, -1, 0, 1, 2)):
    result = {(horizon, delta): [0, 0] for horizon, delta in product(horizons, offsets)}
    for i, j, fork in pairs:
        left, right = cipher[i], cipher[j]
        for (horizon, delta), totals in result.items():
            for a, b in cells(len(left), len(right), fork, horizon, delta, masked[i], masked[j]):
                totals[0] += left[a] == right[b]
                totals[1] += 1
    return result


def audit(cipher, pairs, masked, actual):
    for (horizon, delta), tally in actual.items():
        hits = slots = 0
        for i, j, fork in pairs:
            # Independently construct the cells by anchoring the clock in
            # each message in turn, then deduplicate their union.
            candidates = set()
            for t in range(fork, fork + horizon):
                candidates.update(((t, t + delta), (t - delta, t)))
            for a, b in candidates:
                if (0 <= a < len(cipher[i]) and 0 <= b < len(cipher[j])
                        and a not in masked[i] and b not in masked[j]):
                    slots += 1
                    hits += cipher[i][a] == cipher[j][b]
        assert tally == [hits, slots]


def features(tallies):
    return [sum(tallies[horizon, delta][0] for delta in range(-radius, radius + 1) if delta)
            for horizon, radius in MENU]


def label(horizon, radius):
    return f'J{horizon}_pm{radius}'


def distribution(values):
    return dict(n=len(values), minimum=min(values), maximum=max(values),
                median=median(values), histogram=sorted(Counter(values).items()))


def grade(data, rule):
    index, cutoff = rule['menu_index'], rule['small_at_most']
    correct, null_small, distributions = {}, {}, {}
    for law, lang in CELLS:
        key = f'{law}/{lang}'
        rows = data[key]
        original = [row['values'][index] for row in rows]
        null = [row['null_values'][index] for row in rows]
        correct[key] = sum((value <= cutoff) == (law != 'C0nd') for value in original)
        null_small[key] = sum(value <= cutoff for value in null)
        distributions[key] = dict(practice=distribution(original), null=distribution(null))
    null_pool = [row['null_values'][index] for rows in data.values() for row in rows]
    return dict(correct=correct, null_small=null_small, distributions=distributions,
                pooled_null=distribution(null_pool), null_small_total=sum(null_small.values()),
                passed=(all(len(rows) == DRAWS for rows in data.values())
                        and min(correct.values()) >= REQUIRED and max(null_small.values()) <= MAX_NULL_SMALL))


def select(calibration):
    best = []
    for index, (horizon, radius) in enumerate(MENU):
        values = [row['values'][index] for rows in calibration.values() for row in rows]
        candidates = []
        for cutoff in range(min(values) - 1, max(values) + 1):
            rule = dict(menu_index=index, horizon=horizon, radius=radius, small_at_most=cutoff)
            scores = grade(calibration, rule)
            ranking = (min(scores['correct'].values()), sum(scores['correct'].values()),
                       -max(scores['null_small'].values()), -scores['null_small_total'], -index, -cutoff)
            candidates.append((ranking, rule))
        best.append(max(candidates))
    return max(best)[1], [dict(rule=rule, **grade(calibration, rule)) for _, rule in best]


def percentile(value, reference):
    hist = reference['histogram']
    below = sum(count for score, count in hist if score < value)
    equal = sum(count for score, count in hist if score == value)
    above = reference['n'] - below - equal
    return dict(below=below, equal=equal, above=above,
                midrank_percent=100 * (below + equal / 2) / reference['n'])
