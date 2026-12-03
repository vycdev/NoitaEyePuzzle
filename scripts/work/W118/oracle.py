"""Independent coordinate enumeration and physical row replay for W118."""

from itertools import product


def chart(head, alphabet, width):
    head = head.replace(" ", "")
    order = sorted(alphabet, key=lambda symbol: (
        head.index(symbol) if symbol in head else len(head) + alphabet.index(symbol)
    ))
    order.append(None)
    return [order[start:start + width] for start in range(0, len(order), width)]


def tables(left, right):
    """Enumerate coordinates of the two transmitted stops first."""
    heights = range(len(left))
    widths = range(len(left[0]))
    inverse = {}
    for row_first, col_first, row_second, col_second in product(
        heights, widths, heights, widths
    ):
        ciphertext = (right[row_first][col_first], left[row_second][col_second])
        plaintext = (left[row_first][col_second], right[row_second][col_first])
        inverse[ciphertext] = plaintext
    forward = {plaintext: ciphertext for ciphertext, plaintext in inverse.items()}
    assert len(forward) == len(inverse) == 84**2
    return forward, inverse


def apply(text, table, phase):
    pairs = zip(text[phase::2], text[phase + 1::2])
    middle = [symbol for pair in pairs for symbol in table[pair]]
    return list(text[:phase]) + middle + list(text[phase + len(middle):])


def physical_slots(rows):
    # Each tuple is (triangle direction, digit position) for a physical column.
    orientations = (((0, 0), (0, 1), (1, 2)), ((0, 2), (1, 1), (1, 0)))
    slots = {}
    assert len(rows) % 2 == 0
    for row, values in enumerate(rows):
        assert values
        for column, value in enumerate(values):
            assert 0 <= value <= 4
            block, offset = divmod(column, 3)
            direction, digit = orientations[row % 2][offset]
            slots.setdefault((row // 2, block, direction), {})[digit] = (row, column)
    ordered = []
    for (row_pair, _, direction), positions in sorted(slots.items()):
        assert set(positions) == {0, 1, 2}
        ordered.append((row_pair, ("up", "down")[direction], tuple(
            positions[digit] for digit in range(3)
        )))
    return ordered


def read_physical(rows, slots):
    return [
        int("".join(str(rows[row][column]) for row, column in cells), 5)
        for _, _, cells in slots
    ]


def write_physical(values, source_rows, slots):
    assert len(values) == len(slots)
    rebuilt = [[None] * len(row) for row in source_rows]
    for value, (_, _, cells) in zip(values, slots):
        assert 0 <= value < 125
        for (row, column), place in zip(cells, (25, 5, 1)):
            assert rebuilt[row][column] is None
            rebuilt[row][column] = value // place % 5
    assert all(None not in row for row in rebuilt)
    return rebuilt
