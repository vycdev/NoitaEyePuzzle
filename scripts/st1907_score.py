"""An equality-only scan over the translated stencil's displacement spectrum."""

from itertools import combinations

import numpy as np

SCALE = 10**9


def spectra(n, ticks):
    """Independent uniform phase-kick approximation, differenced across bodies."""
    # Reflection and cyclic rotations of the three vertices give the same
    # differenced spectrum. Retain each distinct folded template once.
    shapes = sorted({tuple(sorted((min(a, n-a), min(b-a, n-b+a), min(b, n-b))))
                     for a, b in combinations(range(1, n), 2)})
    weights = []
    for shape in shapes:
        # Recover one set of orientations whose sum is zero modulo n.
        a, b, c = shape
        oriented = next((a, y, z) for y in (b, -b) for z in (c, -c)
                        if (a + y + z) % n == 0)
        step = np.zeros(n)
        step[0] = 1 - 3 / n
        for jump in oriented:
            step[jump % n] += 1 / n
        phase = abs(np.fft.fft(step)) ** ticks
        spectrum = np.fft.ifft(phase).real[:n//2+1]
        weights.append(spectrum)
    return shapes, np.array(weights)


class Returns:
    def __init__(self, n, lengths, forks):
        self.n, self.forks = n, tuple(forks)
        self.horizon = horizon = 101 * n // 83
        self.ticks = 2 * (horizon // 2)
        self.starts = np.cumsum((0, *lengths))
        left, right, bins = [], [], []
        for i, j, fork in forks:
            cut = fork + 1
            a = np.arange(cut, min(lengths[i], cut + horizon))
            b = np.arange(cut, min(lengths[j], cut + horizon))
            if not len(a) or not len(b):
                continue
            t, u = np.meshgrid(a, b, indexing="ij")
            rad = (u.ravel() - t.ravel()) % n
            left.extend(self.starts[i] + t.ravel())
            right.extend(self.starts[j] + u.ravel())
            bins.extend(np.minimum(rad, n - rad))
        self.left, self.right, self.bins = map(np.asarray, (left, right, bins))
        self.opportunities = np.bincount(self.bins, minlength=n//2+1)
        self.use = np.array([i for i, count in enumerate(self.opportunities)
                             if count and i > 1])
        self.shapes, weights = spectra(n, self.ticks)
        self.weights = self.normalize(weights)

    def normalize(self, weights):
        weights = weights[:, self.use].copy()
        opportunities = self.opportunities[self.use]
        weights -= (weights @ opportunities / opportunities.sum())[:, None]
        weights *= 1 / np.sqrt((weights**2) @ opportunities)[:, None]
        return np.rint(SCALE * weights).astype(np.int64)

    def counts(self, rows):
        glyphs = np.concatenate(rows)
        hits = glyphs[self.left] == glyphs[self.right]
        return np.bincount(self.bins[hits], minlength=len(self.opportunities))

    def reference(self, rows):
        counts = np.zeros_like(self.opportunities)
        opportunities = np.zeros_like(counts)
        for i, j, fork in self.forks:
            for t in range(fork+1, min(len(rows[i]), fork+1+self.horizon)):
                for u in range(fork+1, min(len(rows[j]), fork+1+self.horizon)):
                    gap = (u-t) % self.n
                    folded = min(gap, self.n-gap)
                    opportunities[folded] += 1
                    counts[folded] += rows[i][t] == rows[j][u]
        return counts, opportunities

    def score(self, counts):
        contrasts = self.weights @ counts[self.use]
        return int(contrasts.max())
