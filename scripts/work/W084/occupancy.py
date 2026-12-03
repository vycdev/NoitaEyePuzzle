"""Finite opening-slot occupancy and exact fork-depth bounds."""
from __future__ import annotations

from collections import Counter
import functools
from fractions import Fraction
import itertools
import math


def partition_counts(entries):
    """Count set partitions of bank indices by their sorted block sizes."""
    counts = Counter()

    def visit(sizes, left):
        if left == 0:
            counts[tuple(sorted(sizes))] += 1
            return
        for i in range(len(sizes)):
            sizes[i] += 1
            visit(sizes, left - 1)
            sizes[i] -= 1
        visit(sizes + [1], left - 1)

    visit([], entries)
    return counts


@functools.lru_cache(maxsize=None)
def opening_count(weights, bodies=9):
    """Weighted assignments to categories with at least two occupancies >= 3."""
    paths = Counter({(0, 0): 1})
    for weight in weights:
        next_paths = Counter()
        for (used, rich), ways in paths.items():
            avail = bodies - used
            for added in range(avail + 1):
                cell = (used + added, min(2, rich + (added >= 3)))
                next_paths[cell] += ways * math.comb(avail, added) * weight ** added
        paths = next_paths
    assert sum(paths[bodies, rich] for rich in range(3)) == sum(weights) ** bodies
    return paths[bodies, 2]


def opening_probability(glyphs=83):
    partitions = partition_counts(4)
    assert sum(partitions.values()) == 15
    slot_words = [glyphs * (glyphs - 1) ** (width - 1) for width in (3, 5, 11)]
    num = union_num = total = 0
    triple_pairs = math.comb(9, 3) * math.comb(6, 3) // 2
    for patterns in itertools.product(partitions, repeat=3):
        ways = math.prod(
            partitions[pattern] * math.prod(range(words - len(pattern) + 1, words + 1))
            for pattern, words in zip(patterns, slot_words)
        )
        weights = tuple(sorted(math.prod(w) for w in itertools.product(*patterns)))
        assert sum(weights) == 64
        num += ways * opening_count(weights)
        third = sum(w ** 3 for w in weights)
        sixth = sum(w ** 6 for w in weights)
        union_num += ways * triple_pairs * (third ** 2 - sixth) * 64 ** 3
        total += ways
    assert total == math.prod(words ** 4 for words in slot_words)
    denominator = total * 64 ** 9
    return Fraction(num, denominator), Fraction(union_num, denominator)


def same_then_fork(glyphs, matches):
    """Exact prefix length for two iid no-double words, before the word end."""
    return Fraction(glyphs - 2, glyphs * (glyphs - 1) ** matches)


def fork_bounds():
    pairs = math.comb(4, 2)
    at20 = same_then_fork(83, 1)
    at24 = same_then_fork(83, 5)
    return {"at20": pairs * at20, "at24": pairs * at24,
            "both": pairs * (pairs - 1) * at20 * at24}


def binomial_at_least(n, k, prob):
    """Upper tail from its first term using the ratio of successive terms."""
    if k <= 0 or prob >= 1:
        return 1.0
    if prob <= 0 or k > n:
        return 0.0
    log_term = (
        math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
        + k * math.log(prob) + (n - k) * math.log1p(-prob)
    )
    ratio = prob / (1 - prob)
    terms = [math.exp(log_term)]
    for j in range(k, n):
        candidate = terms[-1] * (n - j) / (j + 1) * ratio
        if not candidate:
            break
        terms.append(candidate)
    return min(1.0, math.fsum(terms))


def acceptance_lower(n, k, alpha=0.005):
    """One-sided Clopper-Pearson lower limit, solving P_p(X >= k) = alpha."""
    if not k:
        return 0.0
    lo = 0.0
    hi = k / n
    for _ in range(54):
        mid = (lo + hi) / 2
        if binomial_at_least(n, k, mid) < alpha:
            lo = mid
        else:
            hi = mid
    return lo


def exact_record(value):
    return {"numerator": value.numerator, "denominator": value.denominator,
            "decimal": float(value)}


def tiny_controls():
    occupancy_checks = 0
    for weights in [(1, 1), (2, 1), (1, 1, 1), (1, 2, 3), (3, 3)]:
        choices = [c for c, w in enumerate(weights) for _ in range(w)]
        n = 6
        brute = sum(sum(v >= 3 for v in Counter(assignment).values()) >= 2
                    for assignment in itertools.product(choices, repeat=n))
        assert opening_count(tuple(sorted(weights)), n) == brute
        occupancy_checks += len(choices) ** n

    words = [word for word in itertools.product(range(3), repeat=3)
             if all(x != y for x, y in zip(word, word[1:]))]
    pairs = list(itertools.combinations(range(4), 2))
    events = list(itertools.permutations(pairs, 2))
    event_counts = Counter()
    union_hits = 0
    for bank in itertools.product(words, repeat=4):
        hit = False
        for event in events:
            (i, j), (k, m) = event
            if (bank[i][0] == bank[j][0] and bank[i][1] != bank[j][1]
                    and bank[k][:2] == bank[m][:2] and bank[k][2] != bank[m][2]):
                event_counts[event] += 1
                hit = True
        union_hits += hit
    expected = same_then_fork(3, 1) * same_then_fork(3, 2)
    assert len(event_counts) == len(events)
    assert all(Fraction(v, len(words) ** 4) == expected for v in event_counts.values())
    assert union_hits <= sum(event_counts.values())

    # Known exact binomial identities, including the all-success lower bound.
    assert abs(binomial_at_least(8, 4, .5) - 163 / 256) < 1e-14
    assert abs(acceptance_lower(10, 10) - .005 ** .1) < 1e-14
    return {"weighted_toy_assignments": occupancy_checks,
            "toy_fork_banks": len(words) ** 4,
            "toy_ordered_bank_pair_events": len(events)}


def main():
    exact, bound = opening_probability()
    assert exact <= bound
    return {"exact_opening": exact_record(exact), "opening_union_bound": exact_record(bound),
            "three_uniform_profiles_opening": exact_record(Fraction(
                opening_count((1, 1, 1)), 3 ** 9)),
            "fourth_bank_fork_union_bounds": {
                name: exact_record(p) for name, p in fork_bounds().items()},
            "tiny_controls": tiny_controls()}
