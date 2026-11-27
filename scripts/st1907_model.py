"""Translated three-cycles and independent single-card phase checks."""

from itertools import permutations, product
from math import factorial, log2, perm

from el1774_model import universal_no_double
from nj1775_model import bank, bank_count


def pull_row(n, shape, anchor):
    """Move old site a to b, b to c, c to a after the common advance."""
    row = list(range(n))
    sites = [(anchor + offset) % n for offset in shape]
    for start, end in zip(sites, sites[1:] + sites[:1]):
        row[end] = start
    return row


def stencil_key(generator, n=83, k=27):
    """Sample an oriented shape and distinct legal translations, with space inert."""
    reset = generator.sample(range(n), n)
    shape = (0, *generator.sample(range(1, n), 2))
    readers = bank("no-adjacent", generator.getrandbits(64), n=n, k=k)
    available = [pull_row(n, shape, offset) for offset in range(n)]
    moves = [list(range(n))]
    for letter in range(1, k):
        chosen = generator.choice([row for row in available
                                   if universal_no_double(row, letter, readers)])
        moves.append(chosen)
        available.remove(chosen)
    return (reset, moves, readers), shape


def jumps(n, shape):
    fol = shape[1:] + shape[:1]
    return tuple((b - a) % n for a, b in zip(shape, fol))


def verify_displacements(n, shape, anchors, history, reset, readers):
    """Compare the compact position recurrence with literal deck permutations."""
    physical = list(reset)
    displacement = [0] * n
    start = [reset.index(glyph) for glyph in range(n)]
    rows = [list(range(n)) if a is None else pull_row(n, shape, a) for a in anchors]
    emitted = []
    for t, letter in enumerate(history):
        emitted.append(physical[readers[letter]])
        anchor = anchors[letter]
        sites = () if anchor is None else tuple((anchor + s) % n for s in shape)
        for glyph in range(n):
            assert (start[glyph] - t + displacement[glyph]) % n == physical.index(glyph)
            pre = (start[glyph] - t - 1 + displacement[glyph]) % n
            if pre in sites:
                displacement[glyph] += jumps(n, shape)[sites.index(pre)]
        physical = [physical[(origin + 1) % n] for origin in rows[letter]]
    assert all((start[glyph] - len(history) + displacement[glyph]) % n == physical.index(glyph)
               for glyph in range(n))
    return emitted


def exhaustive():
    histories = cells = 0
    for n in (5, 7):
        for pair in permutations(range(1, n), 2):
            for anchor in range(n):
                for history in product(range(2), repeat=5):
                    verify_displacements(n, (0, *pair), (None, anchor), history, range(n), (0, 2))
                    histories += 1
                    cells += (len(history) + 1) * n
    return dict(histories=histories, phase_cells=cells)


def key_bits(n=83, k=27):
    # Fix one nonidentity row at the origin by common rotation. The oriented
    # shape then has (n-1)(n-2)/3 representations modulo cyclic rotation of its
    # three vertices, but dropping that factor 3 gives a conservative bound.
    base = factorial(n) * bank_count(n, k) * factorial(k)
    fixed_identity = log2(base * (n-1) * (n-2) * perm(n-1, k-2))
    at_most_one_identity = log2(base * (n-1) * (n-2)
                               * (perm(n-1, k-1) + k * perm(n-1, k-2)))
    return dict(identity_at_space=fixed_identity, at_most_one_identity=at_most_one_identity)
