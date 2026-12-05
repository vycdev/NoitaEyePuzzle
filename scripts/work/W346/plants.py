"""Relabelled within-body window plants with exact matched glyph counts."""

from collections import Counter
from itertools import accumulate

from controls import CUT, equality_kernel, no_doubles

WIDTHS = (15, 17, 15, 17)
ATTEMPTS = 10_000


def pattern(width, rng):
    for _ in range(ATTEMPTS):
        layout = list(range(width))
        sites = rng.sample(range(width), 6)
        for first, later in zip(sites[::2], sites[1::2]):
            layout[later] = layout[first]
        if no_doubles(layout):
            return tuple(layout)
    raise RuntimeError("could not generate no-double pattern")


def placement(length, rng, widths=WIDTHS):
    space = length - sum(widths)
    bars = [-1, *sorted(rng.sample(range(space - 1), len(widths))), space - 1]
    gaps = [hi - lo for lo, hi in zip(bars, bars[1:])]
    anchors = list(accumulate(width + gap for width, gap in zip((0, *widths), gaps)))
    assert anchors[-1] == length
    return tuple(anchors[:-1])


def allocate(counts, patterns, rng):
    maps = [{} for _ in patterns]
    tasks = [(i, role, count) for i, layout in enumerate(patterns)
             for role, count in Counter(layout).items()]
    rng.shuffle(tasks)
    tasks.sort(key=lambda task: -task[2])
    for i, role, count in tasks:
        used = set(maps[i].values())
        eligible = [glyph for glyph, left in counts.items() if left >= count and glyph not in used]
        if not eligible:
            return None
        glyph = rng.choice(eligible)
        maps[i][role] = glyph
        counts[glyph] -= count
    return [tuple(lookup[role] for role in layout) for lookup, layout in zip(maps, patterns)]


def fill(scored, layouts, starts, rng, distinct_pairs=()):
    counts = Counter(scored[1:-1])
    windows = allocate(counts, layouts, rng)
    if windows is None or any(windows[i] == windows[j] for i, j in distinct_pairs):
        return None
    remaining = list(counts.elements())
    rng.shuffle(remaining)
    output = [scored[0]] + [None] * (len(scored) - 2) + [scored[-1]]
    for start, window in zip(starts, windows):
        output[start:start + len(window)] = window
    filled = iter(remaining)
    result = tuple(next(filled) if cell is None else cell for cell in output)
    assert next(filled, None) is None
    return result if no_doubles(result) else None


def copy_body(scored, rng):
    for attempt in range(1, ATTEMPTS + 1):
        layouts = [pattern(width, rng) for width in WIDTHS[:2]] * 2
        starts = placement(len(scored), rng)
        output = fill(scored, layouts, starts, rng, ((0, 2), (1, 3)))
        if output is not None:
            return output, starts, attempt
    raise RuntimeError("positive packing cap")


def no_copy_body(positive, starts, rng):
    planted = [equality_kernel(positive[lo:lo + width]) for lo, width in zip(starts, WIDTHS)]
    middle = list(positive[1:-1])
    for attempt in range(1, ATTEMPTS + 1):
        rng.shuffle(middle)
        output = (positive[0], *middle, positive[-1])
        if not no_doubles(output):
            continue
        motifs = [equality_kernel(output[lo:lo + width]) for lo, width in zip(starts, WIDTHS)]
        if any(a == b for a, b in zip(motifs, planted)) or any(motifs[i] == motifs[i+2] for i in range(2)):
            continue
        return output, attempt
    raise RuntimeError("negative packing cap")


def validate_body(observed, positive, negative, starts):
    for candidate in (positive, negative):
        assert (len(candidate), Counter(candidate)) == (len(observed), Counter(observed))
        assert candidate[::len(candidate) - 1] == observed[::len(observed) - 1]
        assert no_doubles(candidate)
    windows = list(zip(starts, WIDTHS))
    assert starts[0] > 0 and starts[-1] + WIDTHS[-1] < len(observed)
    assert all(lo + width < following for (lo, width), following in zip(windows, starts[1:]))
    for i, width in enumerate(WIDTHS[:2]):
        lo, hi = starts[i], starts[i+2]
        x, y = positive[lo:lo + width], positive[hi:hi + width]
        a, b = negative[lo:lo + width], negative[hi:hi + width]
        kernel = equality_kernel(x)
        assert sum(kernel) == 3 and kernel == equality_kernel(y) and x != y
        assert len({kernel, equality_kernel(a), equality_kernel(b)}) == 3


def paired_packet(bodies, rng):
    positive = []
    negative = []
    geometry = []
    for body in bodies:
        prefix, scored = body[:CUT], body[CUT:]
        copy, starts, pos_tries = copy_body(scored, rng)
        no_copy, neg_tries = no_copy_body(copy, starts, rng)
        validate_body(scored, copy, no_copy, starts)
        positive.append(prefix + copy)
        negative.append(prefix + no_copy)
        geometry.append({"scored_starts": starts, "copy_proposals": pos_tries, "no_copy_proposals": neg_tries})
    return tuple(positive), tuple(negative), geometry
