"""Fixed W266 dimensions and W161 imports."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W161"))

from design import (BOUNDARY, BODY_WIDTH, CORPORA, EXCESSES, OBSERVED, ROOT,
                    SITES, SOURCE_WIDTH, STARTS, TYPES, WARM, chart, draw_carrier,
                    load, no_doubles, record, save, substitute, tagged, utc)
from unknown_source import DELTAS, RANK, kind_of, scripts

WORK = ROOT / "generated/work_W266"
RESULTS = ROOT / "results/work/W266"
NOTE = ROOT / "notes/work/WORK_W266.md"
PREFIX = BOUNDARY + OBSERVED
SEEDS = dict(zip(("source", "design", "ids", "donor", "solver", "tiny"),
                 range(2661201, 2661207)))
SECONDS_PER_SLOT = 35.0 / 9
CAPS = {"case_budget", "phase_budget", "letter_budget"}
ARMS = ("plant", "donor", "swap")


def partition(sequence):
    indices = {}
    return tuple(indices.setdefault(item, i) for i, item in enumerate(sequence))


def chart_rows(mapping):
    return [[letter, phase, glyph] for (letter, phase), glyph in sorted(mapping.items())]


def chart_table(rows):
    return {(letter, phase): glyph for letter, phase, glyph in rows}


def slices(packet, count):
    return packet["registered"][:count]


def crib_offsets(packet, count):
    return [coord - start for coord, start in zip(
        packet["crib_cells"][:count], packet["offsets"])]


def transposed(values, pair):
    left, right = pair
    switch = {left: right, right: left}
    return [switch.get(x, x) for x in values]
