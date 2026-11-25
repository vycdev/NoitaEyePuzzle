"""Ciphertext-only measurements and the frozen SQWIDTH pair rule."""

from collections import Counter
from itertools import combinations
import math

import numpy as np

from cr1413_common import definitions
from ct1761_measure import ROOT, direct_maps, square_measure, trim

TRIM = (9, 9)
FEATURES = (
    'failed_square_share', 'fixed_arrow_share', 'nontrivial_cycle_arrow_share',
    'open_path_join_share', 'mean_retained_glyphs', 'defined_squares_per_window_pair',
)
SCALE_FLOORS = (.10, .01, .01, .03, .5, .05)
LANGUAGES = ('en', 'fi')
LAWS = ('L1249', 'W4', 'W8', 'free')
PAIRS = tuple(pair for pair in combinations(LAWS, 2) if pair != ('W8', 'free'))
SHAPE = dict(math=math)
definitions(ROOT / 'scripts/cb1252_common.py', {'shape'}, SHAPE)


def measure(cipher, maximal):
    windows = trim(maximal, *TRIM)
    rows = [dict(row['arrows']) for row in direct_maps(cipher, windows)]
    shapes = [SHAPE['shape'](row) for row in rows]
    cycles = Counter(length for shape in shapes for length in shape['cycle_lengths'])
    paths = Counter(length for shape in shapes for length in shape['chain_lengths'])
    arrows = sum(map(len, rows))
    assert arrows == sum(length * count for length, count in (cycles + paths).items())
    retained = [window[-1] for window in windows]
    squares = square_measure(cipher, windows)
    return dict(
        failed=squares['failed'], defined=squares['defined'], arrows=arrows,
        fixed=cycles[1], cycle_lengths=dict(cycles), path_lengths=dict(paths),
        windows=len(windows), retained_lengths=retained, retained_glyphs=sum(retained),
        failed_square_share=squares['failed'] / max(1, squares['defined']),
        fixed_arrow_share=cycles[1] / max(1, arrows),
        nontrivial_cycle_arrow_share=sum(k * v for k, v in cycles.items() if k > 1) / max(1, arrows),
        open_path_join_share=sum((k - 1) * v for k, v in paths.items()) / max(1, arrows),
        mean_retained_glyphs=sum(retained) / max(1, len(retained)),
        defined_squares_per_window_pair=squares['defined'] / max(1, math.comb(len(windows), 2)),
    )


def vector(stats):
    return [stats[name] for name in FEATURES]


def vectors(rows, language, law):
    return np.array([vector(row['stats']) for row in rows
                     if (row['language'], row['law']) == (language, law)])


def fit(left, right):
    """Equal-prior linear discriminant with fixed diagonal shrinkage and floors."""
    assert left.shape == right.shape == (40, len(FEATURES))
    means = left.mean(axis=0), right.mean(axis=0)
    residuals = np.concatenate((left - means[0], right - means[1]), axis=0)
    cov = residuals.T @ residuals / (len(residuals) - 2)
    diagonal = np.diag(cov)
    stable = .5 * cov + np.diag(np.maximum(diagonal, np.square(SCALE_FLOORS)) - .5 * diagonal)
    weight = np.linalg.solve(stable, means[1] - means[0])
    return dict(weight=weight.tolist(), midpoint=((means[0] + means[1]) / 2).tolist(),
                means=[mean.tolist() for mean in means])


def margins(data, model):
    return (data - model['midpoint']) @ model['weight']


def call(score, pair):
    if score < -1e-12:
        return pair[0]
    if score > 1e-12:
        return pair[1]
    return None


def pilot(calibration, holdout):
    results = []
    for pair in PAIRS:
        by_language = {}
        for lang in LANGUAGES:
            model = fit(*(vectors(calibration, lang, law) for law in pair))
            by_law = {}
            for law in pair:
                scores = margins(vectors(holdout, lang, law), model)
                assert scores.shape == (10,)
                calls = [call(score, pair) for score in scores]
                wrong_law = next(other for other in pair if other != law)
                by_law[law] = dict(correct=calls.count(law), wrong=calls.count(wrong_law),
                                   abstain=calls.count(None), calls=calls, margins=scores.tolist())
            by_language[lang] = dict(model=model, laws=by_law)
        powered = all(t['correct'] >= 8 and t['wrong'] <= 2
                      for row in by_language.values() for t in row['laws'].values())
        results.append(dict(pair=list(pair), powered=powered, languages=by_language))
    return results


def placement(sample, target):
    below = int(np.count_nonzero(sample < target))
    above = int(np.count_nonzero(sample > target))
    tied = len(sample) - below - above
    lower = (1 + below + tied) / (len(sample) + 1)
    upper = (1 + above + tied) / (len(sample) + 1)
    return dict(percentile=100 * (below + tied / 2) / len(sample),
                lower_tail=lower, upper_tail=upper, two_sided=min(1, 2 * min(lower, upper)))


def eye_placements(stats, calibration, pairs):
    values = np.array(vector(stats))
    raw_ranks = {language: {} for language in LANGUAGES}
    comparisons = []
    for result in pairs:
        if not result['powered']:
            continue
        pair = result['pair']
        by_language = {}
        for lang in LANGUAGES:
            model = result['languages'][lang]['model']
            score = float(margins(values, model))
            chosen = call(score, pair)
            ranks = {}
            for law in pair:
                cal = vectors(calibration, lang, law)
                raw_ranks[lang][law] = {name: placement(cal[:, i], values[i])['percentile']
                                        for i, name in enumerate(FEATURES)}
                ranks[law] = placement(margins(cal, model), score)
            separated = None
            if (chosen == pair[0] and ranks[pair[1]]['lower_tail'] <= .10
                    or chosen == pair[1] and ranks[pair[0]]['upper_tail'] <= .10):
                if ranks[chosen]['two_sided'] > .10:
                    separated = chosen
            by_language[lang] = dict(margin=score, ranks=ranks, nearest=chosen, separates_for=separated)
        winners = {row['separates_for'] for row in by_language.values()}
        comparisons.append(dict(pair=pair, languages=by_language,
                                separates_for=next(iter(winners)) if len(winners) == 1 else None))
    return dict(feature_percentiles=raw_ranks, comparisons=comparisons)
