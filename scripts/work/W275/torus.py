"""Direct first return on the two 83-rank charts."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from string import ascii_uppercase

ROWS, COLS, SIZE = 9, 10, 83
PALETTE = ascii_uppercase + "ÅÄÖ "
ALPHABET = (PALETTE + "".join(chr(i) for i in range(32, 127) if chr(i) not in PALETTE))[:SIZE]
EGG, BIRD = (tuple(ALPHABET.index(letter) for letter in word) for word in ("MUNA", "LINTU"))


@dataclass(frozen=True)
class Setting:
    layout: str
    swap_west: bool
    sign: int
    axis: str = "both"

    @property
    def label(self):
        roles = "west-swap" if self.swap_west else "same"
        return f"{self.layout}/{roles}/{self.sign:+d}/{self.axis}"

    def translation(self, name, clock):
        row, column = EGG[clock % len(EGG)], BIRD[clock % len(BIRD)]
        if self.swap_west and name.startswith("west"):
            row, column = column, row
        return (
            self.sign * row if self.axis != "column" else 0,
            self.sign * column if self.axis != "row" else 0,
        )


PRIMARY = tuple(Setting(*args) for args in product(("row", "column"), (False, True), (1, -1)))
CONTROLS = tuple(Setting(s.layout, s.swap_west, s.sign, axis)
                 for s in PRIMARY for axis in ("row", "column"))
MENU = PRIMARY + CONTROLS


def first_return(rank, row_step, column_step, layout):
    if layout == "row":
        row, column = divmod(rank, COLS)
    else:
        column, row = divmod(rank, ROWS)
    for distance in range(1, ROWS * COLS + 1):
        row = (row + row_step) % ROWS
        column = (column + column_step) % COLS
        target = row * COLS + column if layout == "row" else column * ROWS + row
        if target < SIZE:
            return target, distance
    raise AssertionError("a translation orbit failed to return to its occupied start")


@lru_cache(maxsize=None)
def walk_table(layout, row_step, column_step):
    return tuple(first_return(rank, row_step, column_step, layout) for rank in range(SIZE))


def transform(ranks, name, setting, direction):
    output = []
    skips = []
    for clock, rank in enumerate(ranks):
        row_step, column_step = setting.translation(name, clock)
        table = walk_table(setting.layout, direction * row_step % ROWS, direction * column_step % COLS)
        target, distance = table[rank]
        output.append(target)
        skips.append(distance - 1)
    return output, skips


def decode(ranks, name, setting):
    output, skips = transform(ranks, name, setting, -1)
    return "".join(ALPHABET[rank] for rank in output), skips
