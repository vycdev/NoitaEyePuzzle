"""Rebuild the source streams, the pupil triangles, and forward encryption."""

import csv
from itertools import chain
import re
import string
import unicodedata


NAMES = tuple(
    side + str(number)
    for number in range(1, 6)
    for side in ("east", "west")
    if (number, side) != (5, "west")
)
LETTERS = string.ascii_uppercase + "ÅÄÖ"
PREFIX = LETTERS + " "
PALETTE = (PREFIX + "".join(chr(n) for n in range(32, 127) if chr(n) not in PREFIX))[:83]
FINNISH_ORDINALS = (
    "Ensimmäinen Toinen Kolmas Neljäs Viides Kuudes Seitsemäs Kahdeksas Yhdeksäs Kymmenes "
    "Yhdestoista Kahdestoista Kolmastoista Neljästoista Viidestoista Kuudestoista "
    "Seitsemästoista Kahdeksastoista Yhdeksästoista Kahdeskymmenes "
    "Yhdeskolmatta Kahdeskolmatta Kolmaskolmatta Neljäskolmatta Viideskolmatta "
    "Kuudeskolmatta Seitsemäskolmatta Kahdeksaskolmatta Yhdeksäskolmatta Kolmaskymmenes "
    "Yhdesneljättä Kahdesneljättä Kolmasneljättä Neljäsneljättä Viidesneljättä "
    "Kuudesneljättä Seitsemäsneljättä Kahdeksasneljättä Yhdeksäsneljättä Neljäskymmenes "
    "Yhdesviidettä Kahdesviidettä Kolmasviidettä Neljäsviidettä Viidesviidettä "
    "Kuudesviidettä Seitsemäsviidettä Kahdeksasviidettä Yhdeksäsviidettä Viideskymmenes"
).split()


def decode_roman(numeral):
    places = [dict(I=1, V=5, X=10, L=50)[letter] for letter in numeral]
    return sum(
        -amount if idx + 1 < len(places) and amount < places[idx + 1] else amount
        for idx, amount in enumerate(places)
    )


def source_with_locations(path, edition):
    """Split at edition-specific headings, then track letter origins."""
    whole = path.read_text(encoding="utf-8-sig")
    if edition == "EN":
        heading = re.compile(r"^RUNE ([IVXL]+)\.\n[^\n]+\n", re.MULTILINE)
        stop = whole.index("\nTHE END\n", whole.index("\nRUNE L.\n"))
    else:
        heading = re.compile(
            r"^ {2,4}(" + "|".join(FINNISH_ORDINALS) + r") runo\n", re.MULTILINE
        )
        stop = whole.index("\n*** END OF THE PROJECT GUTENBERG EBOOK KALEVALA ***")
    headings = list(heading.finditer(whole, 0, stop))
    tags = [match[1] for match in headings]
    if edition == "EN":
        assert list(map(decode_roman, tags)) == list(range(1, 51))
    else:
        assert tags == FINNISH_ORDINALS
    letters, locations = [], []
    boundaries = [match.start() for match in headings[1:]] + [stop]
    for match, boundary in zip(headings, boundaries):
        first_line = whole.count("\n", 0, match.end()) + 1
        for line_num, line in enumerate(
            whole[match.end():boundary].splitlines(), start=first_line
        ):
            for cluster in re.finditer(r".[\u0300-\u036F]*", line):
                unit = unicodedata.normalize("NFC", cluster[0])
                for char in unicodedata.normalize("NFC", unit.upper()):
                    if char in LETTERS:
                        letters.append(char)
                        locations.append((line_num, cluster.start() + 1))
    return "".join(letters), locations


def pack(digits):
    return (digits[0] * 5 + digits[1]) * 5 + digits[2]


def unpack(value):
    pair, third = divmod(value, 5)
    first, second = divmod(pair, 5)
    assert 0 <= first < 5
    return first, second, third


def strip_slots(size, row0):
    """Return coordinates by triangle ordinal in one physical strip."""
    slots = []
    for local in range(size):
        col = 3 * (local // 2)
        if local % 2:
            slots.append(("down", ((row0 + 1, col + 2), (row0 + 1, col + 1), (row0, col + 2))))
        else:
            slots.append(("up", ((row0, col), (row0, col + 1), (row0 + 1, col))))
    return slots


def slots_from_rows(rows):
    assert len(rows) % 2 == 0
    slots = []
    for row0 in range(0, len(rows), 2):
        upper, lower = rows[row0:row0 + 2]
        size, remainder = divmod(len(upper) + len(lower), 3)
        assert not remainder and size
        strip = strip_slots(size, row0)
        coordinates = [point for _, points in strip for point in points]
        valid = [(row0, col) for col in range(len(upper))]
        valid += [(row0 + 1, col) for col in range(len(lower))]
        assert sorted(coordinates) == valid
        slots.extend(strip)
    return slots


def rows_from_strips(strip_sizes):
    rows = []
    for size in strip_sizes:
        pairs, tail = divmod(size, 2)
        rows.extend(([None] * (pairs * 3 + 2 * tail), [None] * (pairs * 3 + tail)))
    return rows


def groups(slots):
    return {
        direction: [i for i, (kind, _) in enumerate(slots) if direction == kind]
        for direction in ("up", "down")
    }


def encode(text, rows, frame, chart, source, offsets, mode, slip=False):
    """Encrypt entire orientation subsequences first, then weave them into the pupils."""
    slots = slots_from_rows(rows)
    assert len(text) + 1 == len(slots) and len(chart) == len(set(chart)) == len(PALETTE)
    values = [frame] + [None] * len(text)
    trace = [None] * len(text)
    for direction, start in zip(("up", "down"), offsets):
        positions = groups(slots[1:])[direction]
        indexed_plaintext = [(pos, PALETTE.index(text[pos])) for pos in positions]
        for ordinal, (pos, plain) in enumerate(indexed_plaintext):
            address = start + ordinal + int(slip and direction == "up" and ordinal >= 1)
            key = PALETTE.index(source[address])
            rank = (key + (plain if mode == "add" else -plain)) % 83
            values[pos + 1] = chart[rank]
            trace[pos] = (direction, address, key)
    encrypted_rows = [[None] * len(row) for row in rows]
    for (_, coordinates), value in zip(slots, values):
        for (row, column), digit in zip(coordinates, unpack(value)):
            assert encrypted_rows[row][column] is None
            encrypted_rows[row][column] = digit
    assert all(value is not None for value in chain.from_iterable(encrypted_rows))
    return encrypted_rows, values, trace


def reverse_by_lane(values, rows, chart, source, offsets):
    """Obtain additive plaintext ranks by vector lanes, independent of the trial clock."""
    slots = slots_from_rows(rows)
    output = [None] * (len(slots) - 1)
    inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    for (direction, positions), offset in zip(groups(slots[1:]).items(), offsets):
        for position, char in zip(positions, source[offset:offset + len(positions)]):
            output[position] = (inverse[values[position + 1]] - LETTERS.index(char)) % 83
    assert all(rank is not None for rank in output)
    return output


def verify_carriers(csv_path, json_messages):
    """Independently verify every recorded coordinate, digit, type, and plane."""
    with csv_path.open(encoding="utf-8", newline="") as stream:
        physical_csv = list(csv.reader(stream))
    assert physical_csv[0] == ["message", "index", "row_pair", "type", "digits_base5", "value"]
    expected_csv = []
    for name in NAMES:
        message = json_messages[name]
        rows = message["rows"]
        slots = slots_from_rows(rows)
        recorded_values = []
        assert len(slots) == len(message["trigrams"])
        for index, (direction, points) in enumerate(slots):
            digits = [rows[row][column] for row, column in points]
            value = pack(digits)
            pair = points[0][0] // 2
            expected = dict(
                index=index, row_pair=pair, type=direction, coordinates=[list(p) for p in points],
                digits=digits, value=value,
            )
            assert expected == message["trigrams"][index]
            expected_csv.append([name, str(index), str(pair), direction, "".join(map(str, digits)), str(value)])
            recorded_values.append(value)
        assert message["values"] == recorded_values
        pupils = [
            dict(row=row, col=col, x2=2 * col + row % 2, orientation=direction)
            for row, line in enumerate(rows)
            for col, direction in enumerate(line)
        ]
        assert pupils == message["glyphs"]
        assert "".join("".join(map(str, row)) + "5" for row in rows) == message["rendered_stream"]
    assert expected_csv == physical_csv[1:]
    return len(expected_csv), 3 * len(expected_csv)
