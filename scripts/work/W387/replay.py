"""Independent W387 cycle and physical-frame oracle."""

import json
from itertools import product


PRINTED = {
    "portal": "A D# E G",
    "bomb": "G D E D",
    "worm": "D E A E D#",
}
NOTES = {name: index for index, name in enumerate("A D D# E G".split())}


def cycle_tables():
    """Form the whole 125-cell permutation before masking any ranks."""
    grid = list(product(range(5), repeat=3))
    tables = {}
    for delta in grid:
        cycles = []
        pending = set(range(125))
        while pending:
            start = min(pending)
            cycle = []
            rank = start
            while rank in pending:
                cycle.append(rank)
                pending.remove(rank)
                xyz = grid[rank]
                rank = grid.index(tuple((x + d) % 5 for x, d in zip(xyz, delta)))
            assert rank == start
            cycles.append(cycle)

        directions = {-1: [None] * 83, 1: [None] * 83}
        for cycle in cycles:
            retained = [(index, rank) for index, rank in enumerate(cycle) if rank < 83]
            for index, (pos, rank) in enumerate(retained):
                for sign, table in directions.items():
                    next_pos, target = retained[(index + sign) % len(retained)]
                    steps = ((next_pos - pos) * sign) % len(cycle) or len(cycle)
                    table[rank] = (target, steps)
        assert all(None not in table for table in directions.values())
        tables[delta] = directions
    return tables


def schedule(tune, direction, remap):
    notes = PRINTED[tune].split()
    if direction == "reverse":
        notes.reverse()
    extended = [remap[NOTES[note]] for note in notes + notes[:2]]
    return list(zip(extended, extended[1:], extended[2:]))


def translate(body, setting, tables, sign):
    windows = schedule(*setting)
    return [tables[windows[t % len(windows)]][sign][value]
            for t, value in enumerate(body)]


def layout(rows):
    """Return the ordered trio of coordinates for each local triangle."""
    triangles = []
    for index in range(0, len(rows), 2):
        top, bottom = rows[index:index + 2]
        up_count = (len(top) + 1) // 3
        down_count = len(top) // 3
        assert len(bottom) == up_count + 2 * down_count
        for cell in range(up_count):
            left = 3 * cell
            triangles.append(((index, left), (index, left + 1), (index + 1, left)))
            if cell < down_count:
                triangles.append(((index + 1, left + 2), (index + 1, left + 1), (index, left + 2)))
    flat = [point for triangle in triangles for point in triangle]
    assert len(flat) == len(set(flat)) == sum(map(len, rows))
    return triangles


def read_physical(path, panel_names):
    raw = json.loads(path.read_text(encoding="utf-8"))["messages"]
    panels = []
    for name in panel_names:
        panel = raw[name]
        rows = panel["rows"]
        coords = layout(rows)
        digits = ["".join(str(rows[r][c]) for r, c in triangle) for triangle in coords]
        values = [int(glyph, 5) for glyph in digits]
        assert values == panel["values"]
        panels.append((rows, coords, digits, values))
    return panels


def pack(values, coords, shape):
    assert len(values) == len(coords)
    rows = [[-1] * length for length in shape]
    for value, triangle in zip(values, coords):
        digits = (value // 25, value // 5 % 5, value % 5)
        assert 0 <= value < 125
        for (r, c), digit in zip(triangle, digits):
            assert rows[r][c] == -1
            rows[r][c] = digit
    assert all(-1 not in row for row in rows)
    return rows
