"""Inputs and cell definitions for the frozen W200 source crib screen."""

import csv
import re
import unicodedata
from dataclasses import dataclass

from scripts import corpus


ROOT = corpus.ROOT
SOURCE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV = ROOT / "data/derived/trigrams.csv"
RESULTS = ROOT / "results/work/W200"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
TARGET = "HAUINSUURENLEUKALUUSTA"
MODULUS = 83
HOLDOUT = 6
MIN_FORECASTS = 3
OFFSETS = range(4)
PANEL_NAMES = {("E" if name.startswith("east") else "W") + name[-1]: name
               for name in corpus.NAMES}
SOURCE_ROWS = {"before_jaw": (0, 1), "jaw_after": (1, 2), "jaw": (1,)}


@dataclass(frozen=True)
class Leg:
    panel: str
    start: int
    end: int


@dataclass(frozen=True)
class Tract:
    name: str
    text: str
    train: int

    @property
    def held(self):
        return len(self.text) - HOLDOUT

    @property
    def forecast_offsets(self):
        return [i for i in range(self.held, len(self.text))
                if self.text[i] in self.text[:self.train]]


def letters(line):
    normalized = unicodedata.normalize("NFC", line.upper())
    return "".join(char for char in normalized if char in ALPHABET)


def source_lines():
    lines = SOURCE.read_text(encoding="utf-8-sig").splitlines()
    header = [i for i, line in enumerate(lines) if line.strip() == "Neljäskymmenes runo"]
    hits = [i for i, line in enumerate(lines) if letters(line) == TARGET]
    if header != [18406] or hits != [18644]:
        raise ValueError(f"Unexpected runo or jawbone line: {header}, {hits}")
    next_runo = next(i for i in range(header[0] + 1, len(lines))
                     if lines[i].strip().lower().endswith(" runo"))
    center = hits[0]
    if not header[0] < center - 1 < center + 1 < next_runo:
        raise ValueError("Source lines cross the edition's runo boundaries")
    printed = [line.strip() for line in lines[center - 1:center + 2]]
    bundle = [letters(line) for line in printed]
    if [len(line) for line in bundle] != [21, 22, 22]:
        raise ValueError("Source line lengths differ from the frozen lengths")
    return printed, bundle, [header[0] + 1, next_runo + 1]


def make_tracts(bundle):
    tracts = {}
    for name, rows in SOURCE_ROWS.items():
        source = "".join(bundle[row] for row in rows)
        train = len(bundle[rows[0]]) if len(rows) == 2 else len(source) - HOLDOUT
        tracts[name] = Tract(name, source, train)
    return tracts


def passages_from_atlas():
    pattern = re.compile(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \|"
    )
    passages = {}
    for line in ATLAS.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if match is None:
            continue
        passage, left, a, b, right, c, d, offset, length = match.groups()
        a, b, c, d, offset, length = map(int, (a, b, c, d, offset, length))
        if passage in passages or b - a != length or d - c != length or c - a != offset:
            raise ValueError(f"Invalid atlas row: {line}")
        passages[passage] = Leg(left, a, b), Leg(right, c, d)
    if list(passages) != [f"P{i:02}" for i in range(1, 19)]:
        raise ValueError("Atlas table does not have the 18 ordered passage rows")
    return passages


def bodies_from_csv():
    expected_names = dict.fromkeys(corpus.NAMES)
    bodies = {panel: [] for panel in PANEL_NAMES}
    aliases = {name: panel for panel, name in PANEL_NAMES.items()}
    with CSV.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            name, index = row["message"], int(row["index"])
            body = bodies[aliases[name]]
            if name in expected_names:
                if index != 0:
                    raise ValueError(f"Missing raw index zero for {name}")
                del expected_names[name]
                continue
            value = int(row["value"])
            if index != len(body) + 1 or not 0 <= value < MODULUS:
                raise ValueError(f"Invalid numeric cell for {name} at raw index {index}")
            body.append(value)
    if expected_names or sum(map(len, bodies.values())) != 1027:
        raise ValueError("Numeric corpus is incomplete")
    return bodies


def serialize_passages(passages):
    return {name: [[left.panel, left.start, left.end], [right.panel, right.start, right.end]]
            for name, (left, right) in passages.items()}
