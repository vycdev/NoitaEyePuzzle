"""Frozen W366 literal formulas, fixed spans and CSV-side evaluation."""

import csv
from itertools import permutations
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
NOTE = ROOT / "notes/work/WORK_W366.md"
RESULTS = ROOT / "results/work/W366"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CSV_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LITERALS = ("BISHMAKH", "ALSHMAKH", "BISMILLAHIALAZIMI")
CHUNKS = (("BI", "SHMAKH"), ("AL", "SHMAKH"), ("BI", "SMILLAHI", "ALAZIMI"))
TOKENS = (tuple(map(tuple, LITERALS)), CHUNKS)
MODES = ("letters", "chunks")
FRAMES = ("cell_1", "first_seam_after_24")


class Cell(NamedTuple):
    row_pair: int
    direction: str
    digits: tuple
    value: int


class Plan(NamedTuple):
    frame: int
    mode: int
    order: tuple
    spans: tuple


class Span(NamedTuple):
    panel: int
    start: int
    formula: int


def load_csv():
    raw = {name: {} for name in CSV_NAMES}
    with CSV.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            indexed = raw[row["message"]]
            index = int(row["index"])
            assert index not in indexed
            indexed[index] = Cell(int(row["row_pair"]), row["type"],
                                  tuple(map(int, row["digits_base5"])), int(row["value"]))
    return tuple(tuple(raw[name][index] for index in range(len(raw[name])))
                 for name in CSV_NAMES)


def body_values(raw):
    bodies = tuple(tuple(cell.value for cell in panel[1:]) for panel in raw)
    assert all(panel[0] == 66 and no_doubles(panel) for panel in bodies)
    return bodies


def no_doubles(values):
    return all(left != right for left, right in zip(values, values[1:]))


def plans(raw):
    seams = tuple(next(i for i in range(25, len(panel) - 1)
                       if panel[i].row_pair != panel[i + 1].row_pair)
                  for panel in raw)
    for frame, starts in enumerate(((1,) * len(NAMES), seams)):
        for mode in range(len(MODES)):
            for order in permutations(range(len(LITERALS))):
                ends = tuple(formula for formula in order if formula != 1)
                panels = (0, 2, 4, 1, 3, 5, 6, 7)
                yield Plan(frame, mode, order,
                           tuple(Span(panel, starts[panel], formula)
                                 for panel, formula in zip(panels, order + order + ends)))


def anchor_cells(mode, formula):
    if mode == 1:
        return tuple((i, token) for i, token in enumerate(CHUNKS[formula])
                     if token in ("BI", "SHMAKH"))
    anchor_spans = ((0, "BI"), (2, "SHMAKH")), ((2, "SHMAKH"),), ((0, "BI"),)
    return tuple((start + j, anchor) for start, anchor in anchor_spans[formula]
                 for j in range(len(anchor)))


def cells(bodies, plan, span):
    tokens = TOKENS[plan.mode][span.formula]
    actual = bodies[span.panel][span.start:span.start + len(tokens)]
    assert len(tokens) == len(actual)
    return tokens, actual


def chart(words, glyphs):
    """Return the chart or first contradiction with its earlier equation."""
    forward, inverse = {}, {}
    for i, (word, glyph) in enumerate(zip(words, glyphs)):
        if word in forward and forward[word][0] != glyph:
            return None, ("split", forward[word][1], i)
        if glyph in inverse and inverse[glyph][0] != word:
            return None, ("merge", inverse[glyph][1], i)
        forward.setdefault(word, (glyph, i))
        inverse.setdefault(glyph, (word, i))
    return {word: pair[0] for word, pair in forward.items()}, None


def join(sequences):
    return tuple(item for sequence in sequences for item in sequence)


def report(mapping, conflict, local, forecasts, full):
    correct = sum(predicted == observed for _, _, _, _, predicted, observed in forecasts)
    return {"chart": mapping, "train_conflict": conflict, "local": local,
            "forecasts": forecasts, "anchor_correct": correct, "exact": full}


def evaluate(bodies, plan):
    training = tuple(cells(bodies, plan, span) for span in plan.spans[:3])
    trained, conflict = chart(join(words for words, _ in training),
                              join(glyphs for _, glyphs in training))
    forecasts = ()
    if trained is not None:
        forecasts = tuple((span.panel, span.start + j, anchor, tokens[j], trained[tokens[j]])
                          for span in plan.spans[3:]
                          for tokens in (TOKENS[plan.mode][span.formula],)
                          for j, anchor in anchor_cells(plan.mode, span.formula))
    # The forecast above is a read of the training chart only.
    held = tuple(cells(bodies, plan, span) for span in plan.spans[3:])
    local = tuple(chart(tokens, glyphs)[1] for tokens, glyphs in training + held)
    forecasts = tuple(row + (bodies[row[0]][row[1]],) for row in forecasts)
    full = trained is not None and all(tuple(trained[word] for word in tokens) == glyphs
                                       for tokens, glyphs in held)
    return report(trained, conflict, local, forecasts, full)
