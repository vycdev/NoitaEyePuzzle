"""Exact collision power under the extra difference-permutation assumption."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import comb
from time import perf_counter

from screen import OUT, P


DOSES = (2, 4, 5, 8, 12, 16, 24, 32)


def distinct_choices(values):
    counts = [1] + [0] * len(values)
    for size in Counter(values).values():
        for k in range(len(values), 0, -1):
            counts[k] += counts[k - 1] * size
    return counts


def counts_from_fibers(n, k):
    _, single, double, triple = n
    return sum(comb(double, j) * comb(triple, t) * comb(single, k - j - t) * 2**j * 3**t
               for j in range(min(double, k) + 1)
               for t in range(min(triple, k - j) + 1) if k - j - t <= single)


def exact_fiber_sizes(p, gain, sign):
    # sign=-1 gives M(t)-t; sign=+1 checks the other convention.
    diagonal = sum((3 * gain * u * u + sign) % p == 0 for u in range(p))
    unordered = (p + 1 - diagonal) // 2
    triples, remainder = divmod(unordered - diagonal, 3)
    assert remainder == 0
    singles = p - 2 * diagonal - 3 * triples
    return p - singles - diagonal - triples, singles, diagonal, triples


def census(p):
    labels = range(p)
    sign_results = {}
    for sign in (-1, 1):
        regimes = Counter()
        for gain in range(1, p):
            values = [(gain * u**3 + sign * u) % p for u in labels]
            multiplicity = Counter(values)
            fibers = tuple(sum(multiplicity[out] == i for out in labels) for i in range(4))
            assert sum(fibers) == p and fibers == exact_fiber_sizes(p, gain, sign)
            direct_pairs = {(u, v) for u, v in combinations(labels, 2) if values[u] == values[v]}
            conic_pairs = {(u, v) for u, v in combinations(labels, 2)
                           if (gain * (u * u + u * v + v * v) + sign) % p == 0}
            assert direct_pairs == conic_pairs and len(direct_pairs) == fibers[2] + 3 * fibers[3]
            no_collisions = distinct_choices(values)
            assert all(count == counts_from_fibers(fibers, k) for k, count in enumerate(no_collisions))
            affine = [((gain + sign) * x) % p for x in labels]
            affine_no_collisions = distinct_choices(affine)
            if (gain + sign) % p:
                assert affine_no_collisions == [comb(p, k) for k in range(p + 1)]
            else:
                assert affine_no_collisions == [1, p] + [0] * (p - 1)
            if p == 11:
                exhaustive = [0] * (p + 1)
                for k in range(p + 1):
                    for mask in combinations(labels, k):
                        exhaustive[k] += len({values[i] for i in mask}) == k
                assert exhaustive == no_collisions
            regimes[fibers] += 1
        sign_results[sign] = [{'fiber_counts_0_1_2_3': fibers, 'gains': count,
                               'colliding_pairs': fibers[2] + 3 * fibers[3],
                               'doses': {k: probability(p, k, fibers) for k in DOSES if k <= p}}
                              for fibers, count in sorted(regimes.items())]
    assert sign_results[-1] == sign_results[1]
    return sign_results


def probability(p, k, fibers):
    total = comb(p, k)
    fraction = Fraction(total - counts_from_fibers(fibers, k), total)
    return {'numerator': fraction.numerator, 'denominator': fraction.denominator, 'value': float(fraction)}


def main():
    start = perf_counter()
    results = {p: census(p) for p in (P, 11)}
    univariate_legal = P * (P - 1) * (P + 1)
    record = {'fields': results, 'field83_state_minus_tables': (P - 2) * univariate_legal,
              'field83_both_axes_minus_tables': (P - 2)**2 * P,
              'field11_masks': 2 * 10 * 2**11, 'seconds': perf_counter() - start}
    (OUT / 'orthomorphism.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in record.items() if key != 'fields'}, indent=2))


if __name__ == '__main__':
    main()
