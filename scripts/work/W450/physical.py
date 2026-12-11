"""Independent matrix inverse and native physical-row replay for W450."""

from itertools import product
from string import ascii_uppercase

from corpus import triangles


def matrix_tables():
    """Enumerate the two matrix actions and invert by position, not subtraction."""
    forward, inverse = {}, {}
    triples = tuple(product(range(5), repeat=3))
    for a, b in product(range(5), repeat=2):
        canonical = ((1, 0, 0), (a, 1, 0), (a * b, b, 1))
        for reversed_digits in (False, True):
            matrix = canonical
            if reversed_digits:
                matrix = tuple(row[::-1] for row in canonical[::-1])
            output = []
            for vector in triples:
                transformed = [
                    sum(entry * value for entry, value in zip(row, vector)) % 5
                    for row in matrix
                ]
                output.append(sum(digit * place for digit, place in zip(transformed, (25, 5, 1))))
            assert sorted(output) == list(range(125))
            key = reversed_digits, a, b
            forward[key] = bytes(output)
            inverse[key] = bytes(sorted(range(125), key=output.__getitem__))
    return forward, inverse


FORWARD, INVERSE = matrix_tables()


def native_triangles(panel):
    shapes = triangles(panel["rows"])
    assert shapes == panel["trigrams"]
    assert [cell["value"] for cell in shapes] == panel["values"]
    return shapes


def native_coefficients(setting, words, shapes):
    first, second = words[setting.assignment], words[1 - setting.assignment]
    digits = dict(zip(ascii_uppercase, (0, 1, 2, 3, 4) * 6))
    left = [digits[letter] for letter in first]
    right = [digits[letter] for letter in second]
    origins = {}
    keys = []
    for index, cell in enumerate(shapes[2:]):
        upper = min(row for row, _ in cell["coordinates"])
        if setting.reset == "pair":
            origin = origins.setdefault(upper, index)
        else:
            origin = 0
        j = index - origin
        a = left[j % len(left)] if setting.arm in ("both", "a") else 0
        b = right[j % len(right)] if setting.arm in ("both", "b") else 0
        keys.append((setting.reversed_digits, a, b))
    return keys


def scatter(values, shapes, row_lengths):
    """Put each canonical triple back into its original pupil positions."""
    rows = [[None] * width for width in row_lengths]
    assert len(values) == len(shapes)
    for rank, cell in zip(values, shapes):
        digits = (rank // 25, rank // 5 % 5, rank % 5)
        for (r, c), digit in zip(cell["coordinates"], digits):
            assert rows[r][c] is None
            rows[r][c] = digit
    assert all(value is not None for row in rows for value in row)
    return rows


def synthetic_geometry(length):
    """Create native pairs of several sizes, including odd triangular tails."""
    row_lengths = []
    pattern = (7, 19, 4, 21, 6, 13)
    pair = 0
    while length:
        width = min(pattern[pair % len(pattern)], length)
        full_tiles, spare_up = divmod(width, 2)
        upper = 3 * full_tiles + 2 * spare_up
        lower = 3 * full_tiles + spare_up
        row_lengths.extend((upper, lower))
        length -= width
        pair += 1
    shapes = triangles([[0] * width for width in row_lengths])
    return shapes, row_lengths
