"""Finite exact-law check and concentrated W323 plant sampler benchmark."""
import itertools
from collections import Counter
from fractions import Fraction
from math import factorial, prod
from random import Random
from time import perf_counter

from conditional import ConditionalShuffle, denominator_bound
from screen import BAG_COUNTS, census, make_pair, metric, utc, write_json
from verify import direct


def law_checks():
    sizes = Counter()
    legal = Counter()
    for alphabet in (2, 3):
        for n in range(1, 9):
            for word in itertools.product(range(alphabet), repeat=n):
                if any(a == b for a, b in zip(word, word[1:])):
                    continue
                total = Counter(word)
                counts = tuple(sorted(total.values()))
                mutable = total.copy()
                probability = Fraction(1)
                denominator = 1
                prior = None
                for index, glyph in enumerate(word):
                    available = sum(c for a, c in mutable.items() if a != prior)
                    probability *= Fraction(mutable[glyph], available)
                    denominator *= available
                    assert mutable[glyph] > 0 and index < n
                    mutable[glyph] -= 1
                    prior = glyph
                bound = n * denominator_bound(counts)
                assert 0 < denominator <= bound
                actual = probability * Fraction(denominator, bound)
                expected = Fraction(prod(map(factorial, counts)), bound)
                assert actual == expected
                legal[n, counts] += 1
                sizes[alphabet] += 1
    return {"legal_orders_by_alphabet": dict(sizes), "count_profiles": len(legal)}


def reserve_check():
    word, _, _ = make_pair(8, BAG_COUNTS[-1])
    sampler = ConditionalShuffle(word)
    rng = Random("W323|reserve|8|19")
    histogram = sorted(word)
    attempts = 0
    identities = 0
    scores = Counter()
    for _ in range(399):
        sample, count = sampler.draw(rng)
        attempts += count
        assert sorted(sample) == histogram and all(a != b for a, b in zip(sample, sample[1:]))
        outcomes = [state for _, state in direct(sample)]
        score = (outcomes.count("literal"), outcomes.count("reordered"))
        assert score == metric(census(sample)[2])
        scores[score] += 1
        identities += sample == word
    return {"draws": 399, "attempts": attempts, "identities": identities,
            "scores": [[*score, count] for score, count in sorted(scores.items())]}


def main():
    start = utc()
    t0 = perf_counter()
    report = {"law": law_checks(), "reserve": reserve_check(), "seconds": perf_counter() - t0,
              "utc_start": start, "utc_end": utc()}
    write_json("sampler_qualification.json", report)
    print(report)


if __name__ == "__main__":
    main()
