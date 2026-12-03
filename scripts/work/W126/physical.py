"""Independent Porta pair wiring and physical Eye row replay."""

from collections import Counter


def swapped_rows(chart):
    """Build each row by removing and reinstalling its 41 paired labels."""
    rows = []
    left, right, stop = chart[:41], chart[41:82], chart[82]
    for shift in range(41):
        rotated = right[shift:] + right[:shift]
        pairing = dict(zip(left, rotated))
        pairing.update(zip(rotated, left))
        pairing[stop] = stop
        rows.append(tuple(pairing[rank] for rank in range(83)))
    return tuple(rows)


def encode(plaintext, alphabet, driver, chart):
    wiring = swapped_rows(chart)
    cycle = tuple(wiring[alphabet.index(letter) % 41] for letter in driver)
    return tuple(
        bytes(cycle[index % len(cycle)][alphabet.index(letter)]
              for index, letter in enumerate(body))
        for body in plaintext
    )


def physical_triangles(rows):
    """Visit cells according to their vertical pivot, even at a partial end."""
    covered = set()
    for top_row in range(0, len(rows), 2):
        bottom_row = top_row + 1
        assert bottom_row < len(rows)
        top, bottom = rows[top_row], rows[bottom_row]
        for block in range((max(len(top), len(bottom)) + 2) // 3):
            start = 3 * block
            for pivot in (start, start + 2):
                if pivot == start:
                    cells = ((top_row, pivot), (top_row, pivot + 1), (bottom_row, pivot))
                    orientation = "up"
                else:
                    cells = ((bottom_row, pivot), (bottom_row, pivot - 1), (top_row, pivot))
                    orientation = "down"
                valid = [col < len(rows[row]) for row, col in cells]
                if not any(valid):
                    continue
                assert all(valid) and covered.isdisjoint(cells)
                covered.update(cells)
                digits = tuple(rows[row][col] for row, col in cells)
                assert all(0 <= digit < 5 for digit in digits)
                yield top_row // 2, orientation, cells, digits, int("".join(map(str, digits)), 5)
    assert len(covered) == sum(map(len, rows))


def verify_corpus(messages, csv_rows):
    """Normalize from physical rows and compare every derived redundant field."""
    raw_bodies = {}
    for name, message in messages.items():
        rows = message["rows"]
        assert message["rendered_stream"] == "".join(
            "".join(map(str, row)) + "5" for row in rows
        )
        assert [
            (glyph["row"], glyph["col"], glyph["x2"], glyph["orientation"])
            for glyph in message["glyphs"]
        ] == [
            (r, c, 2 * c + r % 2, digit)
            for r, row in enumerate(rows) for c, digit in enumerate(row)
        ]
        triangles = list(physical_triangles(rows))
        assert len(triangles) == len(message["trigrams"]) == len(csv_rows[name])
        for index, (band, orientation, cells, digits, value) in enumerate(triangles):
            assert message["trigrams"][index] == {
                "index": index,
                "row_pair": band,
                "type": orientation,
                "coordinates": list(map(list, cells)),
                "digits": list(digits),
                "value": value,
            }
            assert csv_rows[name][index] == {
                "message": name,
                "index": str(index),
                "row_pair": str(band),
                "type": orientation,
                "digits_base5": "".join(map(str, digits)),
                "value": str(value),
            }
        values = tuple(triangle[-1] for triangle in triangles)
        assert values == tuple(message["values"])
        raw_bodies[name] = values
    return raw_bodies


def restore_rows(message, replayed_body):
    rows = message["rows"]
    triangles = list(physical_triangles(rows))
    digits_by_row = [[None] * len(row) for row in rows]
    raw = [triangles[0][-1], *replayed_body]
    assert len(raw) == len(triangles)
    for value, (_, _, cells, _, _) in zip(raw, triangles):
        high, low = divmod(value, 5)
        first, second = divmod(high, 5)
        for (row, col), digit in zip(cells, (first, second, low)):
            digits_by_row[row][col] = digit
    assert digits_by_row == rows
    return sum(map(len, rows))


def same_trail(before, after):
    """Recount unordered strings of directed symbol pairs without the sampler."""
    before_pairs = Counter(before[index:index + 2] for index in range(len(before) - 1))
    after_pairs = Counter(after[index:index + 2] for index in range(len(after) - 1))
    return (
        len(before) == len(after)
        and before[:1] == after[:1]
        and before[-1:] == after[-1:]
        and before_pairs == after_pairs
        and Counter(before) == Counter(after)
    )
