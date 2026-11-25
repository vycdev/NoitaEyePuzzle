"""Measure observed maps from planted or detected copy windows."""

from collections import Counter
import math

import numpy as np

from ct1761_measure import SQUARE_1164, SQUARE_1252, trim
from sq1764_measure import FEATURES, SCALE_FLOORS, SHAPE, TRIM


def oracle_windows(packet, key, planted):
    """Verify planted spans and their maps via forward pushes of glyph positions."""
    cipher, readers, n = (packet[k] for k in ('ciphertext', 'sites', 'n'))
    reset, rows, text = (key[k] for k in ('q', 'T', 'plaintext'))
    pushes = []
    for row in rows:
        push = [None] * n
        for new, old in enumerate(row):
            push[(old + 1) % n] = new
        assert None not in push
        pushes.append(push)
    origin = [reset.index(glyph) for glyph in range(n)]
    paths = []
    for body, glyphs in zip(text, cipher, strict=True):
        positions = [origin]
        for letter, glyph in zip(body, glyphs, strict=True):
            assert positions[-1][glyph] == readers[letter]
            positions.append([pushes[letter][slot] for slot in positions[-1]])
        paths.append(positions)
    checked = []
    for window in planted:
        i, s, j, t, width = window
        assert 0 <= i < j < len(text) and width > 0
        assert 0 <= s <= len(text[i]) - width and 0 <= t <= len(text[j]) - width
        assert text[i][s:s + width] == text[j][t:t + width]
        # A common sequence of moves preserves the full relabelling from the
        # two decks at the start. Use only the glyph pairs actually observed.
        assert all(paths[i][s][x] == paths[j][t][y]
                   for x, y in window_arrows(cipher, window))
        checked.append(tuple(window))
    assert len(checked) == len(set(checked))
    return checked


def window_arrows(cipher, window):
    i, s, j, t, width = window
    return set(zip(cipher[i][s:s + width], cipher[j][t:t + width], strict=True))


def alignment(oracle, trimmed):
    """Record same-diagonal overlap and overhangs for each detected window."""
    rows = []
    for a, u, b, v, count in trimmed:
        matches = []
        for index, (i, s, j, t, width) in enumerate(oracle):
            if (i, j, t - s) == (a, b, v - u):
                overlap = min(s + width, u + count) - max(s, u)
                if overlap > 0:
                    left = max(0, s - u)
                    right = max(0, u + count - s - width)
                    assert overlap == count - left - right
                    matches.append(dict(oracle=index, overlap=overlap, overhang=[left, right]))
        rows.append(dict(window=[a, u, b, v, count], matches=matches))
    return rows


def measure(cipher, windows):
    maps = []
    for index, window in enumerate(windows):
        observed = sorted(window_arrows(cipher, window))
        assert len(observed) == len(dict(observed)) == len({y for _, y in observed})
        maps.append(dict(id=index, arrows=observed))
    shapes = [SHAPE['shape'](dict(row['arrows'])) for row in maps]
    cycles = Counter(length for shape in shapes for length in shape['cycle_lengths'])
    paths = Counter(length for shape in shapes for length in shape['chain_lengths'])
    arrows = sum(len(row['arrows']) for row in maps)
    assert arrows == sum(length * count for length, count in (cycles + paths).items())
    squares = SQUARE_1252['squares'](maps)
    check = SQUARE_1164['count'](maps)
    assert (squares['failed'], squares['defined']) == (check['failures'], check['comparisons'])
    assert [(w['maps'], w['x'], w['fg'], w['gf']) for w in squares['failures']] == [
        ([w['i'], w['j']], w['x'], w['f_g_x'], w['g_f_x']) for w in check['witnesses']]
    retained = [window[-1] for window in windows]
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


def fit(left, right):
    """The 1764 equal-prior discriminant with the sample size exposed."""
    assert left.shape == right.shape and left.shape[1] == len(FEATURES)
    means = left.mean(axis=0), right.mean(axis=0)
    residuals = np.concatenate((left - means[0], right - means[1]), axis=0)
    cov = residuals.T @ residuals / (len(residuals) - 2)
    diagonal = np.diag(cov)
    stable = .5 * cov + np.diag(np.maximum(diagonal, np.square(SCALE_FLOORS)) - .5 * diagonal)
    weight = np.linalg.solve(stable, means[1] - means[0])
    return dict(weight=weight.tolist(), midpoint=((means[0] + means[1]) / 2).tolist(),
                means=[mean.tolist() for mean in means])

def arm_windows(oracle, maximal):
    return {'A': oracle, 'B': trim(oracle, *TRIM), 'C': trim(maximal, *TRIM)}
