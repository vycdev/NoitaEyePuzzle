"""Independent forward arithmetic and inverse pupil placement for W270."""

from collections import defaultdict
from itertools import accumulate
from string import ascii_uppercase


HEAD = ascii_uppercase + "ÅÄÖ "
ALPHABET = (HEAD + "".join(chr(i) for i in range(33, 127) if chr(i) not in ascii_uppercase))[:83]

# Each coordinate supplies one digit in one of the two triangles of its block.
# Keys are (row parity, column residue), values are (triangle, base-five place).
SLOT = {
    (0, 0): (0, 0), (0, 1): (0, 1), (0, 2): (1, 2),
    (1, 0): (0, 2), (1, 1): (1, 1), (1, 2): (1, 0),
}


def forward(plain, order, sign, feedback, chart, concatenated=False):
    """Use exclusive prefix sums on independent strided plaintext lanes."""
    ranks = list(map(ALPHABET.index, plain))
    words = ("".join(order),) if concatenated else order
    stride = len(words)
    emitted = [None] * len(ranks)
    visits = []
    for lane, word in enumerate(words):
        plaintext_lane = ranks[lane::stride]
        increments = [1 + (p % 5 if feedback else 0) for p in plaintext_lane]
        phases = list(accumulate([0] + increments))[:-1]
        shifts = [ALPHABET.index(word[phase % len(word)]) for phase in phases]
        emitted[lane::stride] = [chart[(p + sign * k) % len(chart)]
                                  for p, k in zip(plaintext_lane, shifts)]
        visits.append({phase % len(word) for phase in phases if phase >= len(word)})
    return tuple(emitted), visits


def layout(row_lengths):
    """Recover triad ownership by walking individual pupils, including the frame."""
    groups = defaultdict(dict)
    for row, width in enumerate(row_lengths):
        for col in range(width):
            triangle, place = SLOT[row % 2, col % 3]
            groups[row // 2, col // 3, triangle][place] = (row, col)
    out = []
    for (pair, _, triangle), pupils in sorted(groups.items()):
        assert sorted(pupils) == [0, 1, 2]
        out.append((pair, ("up", "down")[triangle], tuple(pupils[i] for i in range(3))))
    return tuple(out)


def scatter(values, row_lengths, geometry):
    """Place base-five digits at all physical coordinates exactly once."""
    assert len(geometry) == len(values)
    rows = [[None] * length for length in row_lengths]
    for value, (_, _, coords) in zip(values, geometry):
        prefix, units = divmod(value, 5)
        hundreds, fives = divmod(prefix, 5)
        assert 0 <= hundreds < 5
        for (row, col), digit in zip(coords, (hundreds, fives, units)):
            assert rows[row][col] is None
            rows[row][col] = digit
    assert all(None not in row for row in rows)
    return tuple(map(tuple, rows))
