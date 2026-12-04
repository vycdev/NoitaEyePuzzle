"""Exact distribution of literal equality on one fixed, short alignment."""

import itertools
from collections import Counter, defaultdict
from fractions import Fraction
from math import prod


def label_domains(body, fixed):
    groups = defaultdict(set)
    for glyph, count in Counter(body).items():
        if glyph not in fixed:
            groups[count].add(glyph)
    return {glyph: frozenset({glyph}) if glyph in fixed else frozenset(groups[count])
            for glyph, count in Counter(body).items()}


def joint_probability(requirements, domains):
    pairs = set(requirements)
    if len({a for a, _ in pairs}) != len(pairs) or len({b for _, b in pairs}) != len(pairs):
        return Fraction(0)
    left, right = domains
    shared = [left[a] & right[b] for a, b in sorted(pairs)]
    if any(not item for item in shared):
        return Fraction(0)

    image_masks = defaultdict(int)
    for position, allowed in enumerate(shared):
        for glyph in allowed:
            image_masks[glyph] |= 1 << position
    counts = [0] * (1 << len(shared))
    counts[0] = 1
    for mask in image_masks.values():
        for previous in range(len(counts) - 1, -1, -1):
            choices = mask & ~previous
            while choices:
                current = choices & -choices
                counts[previous | current] += counts[previous]
                choices ^= current

    denominator = 1
    for side in range(2):
        multiplicity = Counter(domains[side][pair[side]] for pair in pairs)
        for allowed, number in multiplicity.items():
            denominator *= prod(range(len(allowed) - number + 1, len(allowed) + 1))
    return Fraction(counts[-1], denominator)


def direct_small_joint(requirements, domains):
    """Independent one- or two-position joint probability via explicit maps."""
    maps = []
    for side in range(2):
        labels = sorted({pair[side] for pair in requirements})
        assignments = (dict(zip(labels, images))
                       for images in itertools.product(*(sorted(domains[side][g]) for g in labels))
                       if len(set(images)) == len(images))
        maps.append(Counter(tuple(chart[pair[side]] for pair in requirements) for chart in assignments))
    matches = sum(maps[0][word] * maps[1][word] for word in maps[0])
    return Fraction(matches, sum(maps[0].values()) * sum(maps[1].values()))


def exact_distribution(pairs, domains):
    joints = [joint_probability([pair for i, pair in enumerate(pairs) if (mask >> i) & 1], domains)
              for mask in range(1 << len(pairs))]
    for i, pair in enumerate(pairs):
        assert joints[1 << i] == direct_small_joint((pair,), domains)
        if i:
            mask = (1 << i) | (1 << (i - 1))
            assert joints[mask] == direct_small_joint(pairs[i - 1:i + 1], domains)
    exact = joints.copy()
    for i in range(len(pairs)):
        bit = 1 << i
        for mask in range(len(exact)):
            if not (mask & bit):
                exact[mask] -= exact[mask | bit]
    assert sum(exact) == 1 and min(exact) >= 0
    return joints, exact


def full_tiny_distribution(bodies, fixed, widths):
    """Enumerate all allowed labels directly, with no equality-event algebra."""
    packets = []
    for body, protected in zip(bodies, fixed):
        counts = Counter(body)
        labels = tuple(sorted(counts))
        packets.append([
            tuple(dict(zip(labels, order))[glyph] for glyph in body[:widths])
            for order in itertools.permutations(labels)
            if all(counts[a] == counts[b] and (a == b or a not in protected)
                   for a, b in zip(labels, order))
        ])
    observations = Counter()
    for left, right in itertools.product(*packets):
        mask = sum((1 << i) for i in range(widths) if left[i] == right[i])
        observations[mask] += 1
    return [Fraction(observations[mask], sum(observations.values())) for mask in range(1 << widths)]


def run_controls():
    examples = (
        ((0, 1, 2, 0), (1, 0, 2, 1), {2}, {2}, 4),
        ((0, 0, 1, 2, 3), (0, 1, 0, 1, 3), set(), set(), 5),
        ((0, 1, 2, 3), (0, 1, 2, 3), {0}, {1}, 4),
        ((0, 1, 2, 3), (4, 5, 6, 7), set(), set(), 4),
        ((0, 1, 2, 3), (0, 1, 2, 3), {0, 1, 2, 3}, {0, 1, 2, 3}, 4),
        ((0, 1, 0, 1, 2, 3, 4), (0, 1, 1, 0, 3, 4, 5), {2, 3}, {5}, 5),
    )
    for left, right, fixed_left, fixed_right, width in examples:
        domains = label_domains(left, fixed_left), label_domains(right, fixed_right)
        _, exact = exact_distribution(tuple(zip(left[:width], right[:width])), domains)
        assert exact == full_tiny_distribution((left, right), (fixed_left, fixed_right), width)
    return len(examples)


def summarize(pairs, domains):
    joints, exact = exact_distribution(pairs, domains)
    counts = Counter()
    for mask, probability in enumerate(exact):
        counts[bin(mask).count("1")] += probability
    return {
        "expected_hits": str(sum(joints[1 << i] for i in range(len(pairs)))),
        "any_hit": str(1 - exact[0]),
        "any_adjacent_hit": str(sum(probability for mask, probability in enumerate(exact)
                                    if mask & (mask >> 1))),
        "max_attainable_hits": max(n for n, probability in counts.items() if probability > 0),
        "positive_masks": {str(mask): str(probability) for mask, probability in enumerate(exact) if probability},
        "individual_hit_probabilities": [str(joints[1 << i]) for i in range(len(pairs))],
        "adjacent_hit_probabilities": [str(joints[(1 << i) | (1 << (i + 1))]) for i in range(len(pairs) - 1)],
        "domain_intersections": [sorted(domains[0][a] & domains[1][b]) for a, b in pairs],
    }
