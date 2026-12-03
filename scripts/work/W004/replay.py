"""Verify W004 by independently evaluating the encoder at each position."""

import csv
from bisect import bisect_right
from collections import defaultdict
from string import ascii_uppercase


def read_trigram_digits(path):
    rows = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as stream:
        for item in csv.DictReader(stream):
            digits = item["digits_base5"]
            if len(digits) != 3 or any(digit not in "01234" for digit in digits):
                raise ValueError(f"Invalid trigram digits: {digits!r}")
            index = int(item["index"])
            row = rows[item["message"]]
            if index in row:
                raise ValueError(f"Duplicate CSV index: {item['message']} {index}")
            row[index] = int(digits, 5)
    return {name: [row[index] for index in range(len(row))] for name, row in rows.items()}


def encode(text, key, schedule, chart):
    alphabet = ascii_uppercase + "ÅÄÖ " + "".join(
        chr(codepoint)
        for codepoint in range(33, 127)
        if chr(codepoint) not in ascii_uppercase
    )[:53]
    glyphs = [66]
    for position, letter in enumerate(text):
        clock = max(0, position - 1) if schedule == "late" else position
        if schedule == "unbroken":
            key_index = clock
        else:
            cycles, within = divmod(clock, 27)
            skipped = 6 * cycles + bisect_right((1, 5, 7, 15, 20, 27), within)
            key_index = clock + skipped
        shift = alphabet.index(key[key_index % len(key)])
        glyphs.append(chart[(alphabet.index(letter) + shift) % 83])
    return glyphs
