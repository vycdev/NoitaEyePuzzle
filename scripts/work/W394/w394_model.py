"""Fixed inverse, corpus admission and W060 language diagnostic for W394."""

from dataclasses import dataclass, replace
from functools import lru_cache
from hashlib import sha256
from itertools import groupby
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts/work/W060")]

from corpus import NAMES, triangles
from gate import EDITIONS, halves
from solver import ALPHABET, MODULUS, likelihood_table
from work.W383.physical_replay import read_wires

HERE = Path(__file__).resolve().parent
RESULTS = ROOT / "results/work/W394"
BULK = ROOT / "generated/work_W394"
NOTE = ROOT / "notes/work/WORK_W394.md"
JSON_PATH = ROOT / "data/derived/messages.json"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (97, 101, 116, 100, 135, 122, 117, 118, 112)
IDENTITY = tuple(range(MODULUS))
RANKS = {letter: rank for rank, letter in enumerate(ALPHABET)}
LANGUAGES = ("EN", "FI")


@dataclass(frozen=True)
class Material:
    name: str
    room: int
    suffix: int


MATERIALS = (
    Material("SLIME", 5, 2),
    Material("BLOOD", 7, 1),
    Material("SAND", 7, 3),
    Material("CHAOTICPOLYMORPH", 9, 2),
)


@dataclass(frozen=True)
class Law:
    name: str
    order: tuple
    carry: bool


LAWS = (
    Law("ascending-reset", (0, 1, 2, 3), False),
    Law("descending-reset", (3, 2, 1, 0), False),
    Law("ascending-carry", (0, 1, 2, 3), True),
    Law("descending-carry", (3, 2, 1, 0), True),
)
NAME_CONTROLS = (
    Law("name-reset", (1, 3, 2, 0), False),
    Law("name-carry", (1, 3, 2, 0), True),
)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def pin(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def write_json(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def chart(material):
    return tuple(RANKS[c] for c in dict.fromkeys(material.name + ALPHABET))


def chart_signature(materials):
    return tuple(chart(material) for material in materials)


@lru_cache(maxsize=512)
def inverse_chart(material):
    positions = {label: i for i, label in enumerate(chart(material))}
    return tuple(positions[label] for label in IDENTITY)


def with_spellings(spellings):
    return tuple(replace(material, name=name) for material, name in zip(MATERIALS, spellings))


def pair_values(cells):
    return tuple(tuple(cell["value"] for cell in pair) for _, pair in
                 groupby(cells, key=lambda cell: cell["row_pair"]))


def read_eye():
    data = json.loads(JSON_PATH.read_bytes())["messages"]
    csv_wires = read_wires(CSV_PATH, NAMES)
    pairs_by_panel = {}
    wires_by_panel = {}
    for panel, name in zip(PANELS, NAMES):
        entry = data[name]
        rows = tuple(tuple(row) for row in entry["rows"])
        cells = triangles(rows)
        values = tuple(cell["value"] for cell in cells)
        wire = csv_wires[name]
        if cells != entry["trigrams"] or values != tuple(entry["values"]):
            raise ValueError(f"{panel}: JSON row extraction disagrees with stored cells")
        if "5".join("".join(map(str, row)) for row in rows) + "5" != entry["rendered_stream"]:
            raise ValueError(f"{panel}: rendered orientations differ")
        expected_pupils = [(r, c, 2 * c + r % 2, digit)
                           for r, row in enumerate(rows) for c, digit in enumerate(row)]
        if expected_pupils != [(p["row"], p["col"], p["x2"], p["orientation"]) for p in entry["glyphs"]]:
            raise ValueError(f"{panel}: JSON pupil fields differ")
        if rows != wire.rows or len(cells) != len(wire.slots) or values[1] != 66:
            raise ValueError(f"{panel}: CSV wire, panel length or external 66 differs")
        for cell, slot in zip(cells, wire.slots):
            pupils = tuple((r, 2 * c + r % 2) for r, c in cell["coordinates"])
            if (cell["row_pair"], cell["type"], cell["value"], tuple(cell["digits"]), pupils) != (
                    slot.cell.pair, slot.cell.direction, slot.cell.value, slot.cell.digits, slot.pupils):
                raise ValueError(f"{panel}: CSV and JSON cell placements differ")
        pairs_by_panel[panel] = pair_values(cells)
        wires_by_panel[panel] = wire
    payloads = [tuple(slot.cell.value for slot in wire.slots[2:]) for wire in wires_by_panel.values()]
    if tuple(map(len, payloads)) != LENGTHS or set().union(*map(set, payloads)) != set(IDENTITY):
        raise ValueError("Body lengths or fixed label palette differ")
    return pairs_by_panel, wires_by_panel


def invert(groups, law, materials=MATERIALS, relabel=IDENTITY, pulse_pair=None):
    """Use independent formula for the phase at each cell after pair entry."""
    lookups = tuple(inverse_chart(material) for material in materials)
    by_pair = []
    carry = 0
    for pair, glyphs in enumerate(groups):
        material_id = law.order[pair % 4]
        material = materials[material_id]
        payload = glyphs[2:] if pair == 0 else glyphs
        start = (carry if law.carry else 0) + material.suffix + (pulse_pair == pair)
        by_pair.append(tuple(
            (lookups[material_id][relabel[glyph]] - start - t * material.room) % MODULUS
            for t, glyph in enumerate(payload)
        ))
        carry = (start + len(payload) * material.room) % MODULUS
    return tuple(by_pair)


def text_of(bodies):
    return "".join(ALPHABET[rank] for group in bodies for rank in group)


def diagnostic_tables():
    training = {lang: halves(lang)[0] for lang in LANGUAGES}
    return ({lang: likelihood_table(ranks) for lang, ranks in training.items()},
            {lang: len(ranks) for lang, ranks in training.items()})


def score(texts, tables):
    indices = []
    for body in texts.values():
        ranks = [RANKS[c] for c in body]
        indices.extend((x * MODULUS + y) * MODULUS + z for x, y, z in
                       zip(ranks, ranks[1:], ranks[2:]))
    return {lang: math.fsum(tables[lang][i] for i in indices) / len(indices) for lang in LANGUAGES}


def winner(scores):
    ranked = [(row[lang], name, lang) for name, row in scores.items() for lang in LANGUAGES]
    value, name, lang = max(ranked, key=lambda candidate: candidate[0])
    return {"law": name, "language": lang, "score": value}
