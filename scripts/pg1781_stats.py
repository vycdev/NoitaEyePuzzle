"""Masked ordered-pair recurrence and the synthetic power rule."""

from collections import Counter
from itertools import groupby
from random import Random


GAPS = tuple(range(1, 13))
FEATURES = ('pooled', *(f'gap_{gap}' for gap in GAPS))
LAWS = ('L1249', 'W4', 'C0nd')
LANGUAGES = ('en', 'fi')
CELLS = tuple((law, lang) for lang in LANGUAGES for law in LAWS)
DRAWS = 40
REQUIRED = 32


def mask_frame(frame):
    lengths = frame['lengths']
    openings = [0] * len(lengths)
    for i, j, depth in frame['opening_pairs']:
        openings[i] = max(openings[i], depth)
        openings[j] = max(openings[j], depth)
    masked = [set(range(depth)) for depth in openings]
    for i, s, j, t, width in frame['planted_windows']:
        assert 0 <= s < s + width <= lengths[i] and 0 <= t < t + width <= lengths[j]
        masked[i].update(range(s, s + width))
        masked[j].update(range(t, t + width))
    return openings, masked


def pair_positions(lengths, masked):
    return [[(message, t, t + gap)
             for message, (length, excluded) in enumerate(zip(lengths, masked, strict=True))
             for t in range(length - gap) if t not in excluded and t + gap not in excluded]
            for gap in GAPS]


def repeat_types(cipher, eligible):
    counts = Counter((cipher[i][a], cipher[i][b]) for i, a, b in eligible)
    return sum(count >= 2 for count in counts.values())


def recurrence(cipher, positions):
    gaps = [repeat_types(cipher, eligible) for eligible in positions]
    return dict(zip(FEATURES, (sum(gaps), *gaps), strict=True))


def audit_counts(cipher, masked, values):
    counts = []
    for gap in GAPS:
        pairs = []
        for body, excluded in zip(cipher, masked, strict=True):
            for start, (left, right) in enumerate(zip(body, body[gap:])):
                if {start, start + gap}.isdisjoint(excluded):
                    pairs.append((left, right))
        counts.append(sum(len(list(rows)) >= 2 for _, rows in groupby(sorted(pairs))))
    assert list(values.values()) == [sum(counts), *counts]


def permuted_exterior(cipher, masked, seeds, tick):
    """Relabel each message exterior bijectively, retaining zero boundary doubles."""
    result = []
    for body, excluded, seed in zip(cipher, masked, seeds, strict=True):
        rng = Random(seed)
        order = list(range(83))
        boundary = []
        for t in range(len(body) - 1):
            if (t in excluded) != (t + 1 in excluded):
                fixed, moved = (t, t + 1) if t in excluded else (t + 1, t)
                boundary.append((body[moved], body[fixed]))
        while True:
            tick()
            rng.shuffle(order)
            if all(order[moved] != fixed for moved, fixed in boundary):
                break
        line = [glyph if t in excluded else order[glyph] for t, glyph in enumerate(body)]
        assert all(a != b for a, b in zip(line, line[1:]))
        result.append(line)
    return result


def classify(value, rule):
    return (value >= rule['cutoff']) == rule['higher_is_small']


def cell_scores(rows, rule):
    return {f'{law}/{lang}': sum(classify(value, rule) == (law != 'C0nd') for value in values)
            for (law, lang), values in rows.items()}


def calibrate(rows):
    best_by_feature = []
    for feature in FEATURES:
        cells = {cell: [row[feature] for row in rows[cell]] for cell in CELLS}
        highest = max(map(max, cells.values()))
        candidates = []
        for higher_is_small in (True, False):
            for cutoff in range(min(map(min, cells.values())), highest + 2):
                rule = dict(feature=feature, cutoff=cutoff, higher_is_small=higher_is_small)
                scores = cell_scores(cells, rule)
                candidates.append(dict(**rule, correct=scores, weakest=min(scores.values()),
                                       total=sum(scores.values())))
        best_by_feature.append(max(candidates, key=lambda row: (row['weakest'], row['total'])))
    selected = max(best_by_feature, key=lambda row: (row['weakest'], row['total']))
    return selected, best_by_feature


def placement(reference, value):
    below = sum(x < value for x in reference)
    equal = reference.count(value)
    percentile = 100 * (below + equal / 2) / len(reference)
    return dict(below=below, equal=equal, above=len(reference) - below - equal,
                percentile=percentile, inside_central_90_percent=5 <= percentile <= 95)
