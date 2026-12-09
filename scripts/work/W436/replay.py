"""Independent native-coordinate reconstruction, inverse and forward replay."""

def shape_triangles(widths):
    """Derive lanes from row dimensions, with no supplied triangle metadata."""
    assert len(widths) % 2 == 0
    result = []
    for row in range(0, len(widths), 2):
        blocks, extra = divmod(widths[row], 3)
        assert extra in (0, 2)
        assert widths[row + 1] == blocks * 3 + (extra == 2)
        for block in range(blocks + (extra == 2)):
            x = block * 3
            result.append(((row, x), (row, x + 1), (row + 1, x)))
            if block < blocks:
                result.append(((row + 1, x + 2), (row + 1, x + 1), (row, x + 2)))
    return tuple(result)


def paint(widths, ranks):
    triangles = shape_triangles(widths)
    assert len(ranks) == len(triangles)
    rows = [[-1] * width for width in widths]
    for rank, triangle in zip(ranks, triangles):
        a, c = divmod(rank, 5)
        a, b = divmod(a, 5)
        assert 0 <= a < 5
        for (row, col), digit in zip(triangle, (a, b, c)):
            assert rows[row][col] == -1
            rows[row][col] = digit
    assert all(-1 not in row for row in rows)
    return tuple(map(tuple, rows))


def clock_index(widths, row, col, restart, padded=False):
    """Direct coordinate formula. The first pair's first 3 pupils per row are held."""
    pair_row = row - row % 2
    if pair_row == 0 and col < 3:
        return None
    local = (widths[pair_row] if row % 2 else 0) + col
    if padded:
        return sum(widths[:pair_row]) + local if restart == "panel" else local
    if restart == "panel":
        return local - (6 if row % 2 else 3) if pair_row == 0 else sum(widths[:pair_row]) + local - 6
    return local - (6 if row % 2 else 3) if pair_row == 0 else local


def transform(rows, bits, signed_step, restart, phase=0, padded=False):
    """Apply a coordinate clock to forward directions or invert the same clock."""
    widths = tuple(map(len, rows))
    transformed = []
    for r, line in enumerate(rows):
        changed = []
        for c, digit in enumerate(line):
            index = clock_index(widths, r, c, restart, padded)
            shift = 0 if index is None else signed_step * bits[(index + phase) % len(bits)]
            changed.append((digit + shift) % 5)
        transformed.append(tuple(changed))
    return tuple(transformed)


def read(rows):
    triangles = shape_triangles(tuple(map(len, rows)))
    return tuple(int("".join(str(rows[r][c]) for r, c in triangle), 5) for triangle in triangles)


