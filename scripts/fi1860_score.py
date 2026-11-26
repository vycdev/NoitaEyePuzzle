"""Exact frame-label permutation tests for three fixed Noita relations."""

from fractions import Fraction
from functools import cache
from itertools import permutations
from math import factorial, sqrt

import numpy as np

from fi1860_setup import tick

N = 83
SCALES = (1, -1, 2, -2)
ECHO_FROM, ECHO_TO = 3, 30
R1_NAMES = ("shared base-5 digits", "cyclic proximity mod 83", "rank proximity")
R2_NAMES = ("raw difference mod 83", "packed digitwise difference mod 5",
            "upper digit difference", "middle digit difference", "lower digit difference",
            "rank difference")


@cache
def assignments(n):
    """All frame assignments, identity first. A row maps message to frame index."""
    data = bytes(i for row in permutations(range(n)) for i in row)
    return np.frombuffer(data, dtype=np.uint8).reshape(factorial(n), n)


def chunks(n):
    every = assignments(n)
    for start in range(0, len(every), 32768):
        tick()
        yield every[start:start + 32768]


def digits(raw):
    return np.stack((raw // 25, raw // 5 % 5, raw % 5), axis=-1)


def coordinates(frames):
    raw = np.array(frames, dtype=np.int16)
    assert len(set(frames)) == len(frames) and np.all((raw >= 0) & (raw < N))
    return raw, digits(raw), raw.argsort().argsort().astype(np.int16)


def differences(row):
    return row[None, :] - row[:, None]


def r1_maps(frames):
    raw, quinary, rank = coordinates(frames)
    raw_distance = abs(differences(raw))
    return (np.count_nonzero(quinary[:, None] == quinary[None, :], axis=-1).astype(np.int16),
            -np.minimum(raw_distance, N - raw_distance),
            -abs(differences(rank)))


def r2_maps(frames):
    raw, quinary, rank = coordinates(frames)
    digit_delta = quinary[None, :, :] - quinary[:, None, :]
    packed = (digit_delta % 5) @ np.array([25, 5, 1], dtype=np.int16)
    return differences(raw), packed, *np.moveaxis(digit_delta, -1, 0), differences(rank)


def variance(vector):
    return int(len(vector) * (vector.astype(np.int64) @ vector) - vector.sum() ** 2)


def tail(at_least, draws):
    return dict(at_least=at_least, assignments=draws, p=at_least / draws)


def result(best, score, hits, n, **extra):
    draws = factorial(n)
    # Inclusive exact p <= .0167, including the unpermuted assignment.
    return dict(raw_score=score, best=best, tail=tail(hits, draws),
                flag=10_000 * hits <= 167 * draws, **extra)


def tree_test(frames, pairs):
    """Magnitudes of Mantel Pearson correlations, compared with integers."""
    i, j, depths = np.asarray(pairs, dtype=np.int16).T
    n = len(frames)
    assert len(pairs) == n * (n - 1) // 2 and len(set(zip(i, j))) == len(pairs)
    y_var = variance(depths)
    centered_y = len(depths) * depths.astype(np.int64) - depths.sum()
    features = []
    for name, grid in zip(R1_NAMES, r1_maps(frames), strict=True):
        observed = grid[i, j].astype(np.int64)
        cov, x_var = int(observed @ centered_y), variance(observed)
        strength = Fraction(cov**2, x_var) if y_var and x_var else Fraction(0)
        features.append((name, grid, cov, x_var, strength))
    best_strength = max(f[-1] for f in features)
    best = [dict(relation=name, signed_r=cov / sqrt(x_var * y_var) if strength else 0.0)
            for name, _, cov, x_var, strength in features if strength == best_strength]
    if not best_strength:
        return result(best, 0.0, factorial(n), n, score_squared="0")
    hits = 0
    for rows in chunks(n):
        reaches = np.zeros(len(rows), dtype=bool)
        for _, grid, _, x_var, _ in features:
            if x_var:
                cov = grid[rows[:, i], rows[:, j]].astype(np.int64) @ centered_y
                reaches |= cov**2 * best_strength.denominator >= best_strength.numerator * x_var
        hits += int(reaches.sum())
    exact = best_strength / y_var
    return result(best, sqrt(exact), hits, n, score_squared=str(exact))


def offset_test(frames, windows):
    """Count agreeing directed windows, maximizing scale and additive shift."""
    n = len(frames)
    i, j, offsets = (np.array([w[key] for w in windows], dtype=np.int16)
                     for key in ("i", "j", "delta"))
    features = tuple(zip(R2_NAMES, r2_maps(frames), strict=True))
    score, best = 0, []
    for name, grid in features:
        for scale in SCALES:
            residual = (offsets - scale * grid[i, j]) % N
            counts = np.bincount(residual, minlength=N)
            maximum = int(counts.max())
            if maximum > score:
                score, best = maximum, []
            if maximum == score:
                best.extend(dict(relation=name, scale=scale, shift=int(shift),
                                 matched_windows=[w["id"] for w, r in zip(windows, residual, strict=True)
                                                  if r == shift])
                            for shift in np.flatnonzero(counts == maximum))
    if score <= 1:
        return result(best, score, factorial(n), n, windows=len(windows))
    hits, gap = 0, score - 1
    for rows in chunks(n):
        reaches = np.zeros(len(rows), dtype=bool)
        for _, grid in features:
            predicted = grid[rows[:, i], rows[:, j]]
            for scale in SCALES:
                residual = (offsets - scale * predicted) % N
                residual.sort(axis=1)
                reaches |= (residual[:, gap:] == residual[:, :-gap]).any(axis=1)
        hits += int(reaches.sum())
    return result(best, score, hits, n, windows=len(windows))


def echo_test(frames, bodies):
    """Count same-position equality, or same first recurrence after the frame."""
    n = len(frames)
    assert len(set(frames)) == n
    body_max = max(map(len, bodies))
    positions = np.zeros((n, n), dtype=np.int16)
    for i, body in enumerate(bodies):
        first = {}
        for k, glyph in enumerate(body, 1):
            first.setdefault(glyph, k)
        positions[i] = [first.get(f, 0) for f in frames]

    def relations():
        for k in range(ECHO_FROM, min(ECHO_TO, body_max) + 1):
            column = [body[k-1] if k <= len(body) else -1 for body in bodies]
            yield "fixed body echo", k, np.equal.outer(column, frames)
        for k in np.unique(positions):
            if k >= ECHO_FROM:
                yield "first recurrence", int(k), positions == k

    # Keep only rules that can reach the observed threshold even if all their
    # eligible rows can take a compatible frame independently.
    rules = list(relations())
    diagonal = [np.diag(grid) for _, _, grid in rules]
    score = max((int(row.sum()) for row in diagonal), default=0)
    best = [dict(relation=rel, body_position=k, matched_messages=np.flatnonzero(row).tolist())
            for (rel, k, _), row in zip(rules, diagonal, strict=True) if score and row.sum() == score]
    candidates = [grid for _, _, grid in rules if grid.any(axis=1).sum() >= score]
    indexes = np.arange(n, dtype=np.uint8)
    exact, swap_hits, swaps = 0, 0, 0
    for rows in chunks(n):
        crossed = (rows != indexes).all(axis=1)
        reaches = np.full(len(rows), score == 0)
        for grid in candidates:
            reaches |= grid[indexes, rows].sum(axis=1) >= score
        exact += int(reaches.sum())
        swap_hits += int((reaches & crossed).sum())
        swaps += int(crossed.sum())
    return result(best, score, exact, n, cross_message_swap=tail(swap_hits, swaps),
                  fixed_positions=[ECHO_FROM, ECHO_TO])


def score_family(family, frames, pairs, windows, bodies):
    if family == "R1":
        return tree_test(frames, pairs)
    if family == "R2":
        return offset_test(frames, windows)
    assert family == "R3"
    return echo_test(frames, bodies)
