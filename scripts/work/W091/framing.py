"""Read the numeric packet and independently replay its physical frame."""

import csv
import json
from io import StringIO


NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def csv_values(content):
    panels = {name: {} for name in NAMES}
    for row in csv.DictReader(StringIO(content.decode("utf-8"), newline="")):
        name, index, value = row["message"], int(row["index"]), int(row["value"])
        require(index not in panels[name], f"{name}: duplicate CSV index {index}")
        digits = row["digits_base5"]
        require(len(digits) == 3 and set(digits) <= set("01234") and int(digits, 5) == value,
                f"{name}: CSV digits and value differ at {index}")
        panels[name][index] = value
    result = []
    for name, length in zip(NAMES, LENGTHS):
        by_index = panels[name]
        require(set(by_index) == set(range(length + 1)), f"{name}: wrong raw CSV indices")
        result.append([by_index[index] for index in range(length + 1)])
    return result


def rendered_rows(panel):
    stream = panel["rendered_stream"]
    require(stream.endswith("5"), "No final row delimiter")
    rows = stream[:-1].split("5")
    require(len(rows) % 2 == 0 and all(row and set(row) <= set("01234") for row in rows),
            "Invalid orientation rows")
    require([[int(digit) for digit in row] for row in rows] == panel["rows"],
            "Rendered stream disagrees with JSON rows")
    return rows


def extract_geometry(rows):
    values = []
    for upper, lower in zip(rows[::2], rows[1::2]):
        full_tiles, tail = divmod(len(upper), 3)
        require((tail, len(lower) - 3 * full_tiles) in ((0, 0), (2, 1)), "Partial physical triangle")
        for column in range(0, len(upper), 3):
            values.append(int(upper[column:column + 2] + lower[column], 5))
            if column + 2 < len(upper):
                values.append(int(lower[column + 2] + lower[column + 1] + upper[column + 2], 5))
    return values


def packet_from_inputs(csv_content, json_content):
    numeric = csv_values(csv_content)
    corpus = json.loads(json_content)
    require(corpus["row_delimiter"] == 5, "Wrong row delimiter")
    require(set(corpus["messages"]) == set(NAMES), "Wrong panel set")
    panels = [corpus["messages"][name] for name in NAMES]
    physical = []
    for name, panel, observed in zip(NAMES, panels, numeric):
        extracted = extract_geometry(rendered_rows(panel))
        require(extracted == observed == panel["values"], f"{name}: raw physical and numeric transcripts differ")
        physical.append(extracted)

    bodies = [row[1:] for row in numeric]
    require(tuple(map(len, bodies)) == LENGTHS and all(body[0] == 66 for body in bodies),
            "Wrong body framing")
    chart = sorted({value for body in bodies for value in body})
    require(len(chart) == 83, "Wrong sorted body chart size")
    by_label = {value: rank for rank, value in enumerate(chart)}
    packet = {"id": "W091", "ciphertext": [[by_label[value] for value in body] for body in bodies]}

    # Rank the independent physical transcription by counting lesser labels.
    physical_bodies = [row[1:] for row in physical]
    inventory = {value for body in physical_bodies for value in body}
    ranks = {value: sum(other < value for other in inventory) for value in inventory}
    require([[ranks[value] for value in row] for row in physical_bodies] == packet["ciphertext"],
            "Physical and CSV ranks differ")
    return packet, chart, numeric, panels


def rebuild_rows(values, lengths):
    """Place base-five digits in physical rows using only saved row widths."""
    require(len(lengths) % 2 == 0, "Unpaired rows in rebuild")
    trigrams = iter(values)
    rows = []
    for upper_width, lower_width in zip(lengths[::2], lengths[1::2]):
        full_tiles, tail = divmod(lower_width, 3)
        require((tail, upper_width - 3 * full_tiles) in ((0, 0), (1, 2)), "Bad row widths in rebuild")
        upper, lower = [], []
        for _ in range(full_tiles):
            left, top, bottom = base5_digits(next(trigrams))
            right, middle, tip = base5_digits(next(trigrams))
            upper.extend((left, top, tip))
            lower.extend((bottom, middle, right))
        if tail:
            left, top, bottom = base5_digits(next(trigrams))
            upper.extend((left, top))
            lower.append(bottom)
        rows.extend((upper, lower))
    require(next(trigrams, None) is None, "Trigrams left over at end of rebuild")
    return rows


def base5_digits(value):
    high, rest = divmod(value, 25)
    middle, low = divmod(rest, 5)
    return high, middle, low


def verify_replay(rank_rows, chart, numeric, panels):
    require(tuple(map(len, rank_rows)) == LENGTHS, "Replay used the wrong body lengths")
    counts = []
    for name, ranks, observed, panel in zip(NAMES, rank_rows, numeric, panels):
        values = [observed[0]] + [chart[rank] for rank in ranks]
        require(values == observed, f"{name}: encoded values disagree with the raw sequence")
        rows = rebuild_rows(values, list(map(len, panel["rows"])))
        require(rows == panel["rows"], f"{name}: reconstructed physical rows differ")
        stream = "".join("".join(map(str, row)) + "5" for row in rows)
        require(stream == panel["rendered_stream"], f"{name}: reconstructed rendered stream differs")
        counts.append({
            "message": name,
            "raw_cell_0": observed[0],
            "body_cell_0": values[1],
            "body_cells": len(ranks),
            "raw_trigrams": len(values),
            "physical_rows": len(rows),
            "physical_glyphs": sum(map(len, rows)),
            "row_delimiters": len(rows),
        })
    return counts
