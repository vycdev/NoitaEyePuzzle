"""Classify unadvanced card moves by their nontrivial cycles."""
from collections import Counter
from pathlib import Path

IDENTITY, SWAP, TRIANGLE, TWO_SWAPS, FOUR_CYCLE = range(5)
TYPE_NAMES = ("identity", "swap", "3-cycle", "two swaps", "4-cycle")
RUNGS = {
    "A": (IDENTITY, TRIANGLE, TWO_SWAPS),
    "B": (IDENTITY, SWAP, TRIANGLE, TWO_SWAPS),
    "C": tuple(range(5)),
}


def move_type(row):
    moved = [i for i, j in enumerate(row) if i != j]
    if len(moved) < 4:
        return {0: IDENTITY, 2: SWAP, 3: TRIANGLE}[len(moved)]
    assert len(moved) == 4
    return TWO_SWAPS if row[row[moved[0]]] == moved[0] else FOUR_CYCLE


def read_rows(path):
    with Path(path).open() as stream:
        return {bytes(map(int, line.split())) for line in stream}


def compare_catalogues(narrow_path, wide_path):
    narrow, wide = read_rows(narrow_path), read_rows(wide_path)
    assert len(wide) == 221474
    assert all(len(row) == 29 and len(set(row)) == 29 and max(row) == 28 for row in wide)
    counts = Counter(move_type(row) for row in wide)
    even = {row for row in wide if move_type(row) in RUNGS["A"]}
    return dict(narrow=len(narrow), even=len(even), wide=len(wide), even_membership_equal=narrow == even,
                narrow_only=len(narrow - even), even_only=len(even - narrow),
                types={TYPE_NAMES[t]: counts[t] for t in range(5)},
                rungs={r: len(narrow) if r == "A" else sum(counts[t] for t in ts)
                       for r, ts in RUNGS.items()})
