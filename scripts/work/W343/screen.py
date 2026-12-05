"""Fixed W343 placements and one-to-one chart checks on indexed trigrams."""

import csv
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from string import ascii_uppercase
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data/derived"
RESULTS = ROOT / "results/work/W343"
PANELS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LITERALS = ("SERVUS SERVORUM DEI", "QUONIAM UT AIT APOSTOLUS")
TRAIN_COUNT = 6
SIZE = 83


class Trigram(NamedTuple):
    row_pair: int
    direction: str
    digits: str
    glyph: int


@dataclass(frozen=True)
class Setting:
    issuer: bool
    seam: bool
    step: int

    @property
    def name(self):
        title = "issuer" if self.issuer else "preamble-only"
        placement = "boundary" if self.seam else "immediate"
        return f"{title}/{placement}/step-{self.step}"


SETTINGS = tuple(Setting(*p) for p in product((True, False), (False, True), (0, 1)))


class Evidence(NamedTuple):
    panel: int
    cell: int
    field: str
    letter: str
    glyph: int
    rank: int


def load_csv():
    indexed = {name: {} for name in PANELS}
    with (DATA / "trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            panel = indexed[record["message"]]
            index = int(record["index"])
            assert index not in panel
            digits = record["digits_base5"]
            glyph = int(record["value"])
            assert len(digits) == 3 and set(digits) <= set("01234")
            assert int(digits, 5) == glyph
            panel[index] = Trigram(int(record["row_pair"]), record["type"], digits, glyph)
    for panel in indexed.values():
        assert sorted(panel) == list(range(len(panel)))
    return tuple(tuple(indexed[name][i] for i in range(len(indexed[name]))) for name in PANELS)


def normalize(literals):
    return tuple("".join(c for c in literal if c in ascii_uppercase) for literal in literals)


def spans(panel, setting, literals):
    """Return issuer/preamble starts in body coordinates, or None if they do not fit."""
    issuer, preamble = literals
    issuer_end = 1 + len(issuer)
    if setting.seam:
        preamble_start = next(
            (raw - 1 for raw in range(issuer_end + 1, len(panel) - len(preamble) + 1)
             if panel[raw].row_pair != panel[raw - 1].row_pair),
            None,
        )
    else:
        preamble_start = issuer_end if setting.issuer else 1
    if preamble_start is None or preamble_start + len(preamble) > len(panel) - 1:
        return None
    return (("issuer", 1, issuer), ("preamble", preamble_start, preamble)) if setting.issuer else (
        ("preamble", preamble_start, preamble),
    )


def placement(panel, index, setting, literals, ranks):
    fields = spans(panel, setting, literals)
    if fields is None:
        return None
    rows = []
    for field, start, word in fields:
        for t, letter in enumerate(word, start):
            glyph = panel[t + 1].glyph
            rows.append(Evidence(index, t, field, letter, glyph, (ranks[glyph] - setting.step * t) % SIZE))
    return tuple(rows)


def fit(rows):
    by_letter, by_rank = {}, {}
    for row in rows:
        prior = by_letter.get(row.letter)
        if prior is not None and prior.rank != row.rank:
            return None, ("split", prior, row)
        prior = by_rank.get(row.rank)
        if prior is not None and prior.letter != row.letter:
            return None, ("merge", prior, row)
        by_letter.setdefault(row.letter, row)
        by_rank.setdefault(row.rank, row)
    return tuple(sorted((letter, row.rank) for letter, row in by_letter.items())), None


def reemit(rows, chart, setting, alphabet):
    forward = dict(chart)
    reverse = {rank: letter for letter, rank in chart}
    for row in rows:
        assert alphabet[(forward[row.letter] + setting.step * row.cell) % SIZE] == row.glyph
        assert reverse[row.rank] == row.letter


def holdout(rows, training, chart, setting, alphabet):
    forward = dict(chart)
    anchors = {}
    for row in training:
        anchors.setdefault(row.letter, row)
    predictions = []
    conflict = None
    for row in rows:
        rank = forward[row.letter]
        expected = alphabet[(rank + setting.step * row.cell) % SIZE]
        if row.field == "preamble":
            predictions.append((row, expected))
        if expected != row.glyph and conflict is None:
            conflict = ("holdout", anchors[row.letter], row)
    qualifies = conflict is None and len(predictions) >= 6
    if qualifies:
        reemit(rows, chart, setting, alphabet)
    return {"predictions": predictions, "conflict": conflict, "qualifies": qualifies}


def evaluate(packet, literals, alphabet, settings=SETTINGS):
    ranks = {glyph: rank for rank, glyph in enumerate(alphabet)}
    report = {}
    for setting in settings:
        rows = [placement(panel, i, setting, literals, ranks) for i, panel in enumerate(packet)]
        local = []
        for panel in rows:
            if panel is None:
                local.append({"fits": False, "conflict": "geometry"})
                continue
            chart, conflict = fit(panel)
            if chart is not None:
                reemit(panel, chart, setting, alphabet)
            local.append({"fits": chart is not None, "conflict": conflict})
        training = ()
        locked = None
        cumulative = []
        for panel in rows[:TRAIN_COUNT]:
            if panel is None:
                cumulative.append("geometry")
            elif "geometry" in cumulative:
                cumulative.append("geometry")
            else:
                training += panel
                locked, conflict = fit(training)
                cumulative.append(conflict)
        if "geometry" in cumulative:
            locked = None
        held = None
        if locked is not None:
            reemit(training, locked, setting, alphabet)
            held = [
                holdout(panel, training, locked, setting, alphabet) if panel is not None else {
                    "predictions": [], "conflict": "geometry", "qualifies": False,
                }
                for panel in rows[TRAIN_COUNT:]
            ]
        report[setting.name] = {
            "local": local,
            "cumulative": cumulative,
            "chart": locked,
            "held": held,
            "score": sum(row["qualifies"] for row in held or ()),
        }
    return report


def score(report):
    return max(row["score"] for row in report.values())
