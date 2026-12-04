"""Independent substitution rows and physical Eye replay for W241."""

from itertools import cycle


def substitution_rows(input_chart, output_chart, base, glyphs):
    """Build the whole forward tableau by rotating a physical glyph row."""
    glyph_for_character = dict(zip(base, glyphs))
    first_row = [glyph_for_character[character] for character in output_chart]
    return {
        key: dict(zip(input_chart, first_row[offset:] + first_row[:offset]))
        for offset, key in enumerate(input_chart)
    }


def encode(body, key, rows):
    return [rows[letter][character] for character, letter in zip(body, cycle(key))]


def trace(rows):
    """Trace complete up/down triangles and prove they partition the pupils."""
    assert len(rows) % 2 == 0
    expected = {(r, c) for r, line in enumerate(rows) for c in range(len(line))}
    assert all(0 <= value <= 4 for line in rows for value in line)
    cells, claimed = [], set()
    for r in range(0, len(rows), 2):
        width = max(len(rows[r]), len(rows[r + 1]))
        for c in range(0, width, 3):
            for kind, coords in (
                ("up", ((r, c), (r, c + 1), (r + 1, c))),
                ("down", ((r + 1, c + 2), (r + 1, c + 1), (r, c + 2))),
            ):
                if expected.isdisjoint(coords):
                    continue
                assert expected.issuperset(coords) and claimed.isdisjoint(coords)
                claimed.update(coords)
                digits = "".join(str(rows[y][x]) for y, x in coords)
                cells.append((r // 2, kind, digits, int(digits, 5), coords))
    assert claimed == expected
    return cells


def replay_panel(body, key, tableau, traced, physical):
    glyphs = [traced[0][3]] + encode(body, key, tableau)
    assert glyphs == [cell[3] for cell in traced]
    replayed = [[None] * len(row) for row in physical]
    for glyph, cell in zip(glyphs, traced):
        first_two, last = divmod(glyph, 5)
        first, middle = divmod(first_two, 5)
        for (r, c), digit in zip(cell[4], (first, middle, last)):
            replayed[r][c] = digit
    assert replayed == physical
    return len(glyphs) - 1
