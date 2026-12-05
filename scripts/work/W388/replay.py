"""W388 geometry and compatibility replay through physical rows and equality patterns."""

from collections import defaultdict
from itertools import combinations, product
import json
import sys

from screen import DATA, INPUT_NAMES, ROOT, Cell


sys.path.insert(0, str(ROOT / "scripts"))
from corpus import triangles  # noqa: E402


def physical_panel(rows):
    records = triangles(rows)
    cells = tuple(Cell(t["row_pair"], t["type"], "".join(map(str, t["digits"])), t["value"])
                  for t in records)
    locations = tuple(tuple(map(tuple, t["coordinates"])) for t in records)
    return cells, locations


def load_physical():
    raw = json.loads((DATA / "messages.json").read_text(encoding="utf-8"))["messages"]
    panels, coordinates, shapes = [], [], []
    for name in INPUT_NAMES:
        panel, locations = physical_panel(raw[name]["rows"])
        assert [x.glyph for x in panel] == raw[name]["values"]
        assert [list(map(list, positions)) for positions in locations] == [
            triangle["coordinates"] for triangle in raw[name]["trigrams"]
        ]
        panels.append(panel)
        coordinates.append(locations)
        shapes.append(tuple(map(len, raw[name]["rows"])))
    return tuple(panels), tuple(coordinates), tuple(shapes)


def reconstitute(panel, coordinates, shape):
    rows = [[None] * width for width in shape]
    for cell, triangle in zip(panel, coordinates):
        for (row, column), digit in zip(triangle, cell.digits):
            assert rows[row][column] is None
            rows[row][column] = int(digit)
    rebuilt, rebuilt_coordinates = physical_panel(rows)
    assert rebuilt_coordinates == coordinates
    assert rebuilt == panel
    return rebuilt


def geometry(panels, rank_length, maxim_length):
    locations = {}
    for number, panel in enumerate(panels):
        first_by_row = {}
        for raw, cell in enumerate(panel):
            first_by_row.setdefault(cell.row_pair, raw)
        row_starts = sorted(first_by_row.values())[1:]
        for start in range(2, 9):
            end_rank_raw = 1 + start + rank_length
            anchors = {"immediate": end_rank_raw}
            if row_starts and end_rank_raw <= row_starts[0] <= 33:
                anchors["seam"] = row_starts[0]
            for arm, raw in anchors.items():
                if raw + maxim_length <= len(panel):
                    rank = tuple(range(1 + start, end_rank_raw))
                    maxim = tuple(range(raw, raw + maxim_length))
                    locations[(arm, number, start, raw - 1)] = rank, maxim
    return locations


def glyph_windows(panels, locations):
    return {
        key: tuple(tuple(panels[key[1]][raw].glyph for raw in part) for part in spans)
        for key, spans in locations.items()
    }


def pattern(items):
    return tuple(items.index(item) for item in items)


def matrix_assess(windows, panels, rank, maxim):
    columns = list(zip(*(panel[1:] for panel in panels)))
    fork = next((col for col in columns if len(set(col)) > 1), columns[0])
    rank_signature, maxim_signature = pattern(rank), pattern(maxim)
    full_signature = pattern(rank + maxim)
    groups = defaultdict(list)
    local = {}
    for key, (rank_values, maxim_values) in windows.items():
        local[key] = (pattern(rank_values) == rank_signature,
                      pattern(maxim_values) == maxim_signature,
                      pattern(rank_values + maxim_values) == full_signature)
        if local[key][2]:
            groups[(key[0], rank_values, maxim_values)].append(key)

    transfers = set()
    if len(maxim) >= 10:
        for group in groups.values():
            for train, test in product(group, repeat=2):
                if fork[train[1]].glyph != fork[test[1]].glyph:
                    transfers.add((train, test))
    return local, transfers


def evidence(panels, coordinates, locations, key, rank, maxim):
    spans = locations[key]
    return [
        {"field": field, "body": raw - 1, "raw": raw, "letter": letter,
         "glyph": panels[key[1]][raw].glyph, "row_pair": panels[key[1]][raw].row_pair,
         "direction": panels[key[1]][raw].direction, "eyes": coordinates[key[1]][raw]}
        for field, literal, positions in zip(("rank", "maxim"), (rank, maxim), spans)
        for raw, letter in zip(positions, literal)
    ]


def first_conflict(rows):
    for left, right in combinations(range(len(rows)), 2):
        a, b = rows[left], rows[right]
        if (a["letter"] == b["letter"]) != (a["glyph"] == b["glyph"]):
            return a, b
    return None


def reemit(train, held):
    for cell in train + held:
        same_letter = {known["glyph"] for known in train if known["letter"] == cell["letter"]}
        same_glyph = {known["letter"] for known in train if known["glyph"] == cell["glyph"]}
        assert same_letter == {cell["glyph"]}
        assert same_glyph == {cell["letter"]}
