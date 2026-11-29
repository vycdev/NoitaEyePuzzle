"""Measure the reset-frame signal in synthetic Separator practice sheets."""

import numpy as np

from dr2012_model import N, SPACE

PAIRS = np.triu_indices(N, 1)
BINS = (0, 8, 16, 32, 48, 64, 83, 102, 137)
HALF_LIFE = 32
VARIANCE_FLOOR = 0.25
TOP_PAIRS = 500
SHUFFLES = 199


def unique_prefixes(glyphs):
    """Each copied opening read counts once across the bodies."""
    keep = []
    prefixes = set()
    for body in glyphs:
        prefix = ()
        for glyph in body:
            prefix += (glyph,)
            keep.append(prefix not in prefixes)
            prefixes.add(prefix)
    return np.array(keep, dtype=bool)


def correlation(left, right):
    """Out[g,h,d] counts h's clock minus g's clock, modulo 83."""
    return np.fft.irfft(left[:, None, :].conj() * right[None, :, :], n=N)


class VoteTable:
    def __init__(self, glyphs):
        self.keep = unique_prefixes(glyphs)
        self.clock = np.array([t for body in glyphs for t in range(len(body))])[self.keep]
        self.weights = np.exp2(-self.clock / HALF_LIFE)
        self.residue = self.clock % N
        self.exposure = self._exposure(self.weights)
        self.variance_exposure = self._exposure(self.weights ** 2)

    def _exposure(self, weights):
        slots = np.bincount(self.residue, weights=weights, minlength=N)
        freq = np.fft.rfft(slots)[None, :]
        return correlation(freq, freq)[0, 0]

    def votes(self, glyphs):
        names = np.concatenate(glyphs)[self.keep]
        counts = np.zeros((N, N))
        np.add.at(counts, (names, self.residue), self.weights)
        freq = np.fft.rfft(counts, axis=1)
        votes = np.maximum(0, correlation(freq, freq))
        unweighted_frequency = np.bincount(names, minlength=N) / len(names)
        rate = unweighted_frequency[:, None] * unweighted_frequency[None, :]
        scores = (votes - rate[:, :, None] * self.exposure) / np.sqrt(
            rate[:, :, None] * self.variance_exposure + VARIANCE_FLOOR)
        scores[:, :, 0] = -np.inf
        return votes, scores


def control(glyphs, rng):
    return [rng.permutation(body) for body in glyphs]


def summarize(votes, scores, offsets):
    rows = scores[PAIRS]
    top = np.partition(rows, -2, axis=1)[:, -2:]
    gap = top[:, 1] - top[:, 0]
    selected = np.argsort(-gap, kind="stable")[:TOP_PAIRS]
    true = rows[np.arange(len(rows)), offsets]
    first = np.sum(rows > true[:, None] + 1e-12, axis=1) + 1
    ties = np.sum(np.abs(rows[:, 1:] - true[:, None]) <= 1e-12, axis=1)
    weights = votes[PAIRS]
    matching = weights[np.arange(len(rows)), offsets]
    total = weights.sum(axis=1)
    return dict(top_unique=int(np.count_nonzero((first[selected] == 1) & (ties[selected] == 1))),
                top_including_ties=int(np.count_nonzero(first[selected] == 1)),
                median_rank_top500=float(np.median(first[selected])),
                median_rank_all=float(np.median(first)),
                weighted_true=float(matching.sum()), weighted_total=float(total.sum()),
                top500_weighted_true=float(matching[selected].sum()),
                top500_weighted_total=float(total[selected].sum()),
                glyphs_observed=int(np.count_nonzero(np.sum(weights, axis=1) > 1e-12)))


def frame_history(case):
    """Check position of every card in the advancing frame at each read."""
    reset, sites, pull = (case["key"][name] for name in ("physical", "sites", "row"))
    assert case["key"]["advance"] == 1
    origins = np.argsort(reset)
    moved_slots = [i for i, p in enumerate(pull) if i != p]
    clean_slots = np.zeros((len(BINS) - 1, 3), dtype=int)
    clean_glyphs = set()
    never_glyphs = set()
    seen = np.zeros(N, dtype=int)
    clean_seen = np.zeros(N, dtype=int)
    for body, truth in zip(case["glyphs"], case["plain"], strict=True):
        physical, frame, swept = reset[:], reset[:], set()
        for t, (glyph, letter) in enumerate(zip(body, truth, strict=True)):
            assert all(physical[p] == frame[(p + t) % N] for p in range(N))
            coordinate = (sites[letter] + t) % N
            assert physical[sites[letter]] == frame[coordinate] == glyph
            bucket = np.searchsorted(BINS, t, side="right") - 1
            clean = origins[glyph] == coordinate
            never = origins[glyph] not in swept
            assert not never or clean
            clean_slots[bucket] += [1, clean, never]
            seen[glyph] += 1
            clean_seen[glyph] += clean
            if clean:
                clean_glyphs.add(glyph)
            if never:
                never_glyphs.add(glyph)
            physical = physical[1:] + physical[:1]
            if letter == SPACE:
                physical = [physical[p] for p in pull]
                updated = frame[:]
                for p in moved_slots:
                    i = (p + t + 1) % N
                    updated[i] = frame[(pull[p] + t + 1) % N]
                    swept.add(i)
                frame = updated
    return dict(bins=clean_slots.tolist(), ever_at_reset=len(clean_glyphs),
                never_moved_read_glyphs=len(never_glyphs), reads_per_glyph=seen.tolist(),
                at_reset_per_glyph=clean_seen.tolist())


def check_votes():
    # Check wrap, sign, clock decay and equal-prefix deduplication against literal pairs.
    glyphs = [[1] * 82 + [2, 3, 2], [1, 1, 2, 3]]
    table = VoteTable(glyphs)
    assert table.keep.tolist() == [True] * 85 + [False, False, True, True]
    votes, _ = table.votes(glyphs)
    nodes = list(zip(np.concatenate(glyphs)[table.keep], table.clock, table.weights, strict=True))
    literal = np.zeros_like(votes)
    for g, t, first in nodes:
        for h, u, second in nodes:
            literal[g, h, (u-t) % N] += first * second
    assert np.max(abs(votes - literal)) < 1e-10
    return len(nodes) ** 2
