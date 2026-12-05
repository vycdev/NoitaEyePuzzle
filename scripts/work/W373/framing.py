"""Independent physical and tabular reconstruction for W373."""

import csv
import json
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
PANELS = tuple(f"{side}{number}" for number in range(1, 6) for side in "EW")[:-1]
NAME = {panel: ("east" if panel[0] == "E" else "west") + panel[1:] for panel in PANELS}


@dataclass(frozen=True)
class Cell:
    raw: int
    row_pair: int
    direction: str
    digits: tuple
    value: int


def load_csv():
    tables = {panel: [] for panel in PANELS}
    lookup = {name: panel for panel, name in NAME.items()}
    with (ROOT / "data/derived/trigrams.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            table = tables[lookup[row["message"]]]
            digits = tuple(map(int, row["digits_base5"]))
            cell = Cell(int(row["index"]), int(row["row_pair"]), row["type"], digits, int(row["value"]))
            assert cell.raw == len(table)
            assert len(digits) == 3 and all(0 <= digit < 5 for digit in digits)
            assert int(row["digits_base5"], 5) == cell.value
            table.append(cell)
    return {panel: tuple(table) for panel, table in tables.items()}


def load_json():
    payload = json.loads((ROOT / "data/derived/messages.json").read_text(encoding="utf-8"))["messages"]
    tables = {}
    for panel in PANELS:
        entry = payload[NAME[panel]]
        rows = [tuple(map(int, row)) for row in entry["rendered_stream"].removesuffix("5").split("5")]
        assert rows == list(map(tuple, entry["rows"])) and len(rows) % 2 == 0
        physical = {(row, column): value for row, line in enumerate(rows) for column, value in enumerate(line)}
        glyphs = {(glyph["row"], glyph["col"]): glyph["orientation"] for glyph in entry["glyphs"]}
        assert physical == glyphs and len(glyphs) == len(entry["glyphs"])
        table = []
        reconstructed = set()
        for even in range(0, len(rows), 2):
            odd = even + 1
            for column in range(max(len(rows[even]), len(rows[odd]))):
                if column % 3 == 0:
                    direction = "up"
                    coords = ((even, column), (even, column + 1), (odd, column))
                elif column % 3 == 2:
                    direction = "down"
                    coords = ((odd, column), (odd, column - 1), (even, column))
                else:
                    continue
                if not any(coord in physical for coord in coords):
                    continue
                assert all(coord in physical and coord not in reconstructed for coord in coords)
                reconstructed.update(coords)
                digits = tuple(physical[coord] for coord in coords)
                value = (digits[0] * 5 + digits[1]) * 5 + digits[2]
                cell = Cell(len(table), even // 2, direction, digits, value)
                recorded = entry["trigrams"][cell.raw]
                assert recorded == {"index": cell.raw, "row_pair": cell.row_pair, "type": direction,
                                    "coordinates": [list(coord) for coord in coords],
                                    "digits": list(digits), "value": value}
                table.append(cell)
        assert reconstructed == physical.keys() and len(table) == len(entry["trigrams"])
        assert tuple(cell.value for cell in table) == tuple(entry["values"])
        tables[panel] = tuple(table)
    return tables


def csv_seams(table):
    return tuple(current.raw - 1 for previous, current in zip(table[1:], table[2:])
                 if previous.row_pair != current.row_pair)


def physical_seams(table):
    widths = {}
    for cell in table:
        widths[cell.row_pair] = widths.get(cell.row_pair, 0) + 1
    assert tuple(widths) == tuple(range(len(widths)))
    seams = []
    raw = 0
    for width in widths.values():
        if raw > 1:
            seams.append(raw - 1)
        raw += width
    return tuple(seams)


def load():
    csv_tables = load_csv()
    json_tables = load_json()
    assert csv_tables == json_tables
    csv_breaks = {panel: csv_seams(table) for panel, table in csv_tables.items()}
    json_breaks = {panel: physical_seams(table) for panel, table in json_tables.items()}
    assert csv_breaks == json_breaks
    return csv_tables, csv_breaks
