"""Improve a structural upper witness by deterministic support-set proposals."""

from collections import Counter
import math
import time

import numpy as np
from scipy.optimize import linear_sum_assignment


class Proposer:
    def __init__(self, times, lengths, seed):
        self.p, self.q = lengths[-2:]
        self.labels = sorted(times)
        self.index = {label: i for i, label in enumerate(self.labels)}
        self.rng = np.random.default_rng(seed)
        size = len(times)
        # Each origin-label pair is represented by its distinct demand residues.
        self.required = np.zeros((self.p + self.q, size, self.q), dtype=np.int16)
        for start, n in ((0, self.p), (self.p, self.q)):
            for label, ticks in times.items():
                residues = set(t % n for t in ticks)
                column = self.index[label]
                for origin in range(n):
                    self.required[start + origin, column,
                                  [(residue + origin) % n for residue in residues]] = 1
        self.costs = np.zeros((size, size), dtype=np.int16)
        self.fits = np.zeros((self.p + self.q, size), dtype=np.int16)
        self.splits = ((0, self.p), (self.p, self.q))
        self.need_p = np.moveaxis(self.required[:self.p, :, :self.p], 2, 0).copy()
        self.need_q = np.moveaxis(self.required[self.p:, :, :self.q], 2, 0).copy()
        self.trials = 0

    def evaluate(self, cp, cq):
        self.costs[:self.p] = self.need_p[~cp].sum(axis=0, dtype=np.int16)
        self.costs[self.p:self.p + self.q] = self.need_q[~cq].sum(axis=0, dtype=np.int16)
        # Exact Hungarian projection, weighted by number of outside residues.
        self.fits[:] = self.costs[:self.p + self.q] > 0
        self.costs[:self.p + self.q] *= 3
        self.costs[:self.p + self.q] += self.fits
        rows, assigned = linear_sum_assignment(self.costs)
        self.trials += 1
        return int(self.costs[rows, assigned].sum()), assigned[:self.p + self.q]

    def occupancy(self, order):
        return [self.required[start:start + n][np.arange(n), order[start:start + n]]
                .sum(axis=0, dtype=np.int16)[:n] for start, n in self.splits]

    def search(self, limit, initial, floor, on_improvement):
        deadline = time.process_time() + limit
        best_order = np.array([self.index[label] for label in initial[-2] + initial[-1]])
        best = sum(np.count_nonzero(counts) for counts in self.occupancy(best_order))
        phases = Counter()
        restart = 0
        while time.process_time() < deadline and best > sum(floor):
            total = best - 1
            divisions = list(range(max(floor[0], total - self.q), min(self.p, total - floor[1]) + 1))
            if not divisions:
                break
            preferred = sorted(divisions, key=lambda a: (abs(a / self.p - (total - a) / self.q), a))
            cap_p = preferred[(restart // 2) % len(preferred)]
            caps = (cap_p, total - cap_p)
            if restart % 3:
                weights = self.occupancy(best_order)
                supports = [np.argsort(-(count + self.rng.random(len(count)) * 1.8))[:cap]
                            for count, cap in zip(weights, caps, strict=True)]
            else:
                supports = [self.rng.choice(n, cap, replace=False)
                            for (_, n), cap in zip(self.splits, caps, strict=True)]
            cp = np.isin(np.arange(self.p), supports[0])
            cq = np.isin(np.arange(self.q), supports[1])
            score, assigned = self.evaluate(cp, cq)
            phases[caps] += 1
            restart += 1
            for iteration in range(768):
                if time.process_time() >= deadline:
                    break
                occupancy = self.occupancy(assigned)
                width = sum(np.count_nonzero(counts) for counts in occupancy)
                if width < best:
                    best, best_order = width, assigned.copy()
                    on_improvement([self.labels[i] for i in best_order], self.trials)
                    break
                if iteration % 19 == 0:
                    candidate = []
                    for counts, cap in zip(occupancy, caps, strict=True):
                        priority = counts + self.rng.random(len(counts)) * 2.4
                        candidate.append(np.isin(np.arange(len(counts)), np.argsort(-priority)[:cap]))
                    np_, nq_ = candidate
                else:
                    np_, nq_ = cp.copy(), cq.copy()
                    toggle = np_ if self.rng.integers(2) == 0 else nq_
                    yes, no = np.flatnonzero(toggle), np.flatnonzero(~toggle)
                    if len(no):
                        toggle[self.rng.choice(yes)] = False
                        toggle[self.rng.choice(no)] = True
                new_score, new_assigned = self.evaluate(np_, nq_)
                temperature = 0.7 + 4.5 * (1.0 - (iteration % 256) / 256)
                delta = new_score - score
                if delta <= 0 or self.rng.random() < math.exp(-delta / temperature):
                    cp, cq, score, assigned = np_, nq_, new_score, new_assigned
        return {"trials": self.trials, "restarts_by_caps": [
            [*caps, count] for caps, count in sorted(phases.items())
        ]}
