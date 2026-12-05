"""Lane-wise forward replay, independent inverse, and physical triangle checks."""

import json
from itertools import accumulate
from string import ascii_uppercase

CHARACTERS = (
    ascii_uppercase + "ÅÄÖ " + "".join(
        chr(codepoint) for codepoint in range(33, 127) if not 65 <= codepoint <= 90
    )[:53]
)


def table(seed, numerals):
    order = []
    for char in seed + CHARACTERS:
        if char not in order:
            order.append(char)
    return tuple(numerals[CHARACTERS.index(char)] for char in order)


def wire_indices(plain_ranks, start, arm):
    if arm == "plaintext":
        shifts = accumulate([start] + [p + 1 for p in plain_ranks[:-1]])
        return [(p + r) % 83 for p, r in zip(plain_ranks, shifts)]
    if arm == "frozen":
        return [(p + start) % 83 for p in plain_ranks]
    emitted = []
    offset = start
    for p in plain_ranks:
        q = (p + offset) % 83
        emitted.append(q)
        # Equivalent forward recurrence in the uncharted residue.
        offset = (2 * q - p + 1) % 83
    return emitted


def encode(text, seed, arm, numerals):
    chart = table(seed, numerals)
    framed = [66] + [None] * len(text)
    for lane, initial in enumerate(seed[:5]):
        characters = text[lane::5]
        ranks = [CHARACTERS.index(char) for char in characters]
        wire = wire_indices(ranks, CHARACTERS.index(initial), arm)
        framed[1 + lane::5] = [chart[q] for q in wire]
    return tuple(framed)


def decoded_ranks(wire, start, arm):
    if arm == "plaintext":
        shift = [start] + [q + 1 for q in wire[:-1]]
    elif arm == "frozen":
        shift = [start] * len(wire)
    else:
        shift = accumulate([start] + [q + 1 for q in wire[:-1]])
    return [(q - r) % 83 for q, r in zip(wire, shift)]


def read(body, seed, arm, numerals):
    assert body[0] == 66
    chart = table(seed, numerals)
    result = [""] * (len(body) - 1)
    for lane, initial in enumerate(seed[:5]):
        wire = [chart.index(glyph) for glyph in body[1 + lane::5]]
        ranks = decoded_ranks(wire, CHARACTERS.index(initial), arm)
        result[lane::5] = [CHARACTERS[p] for p in ranks]
    return "".join(result)


def triangle_coordinates(lengths):
    """Derive coordinates by numbering trigrams within each physical row pair."""
    assert len(lengths) % 2 == 0
    for row in range(0, len(lengths), 2):
        pupils = sum(lengths[row:row + 2])
        assert pupils % 3 == 0
        for i in range(pupils // 3):
            col = 3 * (i // 2)
            if i % 2 == 0:
                yield ((row, col), (row, col + 1), (row + 1, col))
            else:
                yield ((row + 1, col + 2), (row + 1, col + 1), (row, col + 2))


def pack(values, coordinates, lengths):
    assert len(values) == len(coordinates)
    rows = [[None] * length for length in lengths]
    for value, triangle in zip(values, coordinates):
        a, rem = divmod(value, 25)
        b, c = divmod(rem, 5)
        for (row, col), digit in zip(triangle, (a, b, c)):
            assert 0 <= digit < 5
            assert rows[row][col] is None
            rows[row][col] = digit
    assert all(value is not None for row in rows for value in row)
    return rows


def read_physical(path, panel_order):
    document = json.loads(path.read_text(encoding="utf-8"))["messages"]
    assert set(document) == set(panel_order)
    panels = []
    for name in panel_order:
        item = document[name]
        rows = item["rows"]
        lengths = tuple(map(len, rows))
        coordinates = tuple(triangle_coordinates(lengths))
        digits = [tuple(rows[row][col] for row, col in triangle) for triangle in coordinates]
        values = tuple(25 * a + 5 * b + c for a, b, c in digits)
        stored = item["trigrams"]
        assert len(stored) == len(values)
        for i, (entry, triangle, triplet, value) in enumerate(zip(stored, coordinates, digits, values)):
            assert entry["index"] == i and entry["row_pair"] == triangle[0][0] // 2
            assert entry["type"] == ("up" if triangle[0][0] % 2 == 0 else "down")
            assert tuple(tuple(c) for c in entry["coordinates"]) == triangle
            assert tuple(entry["digits"]) == triplet and entry["value"] == value
        assert all(g["orientation"] == rows[g["row"]][g["col"]] for g in item["glyphs"])
        assert values == tuple(item["values"])
        assert "5".join("".join(map(str, row)) for row in rows) + "5" == item["rendered_stream"]
        assert pack(values, coordinates, lengths) == rows
        panels.append((values, coordinates, lengths, rows))
    return tuple(panels)
