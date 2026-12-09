"""Use the CSV layout and independently reconstruct it from saved physical rows."""

import csv
import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles as canonical_triangles


@dataclass(frozen=True)
class Visit:
    raw: int
    pair: int
    rail: str
    digits: tuple
    glyph: int

    @property
    def body(self):
        return self.raw - 1


def physical_visits(rows):
    """Find each triangle as a group of three staggered horizontal positions."""
    assert len(rows) % 2 == 0
    visits = []
    for pair in range(len(rows) // 2):
        staggered = {}
        for side in range(2):
            for col, digit in enumerate(rows[2 * pair + side]):
                assert 0 <= digit < 5
                staggered[2 * col + side] = (side, digit)
        assert sorted(staggered) == list(range(len(staggered)))
        assert len(staggered) % 3 == 0
        for offset in range(0, len(staggered), 3):
            left, center, right = (staggered[offset + j] for j in range(3))
            assert left[0] == right[0] != center[0]
            rail = "up" if left[0] == 0 else "down"
            if rail == "up":
                digits = left[1], right[1], center[1]
            else:
                digits = right[1], left[1], center[1]
            value = int("".join(map(str, digits)), 5)
            visits.append(Visit(len(visits), pair, rail, digits, value))
    return tuple(visits)


def chartless_row_render(widths, glyphs):
    """Assign the digits to a blank native weave using the existing corpus helper."""
    blanks = []
    for width in widths:
        pairs, odd = divmod(width, 2)
        blanks.extend([[None] * (3 * pairs + 2 * odd), [None] * (3 * pairs + odd)])
    assert sum(widths) == len(glyphs)
    shapes = canonical_triangles([[0] * len(row) for row in blanks])
    assert len(shapes) == len(glyphs)
    for triangle, glyph in zip(shapes, glyphs):
        quotient, last = divmod(glyph, 5)
        first, middle = divmod(quotient, 5)
        for (row, col), digit in zip(triangle["coordinates"], (first, middle, last)):
            assert blanks[row][col] is None
            blanks[row][col] = digit
    assert all(value is not None for row in blanks for value in row)
    return blanks


def read_eyes():
    # Read only the two derived carriers. corpus.normalize() would write other files.
    by_name = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            by_name[row["message"]].append(
                Visit(int(row["index"]), int(row["row_pair"]), row["type"],
                      tuple(map(int, row["digits_base5"])), int(row["value"]))
            )
    saved = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    assert set(by_name) == set(saved) == set(NAMES)
    panels = {}
    for name in NAMES:
        native = tuple(by_name[name])
        rows = saved[name]["rows"]
        replay = physical_visits(rows)
        assert native == replay
        assert sum(map(len, rows)) == 3 * len(native)
        assert tuple(visit.glyph for visit in replay) == tuple(saved[name]["values"])
        for row, visit in zip(saved[name]["trigrams"], replay):
            assert (row["index"], row["row_pair"], row["type"], tuple(row["digits"]), row["value"]) == (
                visit.raw, visit.pair, visit.rail, visit.digits, visit.glyph
            )
        assert native[1].glyph == 66
        assert all(a.glyph != b.glyph for a, b in zip(native[1:], native[2:]))
        panels[name] = native
    return panels


def anchor(visits, frame):
    if frame == "first":
        return visits[0].pair
    assert frame == "24+"
    first_in_pair = [a for i, a in enumerate(visits) if i == 0 or a.pair != visits[i - 1].pair]
    return next(visit.pair for visit in first_in_pair if visit.body >= 24)


def placement(visits, first_pair, swap, lengths):
    rail_a, rail_b = ("down", "up") if swap else ("up", "down")
    eligible = [visit for visit in visits if visit.raw > 1 and visit.pair >= first_pair]
    tracks = tuple(
        tuple(visit for visit in eligible if visit.rail == rail)[:size]
        for rail, size in zip((rail_a, rail_b), lengths)
    )
    return tracks if tuple(map(len, tracks)) == lengths else None


def short_name(name):
    return name[0].upper() + name[-1]
