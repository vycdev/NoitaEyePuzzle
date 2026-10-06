"""Independent small-modulus audit of clocked-rotor translated-union bounds.

Only synthetic residual sets are used. This implementation uses Python ints
as bitsets and a separate brute full-permutation oracle.
"""
from itertools import combinations, permutations, product
import random


def bitmask(values, n):
    out = 0
    for v in values:
        out |= 1 << (v % n)
    return out


def rotate_mask(mask, shift, n):
    full = (1 << n) - 1
    shift %= n
    return ((mask << shift) | (mask >> (n - shift))) & full if shift else mask


def min_union_masks(residuals, n):
    """Minimum union size over k pairwise-distinct coordinates in Z_n.

    The common coordinate translation is normalized to zero, reducing the
    search to ordered distinct nonzero shifts for the remaining labels.
    """
    masks = [bitmask(s, n) for s in residuals]
    k = len(masks)
    best = n + 1
    if k == 0:
        return 0
    if k > n:
        raise ValueError("more selected labels than coordinates")
    if k == 1:
        return masks[0].bit_count()
    for shifts in permutations(range(1, n), k - 1):
        union = masks[0]
        for mask, shift in zip(masks[1:], shifts):
            union |= rotate_mask(mask, shift, n)
        best = min(best, union.bit_count())
    return best


def brute_full_coordinate_min(residuals, n):
    """Independent literal oracle enumerating every x in S_n."""
    best = n + 1
    for coords in permutations(range(n)):
        union = set()
        for residual, coord in zip(residuals, coords):
            union.update((r + coord) % n for r in residual)
        best = min(best, len(union))
    return best


def selected_bound(streams, n, k):
    residuals = [set() for _ in range(n)]
    for body in streams:
        for i, label in enumerate(body):
            residuals[label].add((-i) % n)
    labels = tuple(sorted(range(n), key=lambda a: (-len(residuals[a]), a))[:k])
    return labels, min_union_masks([residuals[a] for a in labels], n)


def exhaustive_small():
    n = 5
    # Triple menu: every subset of Z5 for every selected label.
    allsets = [set(s) for j in range(n + 1) for s in combinations(range(n), j)]
    triple_count = 0
    for rs in product(allsets, repeat=3):
        fast = min_union_masks(rs, n)
        brute = brute_full_coordinate_min(rs, n)
        assert fast == brute
        triple_count += 1

    # Quad menu: every residual set of size at most two; this menu contains
    # empty, singleton, and pair supports and exhausts all ordered tuples.
    quadsets = [set(s) for j in range(3) for s in combinations(range(n), j)]
    quad_count = 0
    for rs in product(quadsets, repeat=4):
        fast = min_union_masks(rs, n)
        brute = brute_full_coordinate_min(rs, n)
        assert fast == brute
        quad_count += 1
    return {"n": n, "triple_residual_tuples": triple_count,
            "quad_residual_tuples_size_at_most_2": quad_count,
            "oracle": "all 120 full coordinate permutations per tuple"}


def positive_83_plant():
    n = 83
    rng = random.Random(2026100601)
    x = list(range(n))
    rng.shuffle(x)
    inv = [0] * n
    for label, coord in enumerate(x):
        inv[coord] = label
    q = rng.sample(range(n), 27)
    bodies = []
    for _ in range(8):
        p = [rng.randrange(len(q)) for _ in range(114)]
        bodies.append([inv[(i + q[s]) % n] for i, s in enumerate(p)])
    for body in bodies:
        assert all((x[c] - i) % n in set(q) for i, c in enumerate(body))
    b3 = selected_bound(bodies, n, 3)
    b4 = selected_bound(bodies, n, 4)
    assert b3[1] <= len(q) and b4[1] <= len(q)
    return {"bodies": 8, "length_per_body": 114, "observed_labels": len(set(c for b in bodies for c in b)),
            "Q_size": len(q), "top3": b3, "top4": b4,
            "both_bounds_below_planted_Q": True}


if __name__ == '__main__':
    print({"small_exhaustive": exhaustive_small(),
           "positive_83": positive_83_plant(),
           "scope": "synthetic only"})
