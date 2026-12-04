"""Independent column arithmetic and coordinate-level pupil replay for W279."""

from collections import defaultdict
from string import ascii_uppercase


def column_shift(block, endian, amount, carry):
    """Shift base-83 digits without constructing a packed block integer."""
    digits = list(block)
    order = range(len(digits) - 1, -1, -1) if endian == "big" else range(len(digits))
    direction = 1 if amount > 0 else -1
    loan = 0
    for place, index in enumerate(order):
        operand = (28, 1)[place] if place < 2 else 0
        digit = digits[index] + direction * operand + loan
        next_loan = int(digit >= 83) - int(digit < 0)
        digits[index] = digit - next_loan * 83
        loan = next_loan if carry else 0
    return digits


def encode(text, width, endian, amount, carry, chart):
    alphabet = ascii_uppercase + "ÅÄÖ " + "".join(
        chr(codepoint) for codepoint in range(33, 127)
        if chr(codepoint) not in ascii_uppercase
    )[:53]
    encoded = []
    for start in range(0, len(text), width):
        ranks = [alphabet.index(char) for char in text[start:start + width]]
        encoded.extend(chart[digit] for digit in column_shift(ranks, endian, -amount, carry))
    return encoded


def pupil_sites(rows):
    # Each pupil contributes to one slot of the triangle in its three-column tile.
    layouts = (((0, 0), (0, 1), (1, 2)), ((0, 2), (1, 1), (1, 0)))
    assert len(rows) % 2 == 0
    triangles = defaultdict(dict)
    for row_index, row in enumerate(rows):
        for column, pupil in enumerate(row):
            assert 0 <= pupil <= 4
            tile, offset = divmod(column, 3)
            orientation, place = layouts[row_index % 2][offset]
            slots = triangles[row_index // 2, tile, orientation]
            assert place not in slots
            slots[place] = row_index, column
    sites = []
    for (pair, tile, orientation), slots in sorted(triangles.items()):
        assert slots.keys() == {0, 1, 2}
        if orientation == 1:
            assert (pair, tile, 0) in triangles
        sites.append(tuple(slots[place] for place in range(3)))
    return sites


def read_pupils(rows, sites):
    return [int("".join(str(rows[row][col]) for row, col in triangle), 5) for triangle in sites]


def render_pupils(values, row_lengths, sites):
    assert len(values) == len(sites)
    rows = [[None] * length for length in row_lengths]
    for value, triangle in zip(values, sites):
        assert 0 <= value < 125
        high, rest = divmod(value, 25)
        mid, low = divmod(rest, 5)
        for digit, (row, column) in zip((high, mid, low), triangle):
            assert rows[row][column] is None
            rows[row][column] = digit
    assert all(pupil is not None for row in rows for pupil in row)
    return rows
