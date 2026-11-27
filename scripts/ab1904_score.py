"""Cross-body near-revolution contrasts with exact integer tie handling."""

from hashlib import sha256
from itertools import accumulate, combinations, product
from math import lcm

import numpy as np

BANDS = ((80, 86), (73, 79), (87, 93))
DRAWS = 1999
BATCH = 64
ALPHA_DENOMINATOR = 20


def cuts_for(pairs, bodies):
    cuts = [0] * bodies
    for i, j, fork in pairs:
        cuts[i] = max(cuts[i], fork + 1)
        cuts[j] = max(cuts[j], fork + 1)
    return cuts


class Band:
    """Bind cross-body comparisons once and score glyph equalities in batches."""

    def __init__(self, lengths, cuts, bands=BANDS):
        self.lengths = tuple(lengths)
        self.cuts = tuple(cuts)
        starts = tuple(accumulate(lengths, initial=0))
        self.slices = [slice(a, b) for a, b in zip(starts[:-1], starts[1:], strict=True)]
        indices = [[] for _ in bands]
        for group, (low, high) in enumerate(bands):
            for i, j in combinations(range(len(lengths)), 2):
                for sign, distance in product((-1, 1), range(low, high + 1)):
                    delta = sign * distance
                    for x in range(max(cuts[i], cuts[j] - delta),
                                   min(lengths[i], lengths[j] - delta)):
                        indices[group].append((starts[i] + x, starts[j] + x + delta))
        self.indices = [np.asarray(items, dtype=np.intp).T for items in indices]
        self.opportunities = tuple(map(len, indices))
        assert all(self.opportunities)
        self.unit = lcm(2 * self.opportunities[0], *(2 * n for n in self.opportunities[1:]))
        self.weights = np.array([self.unit // self.opportunities[0],
                                 *(-self.unit // (2 * n) for n in self.opportunities[1:])],
                                dtype=np.int64)

    def flatten(self, rows):
        assert tuple(map(len, rows)) == self.lengths
        return np.concatenate(rows, dtype=np.int16).reshape(1, -1)

    def counts(self, packets):
        return np.stack([np.count_nonzero(packets[:, a] == packets[:, b], axis=1)
                         for a, b in self.indices], axis=1)

    def reference(self, rows, bands=BANDS):
        """Cell-pair brute force independent of the compiled lag opportunities."""
        pairs = [(abs(s - t), left == right)
                 for i, j in combinations(range(len(rows)), 2)
                 for s, left in enumerate(rows[i]) if s >= self.cuts[i]
                 for t, right in enumerate(rows[j]) if t >= self.cuts[j]]
        return tuple((sum(hit for gap, hit in pairs if lo <= gap <= hi),
                      sum(lo <= gap <= hi for gap, _ in pairs))
                     for lo, hi in bands)

    def null(self, packet, label, check, draws=DRAWS, n=83):
        """Uniform body bijections fixing opening glyphs, conditional on full coverage."""
        seed = int.from_bytes(sha256(label.encode()).digest(), "big")
        generator = np.random.default_rng(seed)
        movable_by_body = [np.setdiff1d(np.arange(n, dtype=np.int16),
                                         packet[0, span][:cut])
                           for span, cut in zip(self.slices, self.cuts, strict=True)]
        scores = []
        accepted = attempted = 0
        while accepted < draws:
            check()
            size = min(BATCH, draws - accepted)
            renamed = np.empty((size, packet.shape[1]), dtype=np.int16)
            for span, movable in zip(self.slices, movable_by_body, strict=True):
                mapping = np.broadcast_to(np.arange(n, dtype=np.int16), (size, n)).copy()
                source = np.broadcast_to(movable, (size, len(movable)))
                mapping[:, movable] = generator.permuted(source, axis=1)
                renamed[:, span] = mapping[:, packet[0, span]]

            covered = np.zeros((size, n), dtype=bool)
            covered[np.arange(size)[:, None], renamed] = True
            conditioned = renamed[np.all(covered, axis=1)]
            attempted += size
            accepted += len(conditioned)
            scores.extend((self.counts(conditioned) @ self.weights).tolist())
        return np.asarray(scores, dtype=np.int64), attempted

    def measure(self, rows, label, check):
        packet = self.flatten(rows)
        counts = self.counts(packet)[0]
        value = int(counts @ self.weights)
        null, attempted = self.null(packet, label, check)
        lower = int(np.count_nonzero(null < value))
        ties = int(np.count_nonzero(null == value))
        upper = DRAWS - lower - ties
        p_numerator = 1 + upper + ties
        result = dict(counts=counts.tolist(), score_units=value, score=value / self.unit,
                      null_attempted=attempted, lower=lower, ties=ties, draws=DRAWS,
                      percentile=100 * (lower + 0.5 * ties) / DRAWS,
                      upper_tail_p=p_numerator / (DRAWS + 1),
                      flag=value > 0 and p_numerator * ALPHA_DENOMINATOR <= DRAWS + 1)
        return result, null
