"""Exact no-double multiset shuffles by accepting a constrained proposal.

For any completed order, a proposal's denominator is the product of the
numbers of remaining occurrences except those of the previous label.
Multiplying its probability by that denominator divided by a fixed upper
bound makes the accepted probability constant across all legal orders.
"""
import math
from collections import Counter


def denominator_bound(counts):
    # Previous-label counts decrease from c-1 to zero over each label's visits.
    # The final visit has count zero and has no successor to constrain.
    residuals = sorted((i for count in counts for i in range(count)), reverse=True)
    residuals.pop()
    # Pair larger residuals with larger remaining sizes. Swapping an inversion
    # (N >= M, r >= s) increases (N-r)(M-s) over (N-s)(M-r).
    return math.prod(size - r for size, r in enumerate(reversed(residuals), 1))


class ConditionalShuffle:
    """Draw from the uniform distribution on orders with no adjacent doubles."""

    def __init__(self, word):
        histogram = sorted(Counter(word).items())
        self.labels, self.counts = zip(*histogram)
        self.width = len(word)
        self.bound = denominator_bound(self.counts)
        if self.bound <= 0:
            raise ValueError("the histogram supports no no-double ordering")

    def draw(self, rng, cap=100_000):
        for attempt in range(1, cap + 1):
            counts = list(self.counts)
            output = []
            prev = -1
            denominator = 1
            for remaining in range(self.width, 0, -1):
                available = remaining if prev < 0 else remaining - counts[prev]
                if not available:
                    break
                denominator *= available
                choice = rng.randrange(available)
                for index, count in enumerate(counts):
                    if index == prev:
                        continue
                    if choice < count:
                        break
                    choice -= count
                counts[index] -= 1
                output.append(self.labels[index])
                prev = index
            else:
                assert denominator <= self.width * self.bound
                if rng.randrange(self.width * self.bound) < denominator:
                    return output, attempt
        raise TimeoutError("constrained shuffle exhausted its proposal cap")
