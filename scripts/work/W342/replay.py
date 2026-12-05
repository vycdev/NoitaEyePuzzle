"""Re-encode with physical chart rotations and audit the original triangle layout."""

import csv
import io
import json
from collections import defaultdict, deque
from dataclasses import dataclass
from string import ascii_uppercase


ALPHABET = ascii_uppercase + "ÅÄÖ " + "".join(
    chr(code) for code in range(33, 127) if chr(code) not in ascii_uppercase
)[:53]


@dataclass(frozen=True)
class Panel:
    coordinates: tuple
    digits: tuple
    rows: tuple

    def paint(self, palette):
        image = [[None] * len(row) for row in self.rows]
        assert len(palette) == len(self.coordinates)
        for locations, value in zip(self.coordinates, palette):
            high, rest = divmod(value, 25)
            middle, low = divmod(rest, 5)
            for (row, column), digit in zip(locations, (high, middle, low)):
                image[row][column] = digit
        return tuple(map(tuple, image))


def panels_from_native(json_bytes, csv_bytes, names):
    """Find each triangle by grouping individual physical eyes by triangle role."""
    messages = json.loads(json_bytes)["messages"]
    csv_rows = defaultdict(dict)
    if set(messages) != set(names):
        raise ValueError("Unexpected JSON panel names")
    for cell in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        row = csv_rows[cell["message"]]
        offset = int(cell["index"])
        if offset in row:
            raise ValueError("Duplicate CSV cell")
        row[offset] = cell
    assert set(csv_rows) == set(names)

    role = (((0, 0), (0, 1), (1, 2)), ((0, 2), (1, 1), (1, 0)))
    panels = {}
    for name in names:
        message = messages[name]
        rows = tuple(map(tuple, message["rows"]))
        groups = defaultdict(dict)
        for row_number, row in enumerate(rows):
            for column, digit in enumerate(row):
                block, within_block = divmod(column, 3)
                direction, within_triangle = role[row_number % 2][within_block]
                groups[row_number // 2, block, direction][within_triangle] = (
                    (row_number, column), digit
                )
        assert len(groups) == len(csv_rows[name]) == len(message["trigrams"])
        coordinates, digit_strings, glyph_values = [], [], []
        for index, (pair, _, direction) in enumerate(sorted(groups)):
            triangle = groups[pair, _, direction]
            assert set(triangle) == {0, 1, 2}
            positions, orientations = zip(*(triangle[slot] for slot in range(3)))
            digits = "".join(map(str, orientations))
            kind = ("up", "down")[direction]
            glyph = int(digits, 5)
            reference = csv_rows[name][index]
            assert len(digits) == 3 and all(digit in "01234" for digit in digits)
            assert (digits, pair, kind, glyph) == (
                reference["digits_base5"], int(reference["row_pair"]),
                reference["type"], int(reference["value"]),
            )
            assert message["trigrams"][index] == {
                "index": index, "row_pair": pair, "type": kind,
                "coordinates": [list(point) for point in positions],
                "digits": list(orientations), "value": glyph,
            }
            coordinates.append(positions)
            digit_strings.append(digits)
            glyph_values.append(glyph)
        assert glyph_values == message["values"]
        panel = Panel(tuple(coordinates), tuple(digit_strings), rows)
        assert panel.paint(glyph_values) == rows
        panels[name] = panel
    return panels


class Rotation:
    """Reference cipher. The entire chart moves after each cell is processed."""

    def __init__(self, setting, inventory):
        self.setting = setting
        remaining = list(ALPHABET)
        prefix = []
        for character in setting.keyword:
            if character in remaining:
                prefix.append(character)
                remaining.remove(character)
        self.initial_chart = tuple(inventory[ALPHABET.index(letter)] for letter in prefix + remaining)

    def advance(self, chart, t, letter):
        first, second = "MWYA", "ESA"
        selector = t + ALPHABET.index(letter)
        if self.setting.clock == "exchanged":
            first, second = second, first
        elif self.setting.clock == "open":
            selector = t
        a = ALPHABET.index(first[t % len(first)])
        b = ALPHABET.index(second[selector % len(second)])
        chart.rotate(-self.setting.sign * (a + b))

    def encode(self, plaintext):
        live_chart = deque(self.initial_chart)
        body = [66] if self.setting.external else []
        for t, letter in enumerate(plaintext):
            body.append(live_chart[ALPHABET.index(letter)])
            self.advance(live_chart, t, letter)
        return tuple(body)

    def decode(self, body):
        live_chart = deque(self.initial_chart)
        payload = body[1:] if self.setting.external else body
        plaintext = []
        for t, glyph in enumerate(payload):
            letter = ALPHABET[live_chart.index(glyph)]
            plaintext.append(letter)
            self.advance(live_chart, t, letter)
        return "".join(plaintext)
