"""Step 2083's fork-relative adaptation of the step 2082 clock counter."""

from collections import defaultdict

from sc2082k_counts import clock_bits


EARLY = (2, 5, 9)
LATE = (20, 24)
DEPTHS = EARLY + LATE
WINDOWS = (8, 16, 32)


def reduce_pairs(pairs, first=1):
    """Reduce per-pair clock bitsets, including denominators near body ends."""
    totals = {h: {d: [0, 0] for d in DEPTHS} for h in WINDOWS}
    for depth, stop, matches in pairs:
        start = depth + first
        for h in WINDOWS:
            end = min(start + h, stop)
            row = totals[h][depth]
            row[0] += (matches & clock_bits(start, end)).bit_count()
            row[1] += max(0, end - start)
    return totals


def bitsets(bodies, forks):
    tags = []
    for body in bodies:
        by_glyph = defaultdict(int)
        for clock, glyph in enumerate(body):
            by_glyph[glyph] |= 1 << clock
        tags.append(by_glyph)
    return reduce_pairs(
        (depth, min(len(bodies[i]), len(bodies[j])),
         sum(tags[i][g] & tags[j][g] for g in tags[i].keys() & tags[j].keys()))
        for i, j, depth in forks
    )


def literal(bodies, forks):
    """Independent cell loop with no shared window-mask or reduction code."""
    profile = {}
    for width in WINDOWS:
        by_depth = {}
        for d in DEPTHS:
            comparisons = [
                left[t] == right[t]
                for i, j, depth in forks if depth == d
                for left, right in [(bodies[i], bodies[j])]
                for t in range(d + 1, min(d + width + 1, len(left), len(right)))
            ]
            by_depth[d] = [sum(comparisons), len(comparisons)]
        profile[width] = by_depth
    return profile


def scores(profile, width=16):
    return tuple(sum(profile[width][depth][0] for depth in depths)
                 for depths in (EARLY, LATE))
