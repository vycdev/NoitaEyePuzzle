"""Exact opportunity counts for opposite projected gaps on repeat-free tapes."""

from functools import lru_cache

import numpy as np


class Opportunities:
    def __init__(self, maximum_length):
        # State indexes are last absolute symbol (blank, A, B) and used A/B counts.
        bound = (maximum_length + 1) // 2 + 1
        shape = (3, bound, bound)
        counts = np.zeros(shape, dtype=object)
        counts[0, 0, 0] = 1
        marks = np.zeros(shape, dtype=object)
        self.placements = [counts.sum(axis=0)]
        self.adjacent = [marks.sum(axis=0)]
        for _ in range(maximum_length):
            blank, a_end, b_end = counts
            m_blank, m_a, m_b = marks
            next_counts = np.zeros(shape, dtype=object)
            next_marks = np.zeros(shape, dtype=object)
            next_counts[0] = blank + a_end + b_end
            next_counts[1, 1:, :] = (blank + b_end)[:-1, :]
            next_counts[2, :, 1:] = (blank + a_end)[:, :-1]
            next_marks[0] = m_blank + m_a + m_b
            next_marks[1, 1:, :] = (m_blank + m_b + b_end)[:-1, :]
            next_marks[2, :, 1:] = (m_blank + m_a + a_end)[:, :-1]
            counts, marks = next_counts, next_marks
            self.placements.append(counts.sum(axis=0))
            self.adjacent.append(marks.sum(axis=0))

    @lru_cache(maxsize=None)
    def bins(self, length, a, b):
        """Count tape and marked-event pairs in each bin by contraction/insertion."""
        if not a or not b:
            return (0,) * 32
        small = range(length, max(1, length - 31), -1)
        exact = [self.adjacent[n][a, b] for n in small]
        exact.extend([0] * (31 - len(exact)))
        tail = sum(self.adjacent[n][a, b] for n in range(2, length - 30))
        return (*exact, tail)

    @lru_cache(maxsize=None)
    def probability(self, length, a, b):
        counts = self.bins(length, a, b)
        total = sum(counts)
        if total == 0:
            # A row with no opposite events has zero score in both selectors.
            return np.zeros(32)
        return np.array([x / total for x in counts])
