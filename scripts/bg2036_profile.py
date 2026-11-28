"""Naming-free within-body return counts on a shared opening tree."""

from collections import defaultdict
from itertools import combinations, pairwise
from math import ceil

N = 83
SHORT = tuple(range(2, 21))
TARGETS = tuple(range(2, 13))
STATS = ("pearson", "minimum", "parity", "mod3")


def representatives(lengths, forks):
    """At each clock, choose the lowest-index body in the opening tie group."""
    leader = [[i] * n for i, n in enumerate(lengths)]
    for i, j, depth in forks:
        assert 0 <= i < j < len(lengths) and depth <= min(lengths[i], lengths[j])
        for t in range(depth):
            leader[j][t] = min(leader[j][t], i)
    return leader


def pairs(rows, leaders):
    # The history through the later node uniquely determines the earlier node.
    for i, (row, lead) in enumerate(zip(rows, leaders, strict=True)):
        for u, glyph in enumerate(row):
            if lead[u] == i:
                for t in range(u):
                    if row[t] == glyph:
                        yield i, t, u


def histograms(lengths, gaps, modulus):
    exact = [0] * max(lengths)
    residue = [0] * modulus
    for gap in gaps:
        exact[gap] += 1
        residue[gap % modulus] += 1
    return dict(short=[exact[d] if d < len(exact) else 0 for d in SHORT],
                residue=residue, exact=exact)


def profile(rows, leaders, clocks=None, modulus=N):
    if clocks is None:
        gaps = (u - t for _, t, u in pairs(rows, leaders))
    else:
        gaps = (abs(clocks[u] - clocks[t]) for _, t, u in pairs(rows, leaders))
    return histograms(list(map(len, rows)), gaps, modulus)


def brute(rows, clocks=None, modulus=N):
    """Independent count using explicit history tuples to identify tree nodes."""
    found = set()
    for row in rows:
        for t, u in combinations(range(len(row)), 2):
            if row[t] == row[u]:
                found.add((tuple(row[:t + 1]), tuple(row[:u + 1])))
    if clocks is None:
        gaps = (len(b) - len(a) for a, b in found)
    else:
        gaps = (abs(clocks[len(b) - 1] - clocks[len(a) - 1]) for a, b in found)
    return histograms(list(map(len, rows)), gaps, modulus)


def glyph_shuffle(rows, forks, rng, check):
    """Shuffle suffix multisets uniformly conditional on zero doubles."""
    cuts = [0] * len(rows)
    for i, j, depth in forks:
        for body in (i, j):
            cuts[body] = max(cuts[body], min(len(rows[body]), depth + 1))
    shuffled = []
    retries = []
    for row, cut in zip(rows, cuts, strict=True):
        suffix = row[cut:]
        for attempt in range(20_000):
            check()
            rng.shuffle(suffix)
            trial = row[:cut] + suffix
            if all(a != b for a, b in pairwise(trial)):
                break
        else:
            raise RuntimeError("Conditional glyph shuffle exhausted its attempt limit")
        shuffled.append(trial)
        retries.append(attempt)
    return shuffled, retries


def clock_shuffle(leaders, forks, rng):
    """Permute common clock labels within equal opening/active-body strata."""
    fixed = {d for _, _, d in forks}
    strata = defaultdict(list)
    clocks = list(range(max(map(len, leaders))))
    for t in clocks:
        if t not in fixed:
            signature = tuple(lead[t] if t < len(lead) else -1 for lead in leaders)
            strata[signature].append(t)
    for group in strata.values():
        shuffled = group[:]
        rng.shuffle(shuffled)
        for t, new in zip(group, shuffled, strict=True):
            clocks[t] = new
    return clocks


def means(rows):
    return [sum(values) / len(rows) for values in zip(*rows, strict=True)]


def statistics(h, baseline):
    # A half count supplies a finite scale only for bins unobserved in RANDOM.
    expected = [x if x else 0.5 for x in baseline]
    ratios = [o / e for o, e in zip(h, expected, strict=True)]

    def imbalance(modulus):
        # Total variation in the residue shares, giving parity and mod-3
        # the same scale. An empty short profile has no residue share.
        if not sum(h):
            return 0.0
        return 0.5 * sum(
            abs(sum(k for d, k in zip(SHORT, h) if d % modulus == r) / sum(h)
                - sum(e for d, e in zip(SHORT, expected) if d % modulus == r) / sum(expected))
            for r in range(modulus)
        )

    return dict(pearson=sum((o - e) ** 2 / e for o, e in zip(h, expected, strict=True)),
                minimum=min(ratios), parity=imbalance(2), mod3=imbalance(3))


def depleted(h, baseline):
    return min(TARGETS, key=lambda d: h[d - 2] / (baseline[d - 2] or 0.5))


def interval(values, coverage):
    sorted_values = sorted(values)
    tail = (1 - coverage) / 2
    return [sorted_values[ceil(probability * len(values)) - 1]
            for probability in (tail, 1 - tail)]


def rank(value, reference):
    return dict(below=sum(x < value for x in reference),
                equal=sum(x == value for x in reference),
                above=sum(x > value for x in reference), n=len(reference),
                range=[min(reference), max(reference)])


def auc(plant, random):
    return sum((a > b) + 0.5 * (a == b) for a in plant for b in random) / (len(plant) * len(random))
