"""Streaming literal W360 shear decoder."""

from dataclasses import dataclass
from itertools import groupby, product

from scripts.work.W337.model import ALPHABET, NAMES, SIZE, ROOT, CSV, JSON, read_csv

MARKER = 66
WORDS = ("LIMBS", "ROBOT", "MEAT")
RANK_WORDS = tuple(tuple(ALPHABET.index(char) for char in word) for word in WORDS)
RESULTS = ROOT / "results/work/W360"
GENERATED = ROOT / "generated/work_W360/scratch"
SEED = 20261203360


@dataclass(frozen=True)
class Setting:
    law: str
    reset: str
    rotation: int

    @property
    def label(self):
        return f"{self.law}/{self.reset}/{self.rotation}"

    @property
    def words(self):
        return WORDS[self.rotation:] + WORDS[:self.rotation]


MENU = tuple(Setting(*row) for row in product(
    ("coupled", "parallel", "late"), ("body", "row-pair"), range(3)
))
HYBRID_MENU = tuple(Setting(*row) for row in product(
    ("coupled", "parallel", "late"), ("row-blocks-continuous-key", "body-blocks-row-key"), range(3)
))


def coefficients(setting, block):
    order = RANK_WORDS[setting.rotation:] + RANK_WORDS[:setting.rotation]
    return tuple(word[block % len(word)] for word in order)


def blocks(row_ids, setting):
    row_blocks = setting.reset in ("row-pair", "row-blocks-continuous-key")
    row_key = setting.reset in ("row-pair", "body-blocks-row-key")
    segments = (
        tuple(index for index, _ in cells) for _, cells in groupby(
            enumerate(row_ids), key=lambda cell: cell[1]
        )
    ) if row_blocks else (range(len(row_ids)),)
    block, previous_row = 0, None
    for segment in segments:
        if setting.law == "late" and segment:
            yield tuple(segment[:1]), None
            segment = segment[1:]
        for first in range(0, len(segment), 3):
            indices = tuple(segment[first:first + 3])
            row = row_ids[indices[0]]
            if row_key and row != previous_row:
                block = 0
            yield indices, coefficients(setting, block)
            block += 1
            previous_row = row


def decode_block(z, key, parallel):
    if len(z) == 1:
        return tuple(z)
    a, d, e = key
    if len(z) == 2:
        x, y = z
        return ((x - (a if parallel else a * y)) % SIZE, y)
    x, y, w = z
    if parallel:
        return ((x - a) % SIZE, (y - d) % SIZE, (w - e) % SIZE)
    p2 = (w - e * x) % SIZE
    p1 = (y - d * p2) % SIZE
    return ((x - a * p1) % SIZE, p1, p2)


def decode(framed, row_ids, setting, chart_index):
    assert framed[1] == MARKER
    assert len(framed) == len(row_ids) + 2
    z = tuple(chart_index[glyph] for glyph in framed[2:])
    return tuple(
        rank
        for indices, key in blocks(row_ids, setting)
        for rank in decode_block(tuple(z[i] for i in indices), key, setting.law == "parallel")
    )


def spell(ranks):
    return "".join(ALPHABET[rank] for rank in ranks)
