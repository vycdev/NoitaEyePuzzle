"""Literal decoder and CSV input route for W337."""

import csv
import io
from dataclasses import dataclass
from itertools import product
from pathlib import Path

from scripts.corpus import NAMES


ROOT = Path(__file__).resolve().parents[3]
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
SCRATCH = ROOT / "generated/work_W337/scratch"
RESULTS = ROOT / "results/work/W337"
SIZE = 83
MARKER = 66
WORDS = ("KOIPI", "SILMÄ", "SYDÄN")
ALPHABET_HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (ALPHABET_HEAD + "".join(
    chr(value) for value in range(32, 127) if chr(value) not in ALPHABET_HEAD
))[:SIZE]


@dataclass(frozen=True)
class Setting:
    order: str
    frame: str
    driver: str

    @property
    def label(self):
        return f"{self.driver}/{self.order}/{self.frame}"


MENU = tuple(Setting(*row) for row in product(
    ("natural", "swap-up-down"), ("encrypted", "external"),
    ("pupil-feedback", "pupil-unit", "cyclic-feedback"),
))


def build_charts():
    charts = []
    for word in WORDS:
        front = tuple(dict.fromkeys(ALPHABET.index(letter) for letter in word))
        charts.append(front + tuple(rank for rank in range(SIZE) if rank not in front))
    return tuple(charts)


def pupil(glyph):
    return (glyph // 5) % 5


def selector(orientation):
    return {1: 0, 3: 1}.get(orientation, 2)


class Decoder:
    def __init__(self, glyphs, setting):
        assert len(glyphs) == SIZE and len(set(glyphs)) == SIZE
        self.ranks = {glyph: rank for rank, glyph in enumerate(glyphs)}
        charts = build_charts()
        if setting.order == "swap-up-down":
            charts = (charts[1], charts[0], charts[2])
        self.inverse = tuple({rank: slot for slot, rank in enumerate(chart)} for chart in charts)
        self.setting = setting

    def decode(self, body):
        previous = None
        if self.setting.frame == "external":
            assert body[0] == MARKER
            previous, body = body[0], body[1:]
        q = 0
        text, trace = [], []
        for t, glyph in enumerate(body):
            selected = 2 if previous is None else selector(pupil(previous))
            if self.setting.driver == "cyclic-feedback":
                selected = t % 3
            rank = self.ranks[glyph]
            position = self.inverse[selected][rank]
            text.append(ALPHABET[(position - q) % SIZE])
            trace.append((q, selected, rank))
            advance = 1 if self.setting.driver == "pupil-unit" else 1 + rank % 5
            q = (q + advance) % SIZE
            previous = glyph
        return "".join(text), tuple(trace)


def read_csv(data):
    raw = {name: [] for name in NAMES}
    records = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(data.decode("utf-8"))):
        name = row["message"]
        index = int(row["index"])
        assert index == len(raw[name]), (name, index)
        glyph = int(row["value"])
        assert int(row["digits_base5"], 5) == glyph, (name, index)
        raw[name].append(glyph)
        records[name].append((index, int(row["row_pair"]), row["type"], row["digits_base5"], glyph))
    return tuple(tuple(raw[name]) for name in NAMES), records
