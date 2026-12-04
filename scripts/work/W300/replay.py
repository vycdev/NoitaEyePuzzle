"""Independent forward replay using cyclic scatter and physical eye positions."""

import json
from itertools import permutations
from math import prod

from corpus import NAMES, triangles

PITCH_NAMES = (("G", "D#", "G", "E", "A"), ("E", "C", "B", "G#", "F"))
CHROMATIC = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
SOURCE_PITCHES = tuple(tuple(CHROMATIC.index(note) for note in row) for row in PITCH_NAMES)


def convolve(block, row, transpose, diagonal):
    """Scatter a source cell's weighted contributions around the cyclic block."""
    width = len(block)
    output = [diagonal * rank for rank in block]
    direction = 1 if transpose else -1
    for source, rank in enumerate(block):
        for lag, coefficient in enumerate(row[:width]):
            output[(source + direction * lag) % width] += rank * coefficient
    return tuple(value % 83 for value in output)


def determinant(block_width, phase, transpose, diagonal):
    """Exact determinant from the independently scattered unit columns."""
    basis = [tuple(int(index == active) for index in range(block_width))
             for active in range(block_width)]
    # Reduce unit-column output only after the signed integer determinant.
    row = SOURCE_PITCHES[phase]
    columns = []
    for source, unit in enumerate(basis):
        column = [diagonal * rank for rank in unit]
        for lag, coefficient in enumerate(row[:block_width]):
            direction = 1 if transpose else -1
            column[(source + direction * lag) % block_width] += coefficient
        columns.append(column)

    total = 0
    for assignment in permutations(range(block_width)):
        inversions = sum(a > b for index, a in enumerate(assignment) for b in assignment[index + 1:])
        total += (-1) ** inversions * prod(columns[j][i] for j, i in enumerate(assignment))
    return total


def encode(plain_ranks, clear, panel, setting, chart, rows=SOURCE_PITCHES, width=5):
    """Use an independently indexed block schedule and cumulative scatter."""
    starting_row = setting.starts[panel]
    encoded = list(clear)
    for block_number, start in enumerate(range(0, len(plain_ranks), width)):
        block = plain_ranks[start:start + width]
        if not setting.identity:
            row = rows[(starting_row + block_number) % 2]
            block = convolve(block, row, setting.transpose, setting.diagonal)
        encoded.extend(chart[rank] for rank in block)
    return tuple(encoded)


def geometry(path):
    """Build the replay reference from physical rows and audit stored triangles."""
    source = json.loads(path.read_text(encoding="utf-8"))["messages"]
    panels = []
    for panel_index, name in enumerate(NAMES):
        record = source[name]
        assert record["engine_id"] == panel_index
        physical_rows = record["rows"]
        cells = triangles(physical_rows)
        assert cells == record["trigrams"]
        glyphs = tuple(cell["value"] for cell in cells)
        assert glyphs == tuple(record["values"])
        panels.append((physical_rows, cells, glyphs))
    return panels


def render_physical(glyphs, physical, cells):
    """Expand re-encrypted values to their physical triangle coordinates."""
    assert len(glyphs) == len(cells)
    rebuilt = [[None] * len(row) for row in physical]
    for glyph, cell in zip(glyphs, cells):
        digits = (glyph // 25, glyph // 5 % 5, glyph % 5)
        for (row, column), digit in zip(cell["coordinates"], digits):
            assert rebuilt[row][column] is None
            rebuilt[row][column] = digit
    assert rebuilt == physical
