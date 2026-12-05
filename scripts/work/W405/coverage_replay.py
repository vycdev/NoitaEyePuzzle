"""Independent inclusion–exclusion for modified layouts and rate coupling."""

from collections import Counter
from functools import lru_cache
from itertools import chain, product
from math import comb, fsum, prod

from replay import ALL, RATES, weight


@lru_cache(maxsize=16384)
def no_hit(sizes, omitted, start, rate, widths):
    pairs = tuple(product(range(2), repeat=2))
    coefficients = []
    for group, topic in pairs:
        column = []
        for previous, state in pairs:
            admissible = sizes[group] - omitted[group] - (group == previous)
            den = sum(weight(topic, k) * size for k, size in enumerate(sizes)) - weight(topic, previous)
            column.append(admissible * weight(topic, group) * (rate if topic != state else 1 - rate) / den)
        coefficients.append(column)
    current = [0.] * 4
    current[2 * start] = current[2 * start + 1] = .5
    requested = set(widths)
    values = {}
    for n in range(1, max(widths) + 1):
        a, b, c, d = current
        current = [a * w + b * x + c * y + d * z for w, x, y, z in coefficients]
        if n in requested:
            values[n] = sum(current)
    return tuple(values[n] for n in widths)


def chart_coverage(classes, heads, widths, flips=()):
    sizes = classes.count(0), classes.count(1)
    known = set(chain.from_iterable(row[1:] for row in heads))
    miss = Counter(classes[g] for g in ALL - known)
    first_classes = [classes[row[-1]] for row in heads]
    distinct = tuple(sorted(set(widths)))
    indices = [distinct.index(n) for n in widths]
    terms = [[] for _ in range(4 + len(flips))]
    for missed0, missed1 in product(range(miss[0] + 1), range(miss[1] + 1)):
        omitted = (missed0, missed1)
        coefficient = (-1) ** (missed0 + missed1) * comb(miss[0], missed0) * comb(miss[1], missed1)
        panel = []
        for q in RATES:
            a = no_hit(sizes, omitted, 0, q, distinct)
            b = no_hit(sizes, omitted, 1, q, distinct)
            panel.append(tuple((a, b)[g][i] for g, i in zip(first_classes, indices)))
        for j in range(3):
            terms[j].append(coefficient * prod(panel[j]))
        paired = list(zip(*panel[:2]))
        terms[3].append(coefficient * prod((a + b) / 2 for a, b in paired))
        for k, eps in enumerate(flips, 4):
            low_parent = prod((1 - eps) * a + eps * b for a, b in paired)
            high_parent = prod(eps * a + (1 - eps) * b for a, b in paired)
            terms[k].append(coefficient * (low_parent + high_parent) / 2)
    return tuple(fsum(column) for column in terms)


def uniform_coverage(heads, widths):
    known = set(chain.from_iterable(row[1:] for row in heads))
    missing = len(ALL - known)
    return fsum((-1) ** k * comb(missing, k) * ((82 - k) / 82) ** sum(widths) for k in range(missing + 1))
