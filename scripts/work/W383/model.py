"""Canonical geometry and inverse for the fixed W383 material disks."""

from dataclasses import dataclass
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/work/W060"))
from corpus import NAMES, triangles
from solver import ALPHABET, MODULUS, likelihood_table


PANEL_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
PREFIXES = tuple("".join(dict.fromkeys(word)) for word in ("OIL", "RADIOACTIVELIQUID"))
JSON_PATH = ROOT / "data/derived/messages.json"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
OUT = ROOT / "generated/work_W383"
RESULTS = ROOT / "results/work/W383"


@dataclass(frozen=True)
class Arm:
    name: str
    swapped: bool
    self_update: bool


ARMS = (
    Arm("literal-opposite", False, False),
    Arm("swapped-opposite", True, False),
    Arm("literal-emitter", False, True),
)


@dataclass(frozen=True)
class Cell:
    pair: int
    side: int
    value: int


@dataclass(frozen=True)
class Panel:
    rows: tuple
    cells: tuple
    midpoint_sums: tuple


def chart_orders(prefixes, swapped=False):
    orders = tuple(prefix + "".join(c for c in ALPHABET if c not in prefix) for prefix in prefixes)
    if any(len(order) != MODULUS or set(order) != set(ALPHABET) for order in orders):
        raise ValueError("Invalid 83-character chart")
    return orders[::-1] if swapped else orders


def extract_panel(rows, triangles_in_rows, pupils):
    if len(rows) % 2:
        raise ValueError("Unpaired row")
    expected = {(r, c): (2 * c + r % 2, digit)
                for r, line in enumerate(rows) for c, digit in enumerate(line)}
    if pupils != expected:
        raise ValueError("Pupil properties disagree with rows")
    left = [None] * (len(rows) // 2)
    right = left.copy()
    for (row, _), (x, _) in pupils.items():
        pair = row // 2
        left[pair] = x if left[pair] is None else min(left[pair], x)
        right[pair] = x if right[pair] is None else max(right[pair], x)
    sums = tuple(lo + hi for lo, hi in zip(left, right))
    cells = []
    for t in triangles_in_rows:
        left_pupil = min(pupils[tuple(coord)][0] for coord in t["coordinates"])
        pair = t["row_pair"]
        cells.append(Cell(pair, int(2 * left_pupil >= sums[pair]), t["value"]))
    if len(cells) < 2 or cells[1].value != 66:
        raise ValueError("Missing canonical leading 66")
    return Panel(tuple(tuple(row) for row in rows), tuple(cells), sums)


def from_rows(rows):
    pupils = {(r, c): (2 * c + r % 2, digit)
              for r, line in enumerate(rows) for c, digit in enumerate(line)}
    return extract_panel(rows, triangles(rows), pupils)


def read_eye():
    messages = json.loads(JSON_PATH.read_bytes())["messages"]
    panels = {}
    for name, carrier in zip(PANEL_NAMES, NAMES):
        entry = messages[carrier]
        rows = entry["rows"]
        values = triangles(rows)
        if values != entry["trigrams"] or [t["value"] for t in values] != entry["values"]:
            raise ValueError(f"{name}: stored triangles disagree with physical rows")
        rendered = "5".join("".join(map(str, row)) for row in rows) + "5"
        if rendered != entry["rendered_stream"]:
            raise ValueError(f"{name}: rendered stream disagrees with rows")
        pupils = {(g["row"], g["col"]): (g["x2"], g["orientation"]) for g in entry["glyphs"]}
        if len(pupils) != len(entry["glyphs"]):
            raise ValueError(f"{name}: duplicate pupil")
        panels[name] = extract_panel(rows, values, pupils)
    bank = sorted({cell.value for panel in panels.values() for cell in panel.cells[1:]})
    if len(bank) != MODULUS:
        raise ValueError("Canonical body bank does not have 83 glyphs")
    return panels, bank


def inverse(panel, ranks, orders, self_update=False, relabel=None):
    inverse_orders = tuple({char: index for index, char in enumerate(order)} for order in orders)
    plain = []
    current_pair = -1
    for cell in panel.cells[2:]:
        if cell.pair != current_pair:
            current_pair = cell.pair
            offset = [0, 0]
        side = cell.side
        value = cell.value if relabel is None else relabel[cell.value]
        output = ALPHABET[ranks[value]]
        p = (inverse_orders[side][output] - offset[side]) % MODULUS
        plain.append(ALPHABET[p])
        target = side if self_update else 1 - side
        offset[target] = (offset[target] + p + 1) % MODULUS
    return "".join(plain)
