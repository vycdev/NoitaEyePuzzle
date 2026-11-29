"""Post-fork coincidence counts for nine Noita puzzle bodies."""

from collections import Counter
from itertools import combinations

BANDS = ((0, 16), (16, 32), (32, 64), (64, 128), (128, None))
OFFSETS = tuple(range(-40, 0)) + tuple(range(1, 41))


def copy_cells(lengths, windows):
    masked = [set() for _ in lengths]
    for i, start_i, j, start_j, width in windows:
        masked[i].update(range(start_i, start_i + width))
        masked[j].update(range(start_j, start_j + width))
    return masked


def literal(bodies, forks, masked, offsets=True):
    """Reference count by visiting each comparison individually."""
    bands = [[0, 0] for _ in BANDS]
    masked_bands = [[0, 0] for _ in BANDS]
    scan = [[0, 0] for _ in OFFSETS] if offsets else []
    for i, j, fork in forks:
        a, b = bodies[i], bodies[j]
        for k, (lo, hi) in enumerate(BANDS):
            stop = min(len(a), len(b), hi if hi is not None else len(a))
            for t in range(max(lo, fork + 1), stop):
                match = a[t] == b[t]
                bands[k][0] += match
                bands[k][1] += 1
                if t not in masked[i] and t not in masked[j]:
                    masked_bands[k][0] += match
                    masked_bands[k][1] += 1
        if offsets:
            for k, delta in enumerate(OFFSETS):
                start = max(fork + 1, fork + 1 - delta)
                stop = min(len(a), len(b) - delta)
                for t in range(start, stop):
                    scan[k][0] += a[t] == b[t + delta]
                    scan[k][1] += 1
    return profile(bands, masked_bands, scan)


def clock_bits(lo, hi):
    return ((1 << hi) - (1 << lo)) if hi > lo else 0


def shift(bits, delta):
    return bits >> delta if delta >= 0 else bits << -delta


def bitsets(bodies, forks, masked, offsets=True):
    """Count intersections of per-glyph clock bitsets."""
    tags = []
    for body in bodies:
        marks = {}
        for t, glyph in enumerate(body):
            marks[glyph] = marks.get(glyph, 0) | (1 << t)
        tags.append(marks)
    unmasked = [clock_bits(0, len(row)) ^ sum(1 << t for t in mask)
                for row, mask in zip(bodies, masked, strict=True)]
    bands = [[0, 0] for _ in BANDS]
    masked_bands = [[0, 0] for _ in BANDS]
    scan = [[0, 0] for _ in OFFSETS] if offsets else []
    max_clock = max(map(len, bodies))
    band_bits = [clock_bits(lo, hi if hi is not None else max_clock) for lo, hi in BANDS]
    for i, j, fork in forks:
        a, b = bodies[i], bodies[j]
        pairs = [(tags[i][g], tags[j][g]) for g in tags[i].keys() & tags[j].keys()]
        left = clock_bits(fork + 1, len(a))
        right = clock_bits(fork + 1, len(b))
        matches = sum(x & y for x, y in pairs)
        eligible = left & right
        keep = unmasked[i] & unmasked[j]
        for k, band in enumerate(band_bits):
            cells = eligible & band
            picked = cells & keep
            bands[k][0] += (cells & matches).bit_count()
            bands[k][1] += cells.bit_count()
            masked_bands[k][0] += (picked & matches).bit_count()
            masked_bands[k][1] += picked.bit_count()
        if offsets:
            for k, delta in enumerate(OFFSETS):
                cells = left & shift(right, delta)
                scan[k][0] += sum((x & shift(y, delta) & cells).bit_count() for x, y in pairs)
                scan[k][1] += cells.bit_count()
    return profile(bands, masked_bands, scan)


def profile(bands, masked_bands, scan):
    return dict(K=sum(hits for hits, _ in bands[:3]), bands=bands, masked_bands=masked_bands,
                offset_scan=[[delta, *row] for delta, row in zip(OFFSETS, scan)])


def audit_basics(bodies, lengths, forks, cards=83):
    assert list(map(len, bodies)) == lengths
    assert all(0 <= g < cards for body in bodies for g in body)
    assert all(a != b for body in bodies for a, b in zip(body, body[1:]))
    observed = [(i, j, next((t for t, (a, b) in enumerate(zip(bodies[i], bodies[j])) if a != b),
                            min(lengths[i], lengths[j])))
                for i, j in combinations(range(len(bodies)), 2)]
    assert observed == list(map(tuple, forks))


def protected_ends(lengths, forks):
    ends = [0 for _ in lengths]
    for i, j, fork in forks:
        ends[i] = max(ends[i], fork + 1)
        ends[j] = max(ends[j], fork + 1)
    return ends


def shuffle(parent, ends, rng, tick):
    """Uniform suffix permutation conditional on zero adjacent doubles."""
    shuffled, attempts = [], []
    for body, end in zip(parent, ends, strict=True):
        prefix, pool = body[:end], body[end:]
        for attempt in range(1, 20_001):
            tick()
            rng.shuffle(pool)
            trial = prefix + pool
            if all(a != b for a, b in zip(trial, trial[1:])):
                assert Counter(trial) == Counter(body)
                shuffled.append(trial)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError('No zero-double suffix shuffle within 20,000 draws')
    return shuffled, attempts
