"""Declared 83-card puzzle move laws and bit prices."""

from itertools import product
from math import comb, factorial, log2
from random import Random

from el1774_model import IDENTITY, proposal
from fm1577_common import draw_row
from nj1775_model import bank, bank_count

N = 83
A = 27
CONFIGS = {
    "L1249": ("L", 0, 0),
    "W4": ("W", 4, 0),
    "W6": ("W", 6, 0),
    "Free": ("F", 0, 0),
    **{f"Separator{width}": ("S", width, 0) for width in (16, 32, 83)},
    **{f"Shared{rows}-{dominance}": ("B", rows, dominance)
       for rows, dominance in product((2, 3, 4), (75, 875))},
    **{f"Anchored{reach}": ("C", reach, 0) for reach in (6, 12)},
}
GRIDS = {
    "L1249": ("L1249",),
    "W4": ("W4",),
    "W6": ("W6",),
    "Free": ("Free",),
    "Separator": tuple(name for name in CONFIGS if name.startswith("Separator")),
    "Shared": tuple(name for name in CONFIGS if name.startswith("Shared")),
    "Anchored": tuple(name for name in CONFIGS if name.startswith("Anchored")),
}


def derangement(rng, support):
    order = rng.sample(support, len(support))
    while any(x == y for x, y in zip(support, order, strict=True)):
        order = rng.sample(support, len(support))
    row = IDENTITY.copy()
    for site, image in zip(support, order, strict=True):
        row[site] = image
    return row


def key(name, bank_seed, move_seed):
    readers = bank("no-adjacent", bank_seed)
    rng = Random(move_seed)
    reset = rng.sample(range(N), N)
    kind, width, knob = CONFIGS[name]
    if kind == "L":
        rows = [proposal("L1249", a, rng) for a in range(A)]
    elif kind == "W":
        # The W6 menu follows W4's uniform-over-legal-permutations convention.
        rows = [IDENTITY] + [wide(rng, width) for _ in range(A - 1)]
    elif kind == "F":
        rows = [rng.sample(range(N), N) for _ in range(A)]
    elif kind == "S":
        rows = [IDENTITY] * (A - 1) + [derangement(rng, rng.sample(range(N), width))]
    elif kind == "B":
        cutoff = 750 if knob == 75 else 875
        while True:
            labels = [0 if rng.randrange(1000) < cutoff else rng.randrange(1, width)
                      for _ in range(A)]
            if len(set(labels)) == width:
                break
        palette = [IDENTITY]
        while len(palette) < width:
            row = draw_row(rng, N, "W4")
            if row not in palette:
                palette.append(row)
        rows = [palette[label] for label in labels]
    else:
        assert kind == "C"
        rows = [derangement(rng, [site, *((site + offset) % N
                                        for offset in rng.sample(range(1, width + 1), 3))])
                for site in readers]
    return reset, rows, readers


def subfactorial(width):
    previous, current = 1, 0
    for k in range(2, width + 1):
        previous, current = current, (k - 1) * (current + previous)
    return previous if width == 0 else current


def wide_weights(width):
    return [comb(N, k) * subfactorial(k) for k in range(width + 1)]


def wide(rng, cap):
    weights = wide_weights(cap)
    ticket = rng.randrange(sum(weights))
    for width, weight in enumerate(weights):
        if ticket < weight:
            return derangement(rng, rng.sample(range(N), width))
        ticket -= weight
    raise AssertionError("outside width menu")


def prices(name):
    kind, width, _ = CONFIGS[name]
    reset = log2(factorial(N))
    reader = log2(bank_count(N, A) * factorial(A) // N)
    mechanical = 0.0
    if kind == "L":
        naming = (A - 1) * log2(1 + 2 * comb(N, 3) + 3 * comb(N, 4))
    elif kind == "W":
        naming = (A - 1) * log2(sum(wide_weights(width)))
    elif kind == "F":
        naming = A * reset
    elif kind == "S":
        mechanical = log2(comb(N, width) * subfactorial(width))
        naming = 0.0
    elif kind == "B":
        mechanical = log2(comb(sum(wide_weights(4)) - 1, width - 1))
        onto = sum((-1)**k * comb(width, k) * (width - k)**A
                   for k in range(width + 1))
        naming = log2(onto)
    else:
        naming = A * log2(comb(width, 3) * subfactorial(4))
    return dict(reset_bits=reset, readers_mod_rotation_bits=reader,
                shared_move_bits=mechanical, per_letter_total_bits=naming,
                per_letter_average_bits=naming / A,
                total_bits=reset + reader + mechanical + naming)
