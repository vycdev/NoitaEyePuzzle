"""Registered W388 charter placements and exact binding checks."""

import csv
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from string import ascii_uppercase
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data/derived"
RESULTS = ROOT / "results/work/W388"
WORK = ROOT / "generated/work_W388"
PANEL_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
INPUT_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
WIDTHS = range(2, 9)
ARMS = ("seam", "immediate")
RANK_TEXT = "DEI GRATIA"
MAXIM_TEXT = "SI RATIONABILES FIDELIUM PETITIONES"
GLYPHS = tuple(range(83))


def letters(phrase):
    return "".join(character for character in phrase if character in ascii_uppercase)


RANK = letters(RANK_TEXT)
MAXIM = letters(MAXIM_TEXT)


class Cell(NamedTuple):
    row_pair: int
    direction: str
    digits: str
    glyph: int


@dataclass(frozen=True)
class Placement:
    arm: str
    panel: int
    rank_start: int
    maxim_start: int
    rank_glyphs: tuple
    maxim_glyphs: tuple

    @property
    def key(self):
        return self.arm, self.panel, self.rank_start, self.maxim_start


def load_csv():
    indexed = {name: {} for name in INPUT_NAMES}
    with (DATA / "trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            panel = indexed[record["message"]]
            index = int(record["index"])
            digits = record["digits_base5"]
            glyph = int(record["value"])
            assert index not in panel
            assert len(digits) == 3 and set(digits) <= set("01234")
            assert int(digits, 5) == glyph
            panel[index] = Cell(int(record["row_pair"]), record["type"], digits, glyph)
    panels = []
    for name, length in zip(INPUT_NAMES, LENGTHS):
        panel = indexed[name]
        assert sorted(panel) == list(range(length + 1))
        panels.append(tuple(panel[index] for index in range(length + 1)))
    assert all(panel[1].glyph == 66 for panel in panels)
    assert {cell.glyph for panel in panels for cell in panel[1:]} == set(GLYPHS)
    return tuple(panels)


def branch_labels(panels):
    for body, cells in enumerate(zip(*(panel[1:] for panel in panels))):
        labels = tuple(cell.glyph for cell in cells)
        if len(set(labels)) > 1:
            return body, labels
    return None, (None,) * len(panels)


def placements(panels, rank_length=len(RANK), maxim_length=len(MAXIM)):
    rows = []
    for panel_index, panel in enumerate(panels):
        body = tuple(cell.glyph for cell in panel[1:])
        seam = next(
            (raw - 1 for raw in range(2, len(panel)) if panel[raw - 1].row_pair != panel[raw].row_pair),
            None,
        )
        for arm in ARMS:
            for width in WIDTHS:
                rank_end = width + rank_length
                maxim_start = seam if arm == "seam" else rank_end
                if maxim_start is None or maxim_start < rank_end:
                    continue
                if arm == "seam" and maxim_start > 32:
                    continue
                end = maxim_start + maxim_length
                if end <= len(body):
                    rows.append(Placement(arm, panel_index, width, maxim_start,
                                          body[width:rank_end], body[maxim_start:end]))
    return tuple(rows)


def bind(source, glyphs):
    forward, reverse = {}, {}
    for index, (letter, glyph) in enumerate(zip(source, glyphs)):
        if letter in forward and forward[letter] != glyph:
            return None, ("repeat-letter", index)
        if glyph in reverse and reverse[glyph] != letter:
            return None, ("distinct-letter", index)
        forward[letter] = glyph
        reverse[glyph] = letter
    return forward, None


def assess(rows, branches, rank, maxim):
    source = rank + maxim
    local = {}
    survivors = []
    for row in rows:
        rank_chart, _ = bind(rank, row.rank_glyphs)
        maxim_chart, _ = bind(maxim, row.maxim_glyphs)
        chart, _ = bind(source, row.rank_glyphs + row.maxim_glyphs)
        local[row.key] = (rank_chart is not None, maxim_chart is not None, chart is not None)
        if chart is not None:
            survivors.append((row, chart))
    transfers = set()
    for train, chart in survivors:
        expected_rank = tuple(chart[letter] for letter in rank)
        expected_maxim = tuple(chart[letter] for letter in maxim)
        predicted = sum(letter in chart for letter in maxim)
        if predicted < 10:
            continue
        for test, _ in survivors:
            if train.arm != test.arm or branches[train.panel] == branches[test.panel]:
                continue
            if (test.rank_glyphs, test.maxim_glyphs) == (expected_rank, expected_maxim):
                transfers.add((train.key, test.key))
    return local, transfers


def credited_pairs(transfers):
    return {tuple(sorted((train[1], test[1]))) for train, test in transfers}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def freeze_digest(name):
    """An original run can retain its pre-run note snapshot under generated/."""
    snapshot = WORK / name
    return digest(snapshot) if snapshot.is_file() else None
