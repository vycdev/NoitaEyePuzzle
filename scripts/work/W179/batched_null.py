"""Exact conditional suffix samplers for rare synthetic no-double shuffles."""

from itertools import combinations, permutations
from math import comb
from random import Random

import numpy as np

from screen import LENGTHS, NAMES, NICKNAMES

CAP = 2_097_152
BATCH = 8192


class PeakPlacements:
    """Uniform independent-set placements of one repeated glyph on movable cells."""

    def __init__(self, row, movable):
        labels, counts = np.unique(row[movable], return_counts=True)
        i = int(counts.argmax())
        self.label = labels[i]
        self.copies = int(counts[i])
        movable_set = set(movable)
        allowed = [i for i, t in enumerate(movable) if all(
            neighbor in movable_set or row[neighbor] != self.label
            for neighbor in (t - 1, t + 1) if 0 <= neighbor < len(row)
        )]
        self.allowed = allowed
        self.following = [
            j + 2 if j + 1 < len(allowed) and movable[allowed[j + 1]] == movable[i] + 1 else j + 1
            for j, i in enumerate(allowed)
        ]
        self.ways = [[1] + [0] * self.copies for _ in range(len(allowed) + 1)]
        for j in reversed(range(len(allowed))):
            for count in range(1, self.copies + 1):
                self.ways[j][count] = (self.ways[j + 1][count]
                                        + self.ways[self.following[j]][count - 1])
        self.total = self.ways[0][self.copies]
        assert self.total > 0
        self.worthwhile = comb(len(movable), self.copies) >= 4 * self.total
        self.rest = row[movable][row[movable] != self.label]

    def placement(self, rank):
        count = self.copies
        j = 0
        occupied = []
        while count:
            skipping = self.ways[j + 1][count]
            if rank < skipping:
                j += 1
                continue
            rank -= skipping
            occupied.append(self.allowed[j])
            j = self.following[j]
            count -= 1
        assert rank == 0
        return occupied

    def batch(self, rng, ranks, size, n):
        where = np.ones((size, n), dtype=bool)
        positions = [self.placement(ranks.randrange(self.total)) for _ in range(size)]
        where[np.arange(size)[:, None], positions] = False
        proposals = np.full((size, n), self.label, dtype=self.rest.dtype)
        proposals[where] = rng.permuted(np.broadcast_to(self.rest, (size, len(self.rest))),
                                        axis=1).reshape(-1)
        return proposals


def body_draws(row, movable, rng, draws, cap=CAP, condition_peak=False):
    results = np.empty((draws, len(row)), dtype=row.dtype)
    attempts = np.zeros(draws, dtype=np.int64)
    unresolved = draws
    skipped = 0
    size = 128
    peak = PeakPlacements(row, movable) if condition_peak else None
    ranks = Random(int(rng.bit_generator.random_raw())) if peak and peak.worthwhile else None
    while unresolved:
        candidates = np.broadcast_to(row, (size, len(row))).copy()
        if ranks is None:
            candidates[:, movable] = rng.permuted(candidates[:, movable], axis=1)
        else:
            candidates[:, movable] = peak.batch(rng, ranks, size, len(movable))
        accepted = np.flatnonzero((candidates[:, :-1] != candidates[:, 1:]).all(axis=1))
        take = min(unresolved, len(accepted))
        if not take:
            skipped += size
            if skipped >= cap:
                raise RuntimeError("batched suffix cap")
            size = min(size * 2, BATCH)
            continue
        indices = accepted[:take]
        gaps = np.diff(np.append(-skipped - 1, indices))
        if gaps.max() > cap:
            raise RuntimeError("batched suffix cap")
        start = draws - unresolved
        results[start:start + take] = candidates[indices]
        attempts[start:start + take] = gaps
        unresolved -= take
        skipped = size - 1 - int(indices[-1])
        size = min(BATCH, max(128, int(unresolved / take * size * 1.15)))
    return results, attempts


def batched_suffix(packet, geometry, rng, draws, condition_peak=False):
    outputs = np.broadcast_to(packet, (draws, *packet.shape)).copy()
    attempts = np.zeros((draws, len(NAMES)), dtype=np.int64)
    for i, (n, rows) in enumerate(zip(LENGTHS, geometry.movable)):
        try:
            outputs[:, i, :n], attempts[:, i] = body_draws(
                packet[i, :n], rows, rng, draws, condition_peak=condition_peak)
        except RuntimeError as err:
            raise RuntimeError(f"{err}: {NICKNAMES[i]}") from err
    return outputs, attempts


def conditioned_suffix(packet, geometry, rng, draws):
    return batched_suffix(packet, geometry, rng, draws, condition_peak=True)


def self_check():
    body = np.array([3, 0, 1, 0, 2, 1, 3, 3, 0, 2, 3, 2, 1, 0])
    # Keep both boundaries and two interior anchor cells fixed.
    body[7] = 4
    positions = np.array([i for i in range(len(body)) if i not in (0, 6, 8, 13)])
    for seed in range(12):
        test, attempts = body_draws(body, positions, np.random.default_rng(seed), 40)
        rng = np.random.default_rng(seed)
        for expected, gap in zip(test, attempts):
            rejected = 0
            while True:
                candidate = body.copy()
                candidate[positions] = rng.permutation(body[positions])
                if all(a != b for a, b in zip(candidate, candidate[1:])):
                    break
                rejected += 1
            assert np.array_equal(candidate, expected)
            assert gap == rejected + 1
    return 12 * 40


def peak_oracle():
    cases = (
        ([3, 0, 1, 0, 2, 0, 3, 0, 4], (1, 2, 3, 4, 5, 6, 7)),
        ([0, 1, 0, 1, 0, 1, 0], (1, 2, 3, 4, 5)),
        ([0, 1, 2, 0, 1, 0, 1, 3, 0], (1, 2, 4, 5, 6, 7)),
    )
    across = 0
    for data, indices in cases:
        body = np.array(data)
        movable = np.array(indices)
        peak = PeakPlacements(body, movable)
        proposed = {tuple(peak.placement(r)) for r in range(peak.total)}
        brute = {}
        for subset in combinations(range(len(movable)), peak.copies):
            occupied = ({int(movable[i]) for i in subset}
                        | {i for i, v in enumerate(body) if i not in indices and v == peak.label})
            if not any(t + 1 in occupied for t in occupied):
                brute[subset] = set()
        assert proposed == set(brute)
        for residual in set(permutations(peak.rest.tolist())):
            for subset in proposed:
                row = body.tolist()
                fill = iter(residual)
                for i, t in enumerate(indices):
                    row[t] = int(peak.label) if i in subset else next(fill)
                if all(a != b for a, b in zip(row, row[1:])):
                    brute[subset].add(tuple(row))
        brute_packets = set()
        for drawn in set(permutations(body[movable].tolist())):
            replay = body.copy()
            replay[movable] = drawn
            if all(a != b for a, b in zip(replay, replay[1:])):
                brute_packets.add(tuple(replay))
        assert set().union(*brute.values()) == brute_packets
        drawn, _ = body_draws(body, movable, np.random.default_rng(179), 128,
                              condition_peak=True)
        assert set(map(tuple, drawn)) <= brute_packets
        across += len(brute_packets)
    return across


if __name__ == "__main__":
    print({"exact_scalar_first_accept_replays": self_check(),
           "exhaustive_anchored_no_double_packets": peak_oracle()})
