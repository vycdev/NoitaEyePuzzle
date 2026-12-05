"""Independent W360 placement, modular matrices, and native-row replay."""

from functools import lru_cache

from scripts.work.W337.replay import digits, draw_rows, read_physical, row_geometry

MODULUS = 83
# W004 ranks transcribed from the source spelling, independently of model.py.
SUFFIX_RANKS = ((11, 8, 12, 1, 18), (17, 14, 1, 14, 19), (12, 4, 0, 19))


def layout(native_geometry, setting):
    """Report absolute raw indices, each block's clock and its fixed coefficients."""
    split = setting.reset.startswith("row-")
    restart = setting.reset in ("row-pair", "body-blocks-row-key")
    keys = [SUFFIX_RANKS[(setting.rotation + index) % 3] for index in range(3)]
    raw_position = 2
    block, previous_row = 0, None
    while raw_position < len(native_geometry):
        end = len(native_geometry)
        if split:
            end = raw_position + 1
            while end < len(native_geometry) and native_geometry[end][0] == native_geometry[raw_position][0]:
                end += 1
        if setting.law == "late":
            yield (raw_position,), None, None
            raw_position += 1
        while raw_position < end:
            row = native_geometry[raw_position][0]
            if restart and row != previous_row:
                block = 0
            a, d, e = (word[block % len(word)] for word in keys)
            after = min(end, raw_position + 3)
            yield tuple(range(raw_position, after)), (a, d, e), block
            raw_position = after
            block += 1
            previous_row = row


def identity(width):
    return tuple(tuple(int(i == j) for j in range(width)) for i in range(width))


def forward_matrix(width, key, parallel):
    if width == 1:
        return ((1,),), (0,)
    a, d, e = key
    if parallel:
        offset = (a, 0) if width == 2 else (a, d, e)
        return identity(width), offset
    if width == 2:
        return ((1, a), (0, 1)), (0, 0)
    return ((1, a, 0), (0, 1, d), (e, e * a % MODULUS, 1)), (0, 0, 0)


@lru_cache(maxsize=None)
def inverse_matrix(matrix):
    width = len(matrix)
    rows = [list(left + right) for left, right in zip(matrix, identity(width))]
    for column in range(width):
        pivot = next(i for i in range(column, width) if rows[i][column] % MODULUS)
        rows[column], rows[pivot] = rows[pivot], rows[column]
        scale = pow(rows[column][column], -1, MODULUS)
        rows[column] = [value * scale % MODULUS for value in rows[column]]
        for i, row in enumerate(rows):
            if i != column:
                factor = row[column]
                rows[i] = [(x - factor * y) % MODULUS for x, y in zip(row, rows[column])]
    assert tuple(tuple(row[:width]) for row in rows) == identity(width)
    return tuple(tuple(row[width:]) for row in rows)


def multiply(matrix, vec):
    return tuple(sum(a * b for a, b in zip(row, vec)) % MODULUS for row in matrix)


def transform(block, matrix, offset, decrypt=False):
    if decrypt:
        shifted = tuple((cipher - add) % MODULUS for cipher, add in zip(block, offset))
        return multiply(inverse_matrix(matrix), shifted)
    return tuple((value + add) % MODULUS for value, add in zip(multiply(matrix, block), offset))


def replay(values, native_geometry, setting, chart, frame=None):
    """Encode ranks if a raw-frame glyph is supplied, otherwise decode raw glyphs."""
    output = [] if frame is None else [frame, 66]
    for indices, key, _ in layout(native_geometry, setting):
        matrix, offset = forward_matrix(len(indices), key, setting.law == "parallel")
        if frame is None:
            block = tuple(chart.index(values[i]) for i in indices)
            output.extend(transform(block, matrix, offset, decrypt=True))
        else:
            block = tuple(values[i - 2] for i in indices)
            output.extend(chart[i] for i in transform(block, matrix, offset))
    return tuple(output)


def plant_panel(widths):
    rows = []
    for width in widths:
        pairs, remainder = divmod(width, 2)
        rows.extend(((0,) * (3 * pairs + 2 * remainder), (0,) * (3 * pairs + remainder)))
    rows = tuple(rows)
    geometry = row_geometry(rows)
    assert len(geometry) == sum(widths)
    return rows, geometry


def physical_values(rows):
    return tuple(
        int("".join(str(rows[r][c]) for r, c in coordinates), 5)
        for _, _, coordinates in row_geometry(rows)
    )
