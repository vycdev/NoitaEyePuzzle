"""Uniformly unrank multiset strings with unequal neighbors and fixed boundaries."""

from collections import Counter
import ctypes
from functools import lru_cache
from itertools import combinations_with_replacement, permutations
from math import factorial, prod
from pathlib import Path


def step(histogram, m):
    remaining = list(histogram)
    remaining[m - 1] -= 1
    if m > 1:
        remaining[m - 2] += 1
    return tuple(remaining)


class SegmentOrders:
    def __init__(self, source, left, right):
        self.frequency = Counter(source)
        self.labels = tuple(sorted(self.frequency))
        self.left = left
        self.right = right
        by_count = Counter(self.frequency.values())
        self.histogram = tuple(by_count[n] for n in range(1, max(by_count) + 1))

        @lru_cache(maxsize=None)
        def suffixes(histogram, prev_m, right_m, prev_is_right):
            if not any(histogram):
                return int(not prev_is_right)
            total = 0
            for m, number in enumerate(histogram, 1):
                ordinary = number - int(prev_m == m) - int(right_m == m and not prev_is_right)
                if ordinary:
                    total += ordinary * suffixes(step(histogram, m), m - 1, right_m, False)
            if right_m and not prev_is_right:
                total += suffixes(step(histogram, right_m), right_m - 1, right_m - 1, True)
            return total

        self.suffixes = suffixes
        self.count = suffixes(self.histogram, self.frequency[left], self.frequency[right], left == right)

    def unrank(self, rank):
        assert 0 <= rank < self.count
        frequency = self.frequency.copy()
        histogram, previous, right = self.histogram, self.left, self.right
        output = []
        for _ in range(sum(frequency.values())):
            for label in self.labels:
                m = frequency[label]
                if not m or label == previous:
                    continue
                reduced = step(histogram, m)
                right_m = frequency[right] - int(label == right)
                count = self.suffixes(reduced, m - 1, right_m, label == right)
                if rank >= count:
                    rank -= count
                    continue
                output.append(label)
                previous = label
                frequency[label] -= 1
                histogram = reduced
                break
            else:
                raise ValueError("rank does not select a legal successor")
        return tuple(output)

    def draw(self, rng):
        return self.unrank(rng.randrange(self.count))


def exhaustive_control():
    cases = orders = 0
    for n in range(1, 9):
        for source in combinations_with_replacement(range(3), n):
            no_double_orders = [x for x in sorted(set(permutations(source)))
                                if all(a != b for a, b in zip(x, x[1:]))]
            for left in range(-1, 4):
                for right in range(-1, 4):
                    expected = [x for x in no_double_orders if x[0] != left and x[-1] != right]
                    sampler = SegmentOrders(source, left, right)
                    assert sampler.count == len(expected)
                    assert [sampler.unrank(k) for k in range(sampler.count)] == expected
                    cases += 1
                    orders += len(expected)
    return {"multiset_boundary_cases": cases, "ranked_orders": orders}


@lru_cache(maxsize=1)
def native_function():
    root = Path(__file__).resolve().parents[3]
    library = ctypes.CDLL(str(root / "generated/work_W129/shuffle.dylib"))
    shuffle = library.conditional_shuffle
    shuffle.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint,
                        ctypes.c_int, ctypes.c_int, ctypes.c_uint64]
    shuffle.restype = ctypes.c_uint
    return shuffle


def native_draw(source, left, right, rng):
    output = ctypes.create_string_buffer(len(source))
    proposals = native_function()(bytes(source), output, len(source), left, right, rng.getrandbits(64))
    if not proposals:
        raise TimeoutError("native segment shuffle cap")
    return output.raw, proposals


def prefix_counts(source, left, right):
    """Directly branch over labeled Fisher–Yates choices, ignoring RNG."""
    outputs = Counter()

    def visit(remaining, prefix):
        if not remaining:
            outputs[prefix] += 1
            return
        previous = prefix[-1] if prefix else left
        for i, current in enumerate(remaining):
            if current != previous and (len(remaining) != 1 or current != right):
                visit(remaining[:i] + remaining[i+1:], (*prefix, current))

    visit(source, ())
    return outputs


def native_control(rng):
    cases = 0
    for n in range(1, 7):
        for source in combinations_with_replacement(range(3), n):
            multiplicity = prod(factorial(k) for k in Counter(source).values())
            for left in range(-1, 4):
                for right in range(-1, 4):
                    oracle = SegmentOrders(source, left, right)
                    actual = prefix_counts(source, left, right)
                    assert set(actual) == {oracle.unrank(k) for k in range(oracle.count)}
                    assert all(value == multiplicity for value in actual.values())
                    cases += 1
    source, left, right = (0, 0, 1, 1, 2), 0, 2
    scores = Counter()
    attempts = 0
    for _ in range(16384):
        glyphs, count = native_draw(source, left, right, rng)
        scores[tuple(glyphs)] += 1
        attempts += count
    assert set(scores) == set(prefix_counts(source, left, right))
    expected = 16384 / len(scores)
    assert all(abs(n - expected) <= .15 * expected for n in scores.values())
    return {"prefix_cases": cases, "draws": 16384, "attempts": attempts,
            "expected_per_order": expected, "counts": sorted(scores.values())}
