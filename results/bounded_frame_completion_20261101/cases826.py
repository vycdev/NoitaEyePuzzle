"""Prospective literal controls and <=12 algebraic native recipes, no RNG."""
from math import factorial


def words(n, max_length):
    yield []
    layer = [[]]
    for length in range(1, max_length+1):
        layer = [w+[x] for w in layer for x in range(n) if not w or w[-1] != x]
        yield from layer


NATIVE_RECIPES = [
    ('N83_DISTINCT34', list(range(34))),
    ('N83_PAIR_ENDPOINT', [0, 1, 2, 0]),
    ('N83_TRIPLE_ONE_CUT', [0, 1, 0, 1, 0]),
    ('N83_INCONSISTENT_SUBWINDOWS', [0, 1, 0, 2, 3, 2]),
    ('N83_BOUNDARY_DOUBLE', list(range(83))+[82]),
    ('N83_RESET_TOUR', list(range(83))),
    ('N83_PERIODIC98', list(range(83))+list(range(15))),
    ('N83_CROP136', (list(range(83))*2)[17:153]),
    ('N83_PERIODIC166', list(range(83))*2),
    ('N83_PERTURBED_SECOND_FRAME', list(range(83))+[0, 2, 1]+list(range(3, 83))),
]


def cases():
    for n, maximum in ((3, 9), (4, 7)):
        for serial, w in enumerate(words(n, maximum)):
            yield {'id': f'TINY_N{n}_{serial:04d}', 'n': n, 'word': w}
    for name, w in NATIVE_RECIPES:
        yield {'id': name, 'n': 83, 'word': w}


LITERALS = [
    ('REPEAT_IN_FRAME', 3, [0, 1, 0]),
    ('INCONSISTENT_PHASES', 7, [0, 1, 0, 2, 3, 2]),
    ('MULTIPLICITY_THREE', 5, [0, 1, 0, 1, 0]),
    ('ENDPOINT_CUT', 4, [0, 1, 2, 0]),
    ('RESET_VS_PHASE', 3, [0, 1, 0]),
    ('BOUNDARY_NO_DOUBLE', 3, [0, 1, 2, 2, 1, 0]),
    ('IMPOSSIBLE_PARTIAL', 4, [0, 1, 0]),
    ('LEGAL_NO_CHANGE', 3, [0, 1, 2, 0, 1, 2]),
]


def literal_cases():
    return [{'id': name, 'n': n, 'word': w} for name, n, w in LITERALS]


def transport_cases():
    return [
        ('T3_SAME', 3, [0, 1, 0], [0, 1, 0], 0, 2, False, 'aligned_same'),
        ('T4_SAME', 4, [0, 15], [0, 15], 1, 3, True, 'aligned_same'),
        ('T3_DIFFERENT_SINGLE', 3, [0], [1], 0, 0, False, 'aligned_different'),
        ('T3_UNALIGNED', 3, [0, 0], [0, 1], 0, 0, False, 'unaligned'),
        ('T4_UNALIGNED', 4, [0, 0], [0, 1], 0, 0, False, 'unaligned'),
        ('N83_TRANSPORT_SAME', 83, [0, 1], [0, 1], 7, 52, True, 'aligned_same'),
        ('N83_UNALIGNED_ENVELOPE', 83, [0, 0], [0, 1], 0, 0, False, 'unaligned'),
    ]
