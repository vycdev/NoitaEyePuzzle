"""Read and replay the paired-row geometry for W280."""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from itertools import accumulate, chain, groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

PANEL_LABELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LAYOUTS = tuple((reverse, back) for reverse in (False, True) for back in (False, True))


@dataclass(frozen=True)
class Geometry:
    row_lengths: tuple[int, ...]
    frame: tuple[tuple[int, int], ...]
    body: tuple[tuple[tuple[int, int], ...], ...]
    pair_sizes: tuple[int, ...]

    @property
    def seams(self):
        return tuple(accumulate(3 * size for size in self.pair_sizes))[:-1]

    def path(self, reverse):
        trigrams = (cells[::-1] if reverse else cells for cells in self.body)
        return tuple(chain.from_iterable(trigrams))


def make_geometry(row_lengths):
    """Assign pupils to triangles by the residue class of each actual coordinate."""
    slots = {
        (0, 0): (0, 0), (0, 1): (0, 1), (1, 0): (0, 2),
        (1, 2): (1, 0), (1, 1): (1, 1), (0, 2): (1, 2),
    }
    sites = []
    for row, width in enumerate(row_lengths):
        for column in range(width):
            kind, slot = slots[row % 2, column % 3]
            sites.append(((row // 2, column // 3, kind, slot), (row, column)))
    sites.sort()
    by_triangle = []
    sizes = [0] * (len(row_lengths) // 2)
    for key, group in groupby(sites, key=lambda site: site[0][:3]):
        members = list(group)
        assert [site[0][3] for site in members] == [0, 1, 2]
        by_triangle.append(tuple(coord for _, coord in members))
        sizes[key[0]] += 1
    sizes[0] -= 1
    return Geometry(tuple(row_lengths), by_triangle[0], tuple(by_triangle[1:]), tuple(sizes))


def paint(geometry, pairs, frame_digits):
    """Write canonical trigrams back to their original physical sites."""
    rows = [[-1] * width for width in geometry.row_lengths]
    digits = chain((frame_digits,), chain.from_iterable(pairs))
    coordinates = chain((geometry.frame,), geometry.body)
    assert tuple(map(len, pairs)) == geometry.pair_sizes
    for trigram, cells in zip(digits, coordinates):
        for digit, (row, column) in zip(trigram, cells):
            rows[row][column] = digit
    assert all(0 <= digit < 5 for row in rows for digit in row)
    return tuple(tuple(row) for row in rows)


@dataclass(frozen=True)
class Panel:
    geometry: Geometry
    pairs: tuple[tuple[tuple[int, int, int], ...], ...]
    rows: tuple[tuple[int, ...], ...]

    @property
    def frame_digits(self):
        return tuple(self.rows[row][column] for row, column in self.geometry.frame)


def load_eyes():
    json_path = ROOT / "data/derived/messages.json"
    csv_path = ROOT / "data/derived/trigrams.csv"
    messages = json.loads(json_path.read_text(encoding="utf-8"))["messages"]
    csv_panels = defaultdict(list)
    with csv_path.open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle):
            csv_panels[record["message"]].append(record)
    assert set(csv_panels) == set(messages) == set(NAMES)

    panels = []
    for name in NAMES:
        message = messages[name]
        rows = tuple(tuple(row) for row in message["rows"])
        from_rows = triangles(rows)
        records = csv_panels[name]
        assert from_rows == message["trigrams"]
        assert len(records) == len(from_rows)
        geometry = make_geometry(tuple(map(len, rows)))
        physical_coords = (geometry.frame,) + geometry.body
        assert physical_coords == tuple(tuple(map(tuple, tri["coordinates"])) for tri in from_rows)
        for record, trigram in zip(records, from_rows):
            assert int(record["index"]) == trigram["index"]
            assert int(record["row_pair"]) == trigram["row_pair"]
            assert record["type"] == trigram["type"]
            assert tuple(map(int, record["digits_base5"])) == tuple(trigram["digits"])
            assert int(record["value"]) == trigram["value"]
        assert [int(record["value"]) for record in records] == message["values"]
        assert int(records[1]["value"]) == 66 and records[1]["digits_base5"] == "231"
        pairs = tuple(tuple(tuple(map(int, item["digits_base5"])) for item in group)
                      for _, group in groupby(records[1:], key=lambda item: int(item["row_pair"])))
        panel = Panel(geometry, pairs, rows)
        assert paint(geometry, pairs, panel.frame_digits) == rows
        panels.append(panel)

    assert sum(len(panel.geometry.body) for panel in panels) == 1027
    hashes = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
              for path in (json_path, csv_path)}
    return tuple(panels), hashes


def replay_fields(panel, layout, phase):
    """Read ordered tag fields by their physical pupil coordinates."""
    reverse, back = layout
    path = panel.geometry.path(reverse)
    complete_groups = len(range(phase, len(path) - 4, 5))
    tag_offset = 3 if back else 0
    starts = range(phase + tag_offset, phase + tag_offset + 5 * complete_groups, 5)
    fields = tuple((path[start], path[start + 1]) for start in starts)
    tags = tuple(tuple(panel.rows[row][column] for row, column in field) for field in fields)

    # Derive cuts from the row-pair adjacency in the coordinate path.
    stops = [group for group in range(2, len(fields) - 1)
             if path[phase + 5 * group - 1][0] // 2 != path[phase + 5 * group][0] // 2]
    transitions = [group for group, (left, right) in enumerate(zip(tags, tags[1:]), 1) if left != right]
    constant = bool(tags) and not transitions
    changed = transitions[0] if len(transitions) == 1 and transitions[0] in stops else None
    trim_ends = (path[:phase], path[phase + 5 * complete_groups:])
    return tags, fields, tuple(stops), constant, changed, trim_ends


def replay_payload(panel, layout, phase):
    reverse, back = layout
    body_path = panel.geometry.path(reverse)
    starts = range(phase, len(body_path) - 4, 5)
    offset = 0 if back else 2
    return tuple(tuple(panel.rows[row][column] for row, column in body_path[start + offset:start + offset + 3])
                 for start in starts)
