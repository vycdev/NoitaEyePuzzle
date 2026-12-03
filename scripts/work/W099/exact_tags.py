"""Assignment counts for independent homophones under matched window shapes."""

import itertools
import math
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

from model import WINDOWS, pattern
from replay import reverse_capacity

FALLING = (1, 3, 6, 6)


@dataclass(frozen=True)
class Partition:
    edges: tuple
    shape: tuple


def describe(key):
    return Partition(
        tuple((anchor, i) for i, anchor in enumerate(key) if anchor != i),
        tuple(sorted(Counter(key).values(), reverse=True)),
    )


def weight(source, base, partition):
    for anchor, i in partition.edges:
        if source[anchor] != source[i]:
            return 0
    classes = base.copy()
    for _, i in partition.edges:
        classes[source[i]] -= 1
    answer = 1
    for count in classes.values():
        if count > 3:
            return 0
        answer *= FALLING[count]
    return answer


def direct_weight(source, key):
    """Reconstruct glyph pools by grouping actual occupied class labels."""
    groups = {}
    pools = {}
    for letter, glyph in zip(source, key):
        if groups.setdefault(glyph, letter) != letter:
            return 0
        pools.setdefault(letter, set()).add(glyph)
    if any(len(pool) > 3 for pool in pools.values()):
        return 0
    return math.prod(math.perm(3, len(pool)) for pool in pools.values())


@lru_cache(maxsize=None)
def occupancies(count):
    """Enumerate size multisets with multiplicity over named tag assignments."""
    hist = Counter()
    for a in range(count + 1):
        for b in range(count - a + 1):
            c = count - a - b
            shape = tuple(sorted((n for n in (a, b, c) if n), reverse=True))
            hist[shape] += math.comb(count, a) * math.comb(count - a, b)
    assert sum(hist.values()) == 3 ** count
    return hist


def shape_denominator(base, shape):
    target = Counter(shape)
    size_order = tuple(target)
    terminal = tuple(target[size] for size in size_order)
    history = {(0,) * len(size_order): 1}
    for count in base.values():
        updated = Counter()
        for local_shape, ways in occupancies(count).items():
            groups = Counter(local_shape)
            if groups - target:
                continue
            local = tuple(groups[size] for size in size_order)
            for placed, weight in history.items():
                aggregate = tuple(a + b for a, b in zip(local, placed))
                if all(n <= cap for n, cap in zip(aggregate, terminal)):
                    updated[aggregate] += weight * ways
        history = updated
    return history.get(terminal, 0)


def validate_tiny():
    cases = 0
    for width in range(1, 7):
        for suffix in itertools.product("AB", repeat=width - 1):
            source = "A" + "".join(suffix)
            base = Counter(source)
            patterns = Counter()
            shapes = Counter()
            for tags in itertools.product(range(3), repeat=width):
                key = pattern(tuple(zip(source, tags)))
                patterns[key] += 1
                shapes[describe(key).shape] += 1
            for key, expected in patterns.items():
                assert weight(source, base, describe(key)) == direct_weight(source, key) == expected
            for shape, expected in shapes.items():
                assert shape_denominator(base, shape) == expected
            cases += 1
    return cases


def windows_weights(text, descriptions, plant_keys):
    sided = []
    denominators = []
    checked = 0
    for span, table, positive_key in zip(WINDOWS, descriptions, plant_keys):
        source = text[span]
        base = Counter(source)
        plant_shape = table[positive_key].shape
        known_weight = weight(source, base, table[positive_key])
        assert known_weight == direct_weight(source, positive_key) > 0
        checked += 1
        passes = {}
        sampled = Counter()
        for key, partition in table.items():
            numerator = weight(source, base, partition)
            if numerator:
                passes[key] = numerator
            if sampled[bool(numerator)] < 12:
                assert direct_weight(source, key) == numerator
                assert reverse_capacity(source, key) == bool(numerator)
                sampled[bool(numerator)] += 1
                checked += 1
        denominator = shape_denominator(base, plant_shape)
        assert denominator >= known_weight
        assert sum(passes.values()) <= 3 ** len(source)
        assert sum(n for key, n in passes.items() if table[key].shape == plant_shape) <= denominator
        sided.append(passes)
        denominators.append(denominator)
    return sided, denominators, checked


def tag_null(text, index, plant_keys, descriptions):
    weights, denominators, checked = windows_weights(text, descriptions, plant_keys)
    targets = tuple(table[key].shape for table, key in zip(descriptions, plant_keys))
    unconditioned = Counter()
    shape_matched = Counter()
    for (left, right), candidates in index.joint.items():
        if left not in weights[0] or right not in weights[1]:
            continue
        numerator = weights[0][left] * weights[1][right]
        singleton = len(candidates) == 1
        unconditioned["nonempty"] += numerator
        unconditioned["singleton"] += singleton * numerator
        unconditioned["truth"] += (text in candidates) * numerator
        if descriptions[0][left].shape == targets[0] and descriptions[1][right].shape == targets[1]:
            shape_matched["nonempty"] += numerator
            shape_matched["singleton"] += singleton * numerator
            shape_matched["truth"] += (text in candidates) * numerator
    result = ({
        "denominator": 3 ** sum(span.stop - span.start for span in WINDOWS),
        **unconditioned,
    }, {
        "denominator": math.prod(denominators), **shape_matched,
    })
    for outcomes in result:
        assert 0 < outcomes["truth"] <= outcomes["nonempty"] <= outcomes["denominator"]
        assert 0 <= outcomes["singleton"] <= outcomes["nonempty"]
    return result, checked
