"""Independent W282 coordinate rotation and physical orientation replay."""

from collections import defaultdict
from itertools import cycle


# W004 ranks of SUMMONPORTAL, transcribed as an independent clock check.
KEY_RANKS = (18, 20, 12, 12, 14, 13, 15, 14, 17, 19, 0, 11)


def block_visits(width, reflected, reverse_ew):
    if reflected is None:
        return tuple(range(width))
    left = 2 if reflected else 0
    holes = tuple((row, col) for row in (0, 1) for col in (left, left + 1))
    orientations = []
    for _ in range(4):
        orientations.append(sorted(4 * row + col for row, col in holes))
        holes = tuple((col, 3 - row) for row, col in holes)
    turns = (0, 2, 3, 1) if reverse_ew else (0, 2, 1, 3)
    return tuple(index for turn in turns for index in orientations[turn] if index < width)


def positions(size, reflected, reverse_ew):
    return tuple(
        start + index
        for start in range(0, size, 16)
        for index in block_visits(min(16, size - start), reflected, reverse_ew)
    )


def encode(text, setting, alphabet, chart, frame):
    clock = cycle(KEY_RANKS)
    shifted = tuple(
        chart[(alphabet.index(char) + setting.sign * next(clock)) % 83] for char in text
    )
    indices = positions(len(text), setting.reflected, setting.reverse_ew)
    return (frame,) + tuple(shifted[index] for index in indices)


def original_rows(message):
    rows = tuple(tuple(map(int, row)) for row in message["rendered_stream"].removesuffix("5").split("5"))
    assert message["rendered_stream"].endswith("5")
    assert rows == tuple(map(tuple, message["rows"]))
    assert len(rows) % 2 == 0
    return rows


def physical_layout(rows):
    """Gather each raw eye by triangle and digit slot before ordering triangles."""
    groups = defaultdict(dict)
    digit_slots = (((0, 0), (0, 1), (1, 2)), ((0, 2), (1, 1), (1, 0)))
    for row_index, row in enumerate(rows):
        pair, parity = divmod(row_index, 2)
        for column, digit in enumerate(row):
            assert 0 <= digit < 5
            block, offset = divmod(column, 3)
            triangle, slot = digit_slots[parity][offset]
            slots = groups[pair, block, triangle]
            assert slot not in slots
            slots[slot] = (row_index, column)
    layout = []
    for (pair, _, triangle), slots in sorted(groups.items()):
        assert slots.keys() == {0, 1, 2}
        layout.append((pair, "up" if triangle == 0 else "down", tuple(slots[index] for index in range(3))))
    return tuple(layout)


def read_physical(rows, layout):
    return tuple(
        (pair, direction, "".join(str(rows[row][col]) for row, col in cells))
        for pair, direction, cells in layout
    )


def scatter(values, layout, shape):
    assert len(values) == len(layout)
    rows = [[-1] * length for length in shape]
    for glyph, (_, _, cells) in zip(values, layout):
        quotient, third = divmod(glyph, 5)
        first, second = divmod(quotient, 5)
        for digit, (row, column) in zip((first, second, third), cells):
            assert 0 <= digit < 5 and rows[row][column] == -1
            rows[row][column] = digit
    assert all(-1 not in row for row in rows)
    return tuple(map(tuple, rows))


def null_rows(records, body, layout, shape):
    """Construct an expected shuffled panel using the original CSV digit spellings."""
    digits_by_glyph = {int(digits, 5): digits for _, _, digits in records[1:]}
    digit_stream = (records[0][2],) + tuple(digits_by_glyph[glyph] for glyph in body)
    coordinate_digit = {
        cell: int(digit)
        for (_, _, cells), digits in zip(layout, digit_stream)
        for cell, digit in zip(cells, digits)
    }
    assert len(coordinate_digit) == sum(shape)
    return tuple(tuple(coordinate_digit[row, col] for col in range(size)) for row, size in enumerate(shape))
