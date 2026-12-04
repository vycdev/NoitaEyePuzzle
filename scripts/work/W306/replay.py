"""W306 replay via physical pupil buckets and pairwise equality checks."""

from collections import defaultdict
from dataclasses import dataclass
import json
import re


@dataclass(frozen=True)
class Cell:
    value: int
    row_pair: int
    orientation: str
    digits: tuple
    coordinates: tuple


def physical_cells(rows):
    groups = defaultdict(dict)
    for r, line in enumerate(rows):
        for c, pupil in enumerate(line):
            assert 0 <= pupil < 5
            block, offset = divmod(c, 3)
            if r % 2:
                side, place = ((0, 2), (1, 1), (1, 0))[offset]
            else:
                side, place = ((0, 0), (0, 1), (1, 2))[offset]
            group = groups[r // 2, block, side]
            assert place not in group
            group[place] = pupil, (r, c)
    cells = []
    for (pair, _, side), group in sorted(groups.items()):
        assert set(group) == {0, 1, 2}
        digits, coordinates = zip(*(group[i] for i in range(3)))
        value = int("".join(map(str, digits)), base=5)
        cells.append(Cell(value, pair, ("up", "down")[side], digits, coordinates))
    return tuple(cells)


def paint_carrier(values):
    rows = []
    assert len(values) == 130
    for first in range(0, 130, 26):
        top, bottom = [], []
        for g in range(first, first + 26, 2):
            a, bc = divmod(values[g], 25)
            b, c = divmod(bc, 5)
            d, ef = divmod(values[g + 1], 25)
            e, f = divmod(ef, 5)
            top += [a, b, f]
            bottom += [c, e, d]
        rows.extend((top, bottom))
    return rows


def tags_for(source, law):
    text = "".join(source)
    return tuple((letter, int(law == "repeat" and letter == previous))
                 for letter, previous in zip(text, " " + text))


def first_conflict(tags, glyphs):
    for i, (tag, glyph) in enumerate(zip(tags, glyphs)):
        first_tag = tags.index(tag)
        if glyphs[first_tag] != glyph:
            return first_tag, i, "binding"
        first_glyph = glyphs.index(glyph)
        if tags[first_glyph] != tag:
            return first_glyph, i, "glyph"
    return None


def check(source, law, glyphs):
    head, tail = source
    tags = tags_for(source, law)
    cut = len(head)
    assert len(tags) == len(glyphs) == cut + len(tail)
    head_tags, tail_tags = tags[:cut], tags[cut:]
    conflict = first_conflict(tags, glyphs)
    if conflict is not None and conflict[1] < cut:
        return {"head_exact": False, "conflict": conflict, "qualifies": False}
    forecasts = {i: glyphs[head_tags.index(tag)] for i, tag in enumerate(tail_tags) if tag in head_tags}
    hits = [i for i, glyph in forecasts.items() if glyph == glyphs[cut + i]]
    bindings = {tail_tags[i] for i in hits}
    outside = {tail_tags[i] for i in hits if i >= 5}
    if conflict is None:
        firsts = tuple(tags.index(tag) for tag in tags)
        assert tuple(glyphs[i] for i in firsts) == glyphs
        decoded = tuple(tags[glyphs.index(glyph)] for glyph in glyphs)
        assert decoded == tags
        assert "".join(tag[0] for tag in decoded) == head + tail
    return {
        "head_exact": True, "conflict": conflict, "forecasts": forecasts, "hits": hits,
        "distinct_hits": len(bindings), "outside_distinct_hits": len(outside),
        "qualifies": conflict is None and len(hits) >= 8 and len(bindings) >= 4 and len(outside) >= 3,
    }


def audit_geometry(message_blob, atlas, names, records, starts, frames):
    messages = json.loads(message_blob)["messages"]
    geometry, placements = {}, defaultdict(list)
    for panel, name in names.items():
        message = messages[name]
        cells = physical_cells(message["rows"])
        assert len(cells) == len(records[panel]) == len(message["trigrams"])
        assert [cell.value for cell in cells] == message["values"]
        for i, (cell, row, original) in enumerate(zip(cells, records[panel], message["trigrams"])):
            assert (i, cell.row_pair, cell.orientation, cell.digits, cell.value) == (
                int(row["index"]), int(row["row_pair"]), row["type"],
                tuple(map(int, row["digits_base5"])), int(row["value"]),
            )
            assert cell.coordinates == tuple(map(tuple, original["coordinates"]))
        prefix = 0
        row_starts = []
        for upper, lower in zip(message["rows"][::2], message["rows"][1::2]):
            pupils = len(upper) + len(lower)
            assert pupils % 3 == 0
            if prefix:
                row_starts.append(prefix - 1)
            prefix += pupils // 3
        assert prefix == len(cells) and row_starts == starts[panel]
        geometry[panel] = cells[1:]
        for first, second in zip(row_starts, row_starts[1:]):
            if first >= 24 and second - first >= 19 and second + 20 <= prefix - 1:
                placements[panel, first, second].append("row")

    table = atlas.split("## Passage table", 1)[1].split("## Context termination table", 1)[0]
    entries = re.findall(r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),\d+\) / ([EW]\d) \[(\d+),\d+\)", table, re.M)
    assert len(entries) == 18
    for name, left, a, right, b in entries:
        for leg, (panel, start) in enumerate(((left, int(a)), (right, int(b))), 1):
            if start >= 24 and start + 39 <= len(geometry[panel]):
                placements[panel, start, start + 19].append(f"{name}.{leg}")
    assert {(f.panel, f.head, f.tail): origins for f, origins in frames.items()} == placements

    replayed = {}
    for frame in frames:
        cells = geometry[frame.panel]
        head = cells[frame.head:frame.head + 19]
        tail = cells[frame.tail:frame.tail + 20]
        replayed[frame] = tuple(cell.value for cell in head + tail)
    return geometry, replayed
