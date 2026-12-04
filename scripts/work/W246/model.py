"""Fixed count/title clocks and registered-body inputs for W246."""

import csv
import re
import sys
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from string import ascii_uppercase

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W246"
CSV = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
sys.path.insert(0, str(ROOT / "scripts"))
from work.W060.solver import ALPHABET, HEAD, LENGTHS, MODULUS

COUNTS = (10, 12, 13)
TITLES = ("MAGNUM OPUS", "SAMPO", "TRUE KNOWLEDGE")
BODY_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
FILE_NAMES = tuple(
    ("east" if name[0] == "E" else "west") + name[1] for name in BODY_NAMES
)


@dataclass(frozen=True)
class Clock:
    count: int
    title: str
    sign: int

    @property
    def label(self):
        return f"{self.count} / {self.title} / {self.sign:+d}"

    @cached_property
    def lookup(self):
        prefix = tuple(dict.fromkeys(ALPHABET.index(c) for c in self.title if c in ascii_uppercase))
        return prefix + tuple(rank for rank in range(MODULUS) if rank not in prefix)

    @cached_property
    def inverse(self):
        return tuple(self.lookup.index(rank) for rank in range(MODULUS))

    @property
    def zero(self):
        return self.lookup[self.count]

    def powers(self, length, inverse=False):
        step = pow(self.count, -self.sign if inverse else self.sign, MODULUS)
        multiplier = 1
        for _ in range(length):
            yield multiplier
            multiplier = multiplier * step % MODULUS

    def decode(self, body):
        return bytes(
            (self.inverse[cipher] - self.count) * factor % MODULUS
            for cipher, factor in zip(body, self.powers(len(body), inverse=True))
        )


MENU = tuple(
    (Clock(count, TITLES[(i + rotation) % 3], sign), rotation, i, (i + rotation) % 3, j)
    for rotation in range(3)
    for i, count in enumerate(COUNTS)
    for j, sign in enumerate((1, -1))
)


def load_csv():
    by_name = {name: [] for name in FILE_NAMES}
    with CSV.open(newline="") as stream:
        for record in csv.DictReader(stream):
            rows = by_name[record["message"]]
            assert int(record["index"]) == len(rows)
            rows.append((
                int(record["row_pair"]), record["type"], record["digits_base5"], int(record["value"])
            ))
    return [by_name[name] for name in FILE_NAMES]


def load_atlas():
    rows = []
    pattern = re.compile(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \|", re.MULTILINE
    )
    for match in pattern.finditer(ATLAS.read_text()):
        label, left, a, end_a, right, b, end_b, displacement, length = match.groups()
        a, end_a, b, end_b, displacement, length = map(int, (a, end_a, b, end_b, displacement, length))
        i, j = BODY_NAMES.index(left), BODY_NAMES.index(right)
        assert length == end_a - a == end_b - b and displacement == b - a
        assert 0 <= a < end_a <= LENGTHS[i] and 0 <= b < end_b <= LENGTHS[j]
        rows.append((label, i, a, j, b, length))
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    return rows
