"""Canonical triangle routing for the fixed W321 orb-plan trial."""

import csv
from dataclasses import dataclass
from itertools import groupby, product
from pathlib import Path
from string import ascii_uppercase

ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
ORDER = (7, 3, 0, 1, 4, 10, 8, 9, 6, 5, 2)
PALETTE = ascii_uppercase + "ÅÄÖ "
ALPHABET = (PALETTE + "".join(chr(n) for n in range(32, 127) if chr(n) not in PALETTE))[:83]
INDICATOR = 66
PREFIX = 24
DIGITS = tuple((n // 25, n // 5 % 5, n % 5) for n in range(125))


@dataclass(frozen=True)
class Setting:
    policy: str
    retain: bool
    rule: str

    @property
    def start(self):
        return 1 if self.retain else 2

    @property
    def label(self):
        return f"{self.policy}/{('retain' if self.retain else 'external')}/{self.rule}"


FRAMINGS = tuple(product(("continuous", "native"), (True, False)))
PRIMARY = tuple(Setting(*frame, rule) for frame in FRAMINGS for rule in ("forward", "swapped"))
BASELINES = tuple(Setting(*frame, rule) for frame in FRAMINGS for rule in ("identity", "whole"))
MENU = PRIMARY + BASELINES


def rank(digits):
    a, b, c = digits
    return 25 * a + 5 * b + c


def read_csv():
    values = {name: [] for name in NAMES}
    metadata = {name: [] for name in NAMES}
    with CSV_PATH.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            name = row["message"]
            digits = row["digits_base5"]
            value = int(row["value"])
            assert len(digits) == 3 and tuple(map(int, digits)) == DIGITS[value]
            assert int(row["index"]) == len(values[name])
            values[name].append(value)
            metadata[name].append((int(row["row_pair"]), row["type"]))
    return {name: tuple(row) for name, row in values.items()}, metadata


def blocks(row_pairs, setting):
    active = range(setting.start, len(row_pairs))
    if setting.policy == "continuous":
        segments = [list(active)]
    else:
        segments = [list(group) for _, group in groupby(active, key=row_pairs.__getitem__)]
    return [segment[i:i + 11] for segment in segments for i in range(0, len(segment), 11)]


def sources(row_pairs, setting):
    result = [(i, i, i) for i in range(len(row_pairs))]
    for block in blocks(row_pairs, setting):
        order = [i for i in ORDER if i < len(block)]
        inverse = [order.index(i) for i in range(len(block))]
        if setting.rule == "identity":
            continue
        for i, out in enumerate(block):
            if setting.rule == "whole":
                result[out] = (block[order[i]],) * 3
            elif setting.rule == "forward":
                result[out] = (out, block[order[i]], block[inverse[i]])
            else:
                assert setting.rule == "swapped"
                result[out] = (out, block[inverse[i]], block[order[i]])
    return result


def transform(values, route):
    digits = [DIGITS[value] for value in values]
    return [rank((digits[a][0], digits[b][1], digits[c][2])) for a, b, c in route]
