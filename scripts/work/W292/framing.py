"""Reconstruct the frozen body ranks and check their physical framing."""

import csv
import itertools
from typing import NamedTuple


NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
CSV_FIELDS = ("message", "index", "row_pair", "type", "digits_base5", "value")


class Triangle(NamedTuple):
    pair: int
    direction: str
    digits: tuple
    glyph: int


def read_csv(lines):
    reader = csv.DictReader(lines)
    if tuple(reader.fieldnames) != CSV_FIELDS:
        raise ValueError("Unexpected trigram CSV header")
    wire = {name: [] for name in NAMES}
    for row in reader:
        name, index = row["message"], int(row["index"])
        if name not in wire or index != len(wire[name]):
            raise ValueError(f"{name}: misindexed CSV triangle {index}")
        digits = row["digits_base5"]
        glyph = int(row["value"])
        if len(digits) != 3 or any(char not in "01234" for char in digits) or int(digits, 5) != glyph:
            raise ValueError(f"{name}: CSV digits disagree with value at {index}")
        wire[name].append(Triangle(int(row["row_pair"]), row["type"], tuple(map(int, digits)), glyph))
    if any(len(wire[name]) < 2 for name in NAMES):
        raise ValueError("Missing frame or arithmetic body")
    return wire


def restore_rows(wire):
    """Invert the CSV triangles without using the physical-row decoder."""
    rows = []
    for expected, (pair, group) in enumerate(itertools.groupby(wire, key=lambda cell: cell.pair)):
        if pair != expected:
            raise ValueError(f"Expected row pair {expected}, got {pair}")
        upper, lower = [], []
        for offset, cell in enumerate(group):
            left, middle, right = cell.digits
            if offset % 2 == 0 and cell.direction == "up":
                upper.extend((left, middle))
                lower.append(right)
            elif offset % 2 == 1 and cell.direction == "down":
                lower.extend((middle, left))
                upper.append(right)
            else:
                raise ValueError(f"Unexpected direction at row pair {pair}, triangle {offset}")
        rows.extend((upper, lower))
    return rows


def read_physical(messages, read_triangles):
    """Derive each value directly from independently stored eye orientations."""
    if set(messages) != set(NAMES):
        raise ValueError("Unexpected JSON message names")
    wire = {}
    for index, name in enumerate(NAMES):
        message = messages[name]
        rows = message["rows"]
        if message["engine_id"] != index or any(d not in range(5) for row in rows for d in row):
            raise ValueError(f"{name}: unexpected engine index or eye orientation")
        observed = read_triangles(rows)
        wire[name] = [
            Triangle(cell["row_pair"], cell["type"], tuple(cell["digits"]), cell["value"])
            for cell in observed
        ]
        stream = "".join("".join(map(str, row)) + "5" for row in rows)
        if not (observed == message["trigrams"]
                and [cell.glyph for cell in wire[name]] == message["values"]
                and stream == message["rendered_stream"]):
            raise ValueError(f"{name}: physical rows disagree with stored JSON fields")
    return wire


def compare_wires(csv_wire, physical_wire, physical_rows):
    for name in NAMES:
        if csv_wire[name] != physical_wire[name] or restore_rows(csv_wire[name]) != physical_rows[name]:
            raise ValueError(f"{name}: CSV and physical rows disagree")


def frame_packet(wire):
    chart = tuple(sorted({cell.glyph for name in NAMES for cell in wire[name][1:]}))
    rank = {glyph: value for value, glyph in enumerate(chart)}
    frames = [wire[name][0].glyph for name in NAMES]
    ciphers = [[rank[cell.glyph] for cell in wire[name][1:]] for name in NAMES]
    return chart, frames, ciphers


def forward(plain, key):
    """Accumulate each plaintext cell's contribution to its three outputs."""
    cipher = list(plain)
    a, b = key
    for index, rank in enumerate(plain):
        if index + 1 < len(plain):
            cipher[index + 1] += a * rank
        if index + 2 < len(plain):
            cipher[index + 2] += b * rank
    return [value % 83 for value in cipher]


def glyph_cell(cell, glyph):
    first, rest = divmod(glyph, 25)
    middle, last = divmod(rest, 5)
    return Triangle(cell.pair, cell.direction, (first, middle, last), glyph)


def replay(wire, physical_rows, chart, frames, plaintext, key):
    """Forward-emit a selected plaintext all the way to physical orientations."""
    if len(plaintext) != len(NAMES) or len(key) != 2 or any(a not in range(1, 83) for a in key):
        raise ValueError("Invalid selected packet dimensions or key")
    cipher_cells = 0
    orientations = 0
    for index, name in enumerate(NAMES):
        glyphs = [frames[index], *(chart[rank] for rank in forward(plaintext[index], key))]
        expected = wire[name]
        if len(glyphs) != len(expected):
            raise ValueError(f"{name}: forward replay has a different length")
        rebuilt = [glyph_cell(cell, glyph) for cell, glyph in zip(expected, glyphs)]
        if rebuilt != expected or restore_rows(rebuilt) != physical_rows[name]:
            raise ValueError(f"{name}: forward replay disagrees with wire input")
        cipher_cells += len(glyphs) - 1
        orientations += 3 * len(glyphs)
    return {"bodies": len(NAMES), "cipher_cells": cipher_cells, "frames": len(NAMES),
            "physical_orientations": orientations}


def opening_veto(heads, palettes):
    """At zero reset the forward polynomial preserves the constant term."""
    return {language: [rank not in palette for rank in heads] for language, palette in palettes.items()}
