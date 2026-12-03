"""Independent forward and physical replay for W156."""

import csv
import io
import json
from string import ascii_uppercase

from corpus import NAMES, triangles


ALPHABET = ascii_uppercase + "ÅÄÖ " + "".join(
    chr(codepoint)
    for codepoint in range(33, 127)
    if chr(codepoint) not in ascii_uppercase
)[:53]


def forward(plaintext, words, slope, phase, chart, clock=0):
    strips = tuple("".join(dict.fromkeys(word + ALPHABET)) for word in words)
    slopes = (1, slope)
    output = []
    for start in range(0, len(plaintext), 2):
        pair = plaintext[start:start + 2]
        t = start // 2 + clock
        vector = tuple(
            ALPHABET.index(strips[lane][(ALPHABET.index(letter) + slopes[lane] * t + phase) % 83])
            for lane, letter in enumerate(pair)
        )
        matrix = ((1, 1), (1, 2)) if len(vector) == 2 else ((1,),)
        output.extend(chart[sum(a * b for a, b in zip(row, vector)) % 83] for row in matrix)
    return output


def read_physical(csv_bytes, json_bytes):
    messages = json.loads(json_bytes)["messages"]
    assert set(messages) == set(NAMES)
    entries = {name: [] for name in NAMES}
    for entry in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        entries[entry["message"]].append(entry)

    physical = {}
    for name in NAMES:
        message = messages[name]
        rows = message["rows"]
        slots = triangles(rows)
        values = [slot["value"] for slot in slots]
        assert message["trigrams"] == slots
        assert message["values"] == values
        assert message["rendered_stream"] == "".join(
            "".join(map(str, row)) + "5" for row in rows
        )
        assert entries[name] == [
            {
                "message": name, "index": str(slot["index"]),
                "row_pair": str(slot["row_pair"]), "type": slot["type"],
                "digits_base5": "".join(map(str, slot["digits"])),
                "value": str(slot["value"]),
            }
            for slot in slots
        ]
        physical[name] = (rows, slots, values)
    return physical


def restore(values, rows, slots):
    assert len(values) == len(slots)
    output = [[None] * len(row) for row in rows]
    for value, slot in zip(values, slots):
        assert 0 <= value < 125
        digits = (value // 25, value // 5 % 5, value % 5)
        for (row, column), digit in zip(slot["coordinates"], digits):
            assert output[row][column] is None
            output[row][column] = digit
    assert all(value is not None for row in output for value in row)
    return output


def synthetic_rows(values):
    """Lay out up to ten full pairs per paired row, with no trailing padding."""
    digits = [tuple(int(digit) for digit in base5_triple(value)) for value in values]
    rows = []
    for start in range(0, len(digits), 20):
        upper, lower = [], []
        block = digits[start:start + 20]
        for index in range(0, len(block), 2):
            a, b, c = block[index]
            upper.extend((a, b))
            lower.append(c)
            if index + 1 < len(block):
                d, e, f = block[index + 1]
                upper.append(f)
                lower.extend((e, d))
        rows.extend((upper, lower))
    return rows


def base5_triple(value):
    output = ""
    for _ in range(3):
        value, digit = divmod(value, 5)
        output = str(digit) + output
    assert value == 0
    return output


def independently_eligible(left, right, length, lengths):
    """Find matching coordinates covered by full digraph blocks on both sides."""
    allowed = []
    for (name, start), size in zip((left, right), lengths):
        covered = set()
        for pair_start in range(0, size - 1, 2):
            if start <= pair_start and pair_start + 1 < start + length:
                covered.update((pair_start - start, pair_start + 1 - start))
        allowed.append(covered)
    return sorted(allowed[0] & allowed[1])
