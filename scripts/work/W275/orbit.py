"""Independent forward encoding by deleting holes from complete orbits."""

from functools import lru_cache


# Rebuild the rank order without using the trial's chart, step or walk helpers.
_HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
LETTERS = _HEAD + "".join(c for c in map(chr, range(33, 127)) if c not in _HEAD)[:53]
_CLOCKS = tuple(zip("MUNA" * 5, "LINTU" * 4))


@lru_cache(maxsize=None)
def forward_table(layout, row_shift, column_shift):
    locations = [(r, c) for r in range(9) for c in range(10)]
    by_rank = locations if layout == "row" else sorted(locations, key=lambda pair: pair[::-1])
    occupied = {point: rank for rank, point in enumerate(by_rank[:83])}
    permutation = {point: ((point[0] + row_shift) % 9, (point[1] + column_shift) % 10)
                   for point in locations}
    remaining = set(locations)
    table = [None] * 83
    for start in locations:
        if start not in remaining:
            continue
        points = []
        cursor = start
        while cursor in remaining:
            points.append(cursor)
            remaining.remove(cursor)
            cursor = permutation[cursor]
        assert cursor == start
        retained = [occupied[point] for point in points if point in occupied]
        for left, right in zip(retained, retained[1:] + retained[:1]):
            table[left] = right
    assert sorted(table) == list(range(83))
    return tuple(table)


def clock_tables(layout, west_swap, sign, axis):
    tables = []
    for words in _CLOCKS:
        if west_swap:
            words = words[::-1]
        r, c = (ord(letter) - ord("A") for letter in words)
        if axis == "row":
            c = 0
        elif axis == "column":
            r = 0
        tables.append(forward_table(layout, sign * r % 9, sign * c % 10))
    return tables


def encode(text, west, layout, west_swap, sign, axis, chart):
    tables = clock_tables(layout, west and west_swap, sign, axis)
    return [chart[tables[t % len(tables)][LETTERS.index(letter)]] for t, letter in enumerate(text)]
