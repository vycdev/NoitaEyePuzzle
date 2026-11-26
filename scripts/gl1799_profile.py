"""Same-glyph return profile and frozen likelihood for practice reader maps."""

from itertools import takewhile

import numpy as np


def common_prefix(left, right):
    return sum(1 for _ in takewhile(lambda pair: pair[0] == pair[1], zip(left, right)))


def count_profile(ciphertext, n):
    """Keep one within-body pair per shared reset prefix through its later glyph."""
    cuts = [max((common_prefix(row, earlier) for earlier in ciphertext[:j]), default=0)
            for j, row in enumerate(ciphertext)]
    length = max(map(len, ciphertext))
    equal = np.zeros(length, dtype=np.int64)
    possible = np.zeros(length, dtype=np.int64)
    for row, cut in zip(ciphertext, cuts, strict=True):
        glyphs = np.asarray(row)
        for gap in range(1, len(row)):
            start = max(0, cut - gap)
            stop = len(row) - gap
            possible[gap] += stop - start
            equal[gap] += np.count_nonzero(glyphs[start:stop] == glyphs[start + gap:])
    return dict(cuts=cuts, equal_by_gap=equal, possible_by_gap=possible,
                equal=by_residue(equal, n), possible=by_residue(possible, n))


def by_residue(values, n):
    result = np.zeros(n, dtype=values.dtype)
    np.add.at(result, np.arange(len(values)) % n, values)
    return result


def difference_distribution(maps, frequencies, n):
    """Circular autocorrelation D(r)=sum_s mass(s) mass(s+r)."""
    sites = np.asarray(maps, dtype=np.int64)
    assert sites.ndim == 2 and sites.shape[1] == len(frequencies)
    mass = np.zeros((len(sites), n))
    np.put_along_axis(mass, sites, np.broadcast_to(frequencies, sites.shape), axis=1)
    spectra = np.fft.rfft(mass, axis=1)
    differences = np.fft.irfft(spectra * spectra.conj(), n=n, axis=1)
    return np.maximum(differences, 0.0)


def score_maps(profile, maps, frequencies, n, width):
    """Conditional multinomial score. A touched path uses a uniform phase proxy."""
    differences = difference_distribution(maps, frequencies, n)
    opportunities = profile["possible_by_gap"]
    clean_step = 1 - (1 - frequencies[0]) * width / n
    untouched = by_residue(opportunities * clean_step ** np.arange(len(opportunities)), n)
    expected = untouched * differences + (profile["possible"] - untouched) / n
    supported = profile["possible"] > 0
    expected = expected[:, supported]
    probabilities = expected / expected.sum(axis=1, keepdims=True)
    return np.log(probabilities) @ profile["equal"][supported]


def conservative_rank(scores, candidate=0):
    # Count ties against the candidate, including rounding noise near an exact tie.
    return int(np.count_nonzero(scores >= scores[candidate] - 1e-10))
