"""Rebuild pupil rows from the CSV and replay the disk law by string rotation."""

import csv
from itertools import groupby
from functools import lru_cache

from work.W304.replay import source_rings


def source(path):
    titles, alphabet, rings = source_rings(path)
    return tuple(titles[:9]), alphabet, rings[:9]


def csv_panels(stream, names):
    panels = {name: [] for name in names}
    for row in csv.DictReader(stream):
        panel = panels[row["message"]]
        assert int(row["index"]) == len(panel)
        digits = row["digits_base5"]
        assert len(digits) == 3 and set(digits) <= set("01234")
        assert int(digits, 5) == int(row["value"])
        panel.append((int(row["row_pair"]), row["type"], digits))
    return panels


def pack(values, widths):
    """Make a second-file representation of supplied synthetic trigrams."""
    assert len(values) == sum(widths)
    start = 0
    panel = []
    for pair, width in enumerate(widths):
        for i, value in enumerate(values[start:start + width]):
            a, rest = divmod(value, 25)
            b, c = divmod(rest, 5)
            kind = "down" if i % 2 else "up"
            panel.append((pair, kind, f"{a}{b}{c}"))
        start += width
    return panel


def unpack(panel):
    """Read each CSV pair in order. A full motif contributes an up/down pair."""
    rows = []
    columns = []
    values = []
    for pair, group in groupby(panel, key=lambda cell: cell[0]):
        assert pair == len(rows) // 2
        top, bottom = [], []
        upward = None
        for _, kind, digits in group:
            values.append(int(digits, 5))
            if upward is None:
                assert kind == "up"
                columns.append(len(top))
                upward = digits
            else:
                assert kind == "down"
                columns.append(len(top) + 1)
                a, b, c = map(int, upward)
                d, e, f = map(int, digits)
                top.extend((a, b, f))
                bottom.extend((c, e, d))
                upward = None
        if upward is not None:
            a, b, c = map(int, upward)
            top.extend((a, b))
            bottom.append(c)
        assert top and bottom
        rows.extend((top, bottom))
    return rows, columns, values


@lru_cache(maxsize=None)
def turned(wheel, displacement):
    displacement %= len(wheel)
    return wheel[displacement:] + wheel[:displacement]


def encode(text, columns, frame, sign, order, rings, alphabet, chart):
    assert len(text) == len(columns)
    base_rank = {char: i for i, char in enumerate(alphabet)}
    moved = tuple(turned(rings[wheel], sign * frame) for wheel in order)
    return [frame] + [
        chart[base_rank[moved[col % 9][base_rank[char]]]]
        for char, col in zip(text, columns)
    ]


def replay_rows(text, columns, frame, sign, order, source_data, chart, csv_panel):
    _, alphabet, rings = source_data
    values = encode(text, columns[1:], frame, sign, order, rings, alphabet, chart)
    assert len(values) == len(csv_panel)
    wire = []
    for value, (pair, kind, digits) in zip(values, csv_panel):
        a, rest = divmod(value, 25)
        b, c = divmod(rest, 5)
        replayed = f"{a}{b}{c}"
        assert replayed == digits
        wire.append((pair, kind, replayed))
    rows, physical_columns, raw_values = unpack(wire)
    assert physical_columns == columns and raw_values == values
    return rows
