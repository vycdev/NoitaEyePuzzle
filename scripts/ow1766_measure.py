"""Fixed copy-map statistics and archive/holdout scoring for step 1766."""

from collections import Counter
import math
from random import Random

import numpy as np

from ow1765_measure import alignment, measure, window_arrows
from sq1764_measure import FEATURES, SCALE_FLOORS, call, margins, placement

CLASSES = ('inside', 'partial', 'unlisted', 'contaminated')
EXTRA = (
    'cycle_2_arrow_share', 'cycle_3_arrow_share', 'cycle_4plus_arrow_share',
    'path_1_arrow_share', 'path_2_3_arrow_share', 'path_4plus_arrow_share',
)
MENUS = {'six': FEATURES, 'extended': FEATURES + EXTRA}
FLOORS = {'six': SCALE_FLOORS, 'extended': SCALE_FLOORS + (.01,) * len(EXTRA)}


def classify(text, oracle, windows):
    """Audit detections after measuring them, never using the classes to select arrows."""
    for item in alignment(oracle, windows):
        a, u, b, v, width = item['window']
        offsets = [k for k in range(width) if text[a][u + k] != text[b][v + k]]
        overlaps = item['matches']
        if any(match['overlap'] == width for match in overlaps):
            geometric = 'subset'
        else:
            geometric = 'overlap' if overlaps else 'unmatched'
        kind = {'subset': 'inside', 'overlap': 'partial', 'unmatched': 'unlisted'}[geometric]
        yield dict(window=item['window'], geometric=geometric,
                   kind='contaminated' if offsets else kind, unequal_offsets=offsets)


def class_counts(details):
    seen = Counter(item['kind'] for item in details)
    return {kind: seen[kind] for kind in CLASSES}


def stats(cipher, windows):
    values = measure(cipher, windows)
    cycles, paths = values['cycle_lengths'], values['path_lengths']
    divisor = max(1, values['arrows'])
    bins = (
        2 * cycles.get(2, 0), 3 * cycles.get(3, 0),
        sum(k * v for k, v in cycles.items() if k >= 4),
        paths.get(1, 0), 2 * paths.get(2, 0) + 3 * paths.get(3, 0),
        sum(k * v for k, v in paths.items() if k >= 4),
    )
    assert sum(bins) + values['fixed'] == values['arrows']
    return dict(values, **{name: count / divisor for name, count in zip(EXTRA, bins, strict=True)})


def vector(values, menu):
    return [values[name] for name in MENUS[menu]]


def fit(left, right, menu):
    """Step 1764 LDA with the row count and feature floors exposed."""
    assert left.shape == right.shape and left.shape[1] == len(MENUS[menu])
    means = left.mean(axis=0), right.mean(axis=0)
    residuals = np.concatenate((left - means[0], right - means[1]), axis=0)
    cov = residuals.T @ residuals / (len(residuals) - 2)
    diagonal = np.diag(cov)
    stable = .5 * cov + np.diag(np.maximum(diagonal, np.square(FLOORS[menu])) - .5 * diagonal)
    weight = np.linalg.solve(stable, means[1] - means[0])
    return dict(weight=weight.tolist(), midpoint=((means[0] + means[1]) / 2).tolist(),
                means=[avg.tolist() for avg in means])


def counts(predictions, law):
    correct = predictions.count(law)
    abstain = predictions.count(None)
    return dict(correct=correct, wrong=len(predictions) - correct - abstain, abstain=abstain)


def tallies(cells):
    return {language: {law: counts(calls, law) for law, calls in laws.items()}
            for language, laws in cells.items()}


def passed(tallied):
    return all(cell['correct'] >= 16 and cell['wrong'] <= 4
               for laws in tallied.values() for cell in laws.values())


def perturb(windows, lengths, error, mode, seed_for_window):
    """Use the same random endpoint directions at every error magnitude."""
    result, clipped = [], 0
    for index, (i, s, j, t, width) in enumerate(windows):
        if mode == 'extend':
            left, right = -1, 1
        elif mode == 'cut':
            left, right = 1, -1
        else:
            assert mode == 'mix'
            rng = Random(seed_for_window(index))
            left, right = (rng.choice((-1, 1)) for _ in range(2))
        start = max(left * error, -s, -t)
        stop = min(width + right * error, lengths[i] - s, lengths[j] - t)
        clipped += (start != left * error) + (stop != width + right * error)
        assert stop > start
        result.append((i, s + start, j, t + start, stop - start))
    return result, clipped


def shape_conflicts(cipher, windows):
    conflicts = 0
    for window in windows:
        arrows = window_arrows(cipher, window)
        conflicts += len(arrows) != len(dict(arrows)) or len(arrows) != len({y for _, y in arrows})
    return conflicts


def eye_rank(values, samples, model, pair, menu):
    target = np.array(vector(values, menu))
    margin = float(margins(target, model))
    chosen = call(margin, pair)
    ranks = {}
    for law, sample in zip(pair, samples, strict=True):
        raw = {name: placement(sample[:, i], target[i])['percentile']
               for i, name in enumerate(MENUS[menu])}
        ranks[law] = dict(margin=placement(margins(sample, model), margin),
                          feature_percentiles=raw)
    qualifies = None
    if chosen is not None:
        other = pair[1] if chosen == pair[0] else pair[0]
        tail = 'lower_tail' if chosen == pair[0] else 'upper_tail'
        if ranks[chosen]['margin']['two_sided'] > .10 and ranks[other]['margin'][tail] <= .10:
            qualifies = chosen
    return dict(call=chosen, margin=margin, ranks=ranks, qualifies=qualifies)


def check_score(values, model, menu, score):
    replay = math.fsum((value - center) * weight for value, center, weight in zip(
        vector(values, menu), model['midpoint'], model['weight'], strict=True))
    assert math.isclose(replay, score, rel_tol=1e-12, abs_tol=1e-12)
