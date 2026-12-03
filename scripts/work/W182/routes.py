"""Position maps and independent replay for the Music Machine routes."""

from itertools import product
from pathlib import Path
import sys
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W004"))
from trial import ALPHABET, PLANT_TEXT  # W004's literal chart and supplied texts

WORD = ("POND", "TREE", "LEDGE", "SUN")
UNEQUAL = tuple(map(len, WORD))
EQUAL = (4, 4, 4, 4)
PRINTED = tuple(range(4))
SORTED = tuple(sorted(PRINTED, key=WORD.__getitem__))
N = len(ALPHABET)
CHAR_RANK = {letter: rank for rank, letter in enumerate(ALPHABET)}


class Setting(NamedTuple):
    family: str
    order: str
    sign: int

    @property
    def label(self):
        return f"{self.family}/{self.order}/{self.sign:+d}"

    @property
    def heights(self):
        return EQUAL if self.family == "equal" else UNEQUAL

    @property
    def columns(self):
        return PRINTED if self.order == "printed" else SORTED


MENU = tuple(Setting(*parts) for parts in product(
    ("unequal", "equal", "identity"), ("printed", "sorted"), (1, -1)
))


def layout(length, setting):
    """Return (source position, forward shift) in ciphertext order."""
    for start in range(0, length, 16):
        columns = [[] for _ in WORD]
        source = start
        end = min(start + 16, length)
        for row in range(max(setting.heights)):
            for col, height in enumerate(setting.heights):
                if row < height and source < end:
                    word = WORD[col]
                    shift = setting.sign * CHAR_RANK[word[row % len(word)]]
                    if setting.family == "identity":
                        yield source, shift
                    else:
                        columns[col].append((source, shift))
                    source += 1
        if setting.family != "identity":
            for col in setting.columns:
                yield from columns[col]


def replay_layout(length, setting):
    """Independently rank cells from the capacity mask and enumerate emission slots."""
    heights = setting.heights
    if setting.family == "identity":
        cells = [(r, c) for r in range(max(heights)) for c in range(4) if r < heights[c]]
    else:
        cells = [(r, c) for c in setting.columns for r in range(heights[c])]
    block = []
    for row, col in cells:
        previous_rows = sum(min(row, height) for height in heights)
        columns_to_left = sum(row < heights[left] for left in range(col))
        source = previous_rows + columns_to_left
        shift = setting.sign * ALPHABET.index(WORD[col][row % len(WORD[col])])
        block.append((source, shift))
    return tuple(
        (base + source, shift)
        for base in range(0, length, 16)
        for source, shift in block
        if base + source < length
    )


def encrypt(plain, frame, chart, setting):
    return [frame] + [
        chart[(CHAR_RANK[plain[source]] + shift) % N]
        for source, shift in layout(len(plain), setting)
    ]


def replay_encrypt(plain, frame, chart, setting):
    return [frame] + [
        chart[(ALPHABET.index(plain[source]) + shift) % N]
        for source, shift in replay_layout(len(plain), setting)
    ]


def decrypt(framed, chart_ranks, setting):
    body = framed[1:]
    plain = [""] * len(body)
    for glyph, (source, shift) in zip(body, layout(len(body), setting)):
        plain[source] = ALPHABET[(chart_ranks[glyph] - shift) % N]
    return "".join(plain)
