"""The literal W275 chart and signed inverse walk."""

from dataclasses import dataclass
from itertools import product
from string import ascii_uppercase


HEIGHT, WIDTH, SIZE = 9, 10, 83
PALETTE = ascii_uppercase + "ÅÄÖ "
ALPHABET = (PALETTE + "".join(
    chr(value) for value in range(32, 127) if chr(value) not in PALETTE
))[:SIZE]
WORDS = tuple(tuple(ALPHABET.index(letter) for letter in word) for word in ("MUNA", "LINTU"))
PERIOD = 20


@dataclass(frozen=True)
class Setting:
    swap_west: bool
    order: str
    sign: int
    axes: str = "both"

    @property
    def label(self):
        sides = "swap-west" if self.swap_west else "same"
        return f"{sides}/{self.order}/{self.sign:+d}/{self.axes}"

    def shift(self, west, clock):
        row_word, col_word = WORDS[::-1] if west and self.swap_west else WORDS
        row_shift = self.sign * row_word[clock % len(row_word)] if self.axes != "column" else 0
        col_shift = self.sign * col_word[clock % len(col_word)] if self.axes != "row" else 0
        return row_shift, col_shift


def menu(axes=("both", "row", "column")):
    return tuple(
        Setting(swap, order, sign, arm)
        for arm, swap, order, sign in product(axes, (False, True), ("row", "column"), (1, -1))
    )


def walk(rank, order, row_shift, col_shift):
    """Return the next occupied rank, with the number of skipped sites."""
    if order == "row":
        row, col = divmod(rank, WIDTH)
    else:
        col, row = divmod(rank, HEIGHT)
    for skipped in range(HEIGHT * WIDTH):
        row = (row + row_shift) % HEIGHT
        col = (col + col_shift) % WIDTH
        target = row * WIDTH + col if order == "row" else col * HEIGHT + row
        if target < SIZE:
            return target, skipped
    raise AssertionError("A translation must return to the supplied occupied site")


def decrypt(values, setting, west, chart_index):
    text = []
    skipped_sites = 0
    for clock, glyph in enumerate(values):
        dr, dc = setting.shift(west, clock)
        rank, skipped = walk(chart_index[glyph], setting.order, -dr, -dc)
        text.append(ALPHABET[rank])
        skipped_sites += skipped
    return "".join(text), skipped_sites
