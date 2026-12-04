"""Centroid geometry and a count-conditioned crossing baseline for W208."""

import csv
import json
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W208"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
STEPS = ((18, 0), (0, 6))
ORDERS = tuple(permutations(range(3)))
MENU = tuple((pupil, order) for pupil in range(3) for order in ORDERS)
RESIDUES = tuple(tuple((value // divisor) % 5 % 3 for value in range(125))
                 for divisor in (25, 5, 1))


@dataclass(frozen=True)
class Window:
    cells: tuple
    mask: int
    orientation: int
    interior: bool


def centroid(trigram):
    coordinates = trigram["coordinates"]
    return (sum(2 * col + row % 2 for row, col in coordinates),
            sum(row for row, _ in coordinates))


def popcount(mask):
    return bin(mask).count("1")


class Panel:
    def __init__(self, name, size, points):
        self.name = name
        self.size = size
        self.points = points
        self.eligible = tuple(sorted(index for plane in points for index in plane.values()))
        self.strata = tuple(tuple(sorted(plane.values())) for plane in points)
        self.excluded = tuple(sorted(set(range(size)).difference(self.eligible)))
        self.windows = []
        self.local = []
        for axis, (dx, dy) in enumerate(STEPS):
            windows = []
            planes = []
            for orientation, plane in enumerate(points):
                ordered = sorted(plane, key=lambda point: (point[1 - axis], point[axis]))
                local_starts = []
                for offset, (x, y) in enumerate(ordered):
                    coordinates = ((x, y), (x + dx, y + dy), (x + 2 * dx, y + 2 * dy))
                    if all(point in plane for point in coordinates):
                        cells = tuple(plane[point] for point in coordinates)
                        assert list(coordinates) == ordered[offset:offset + 3]
                        mask = sum(1 << cell for cell in cells)
                        windows.append(Window(cells, mask, orientation, (x - dx, y - dy) in plane))
                        local_starts.append(offset)
                planes.append((tuple(plane[point] for point in ordered), tuple(local_starts)))
            self.windows.append(tuple(windows))
            self.local.append(tuple(planes))

    def inventory(self):
        horizontal, vertical = self.windows
        horizontal_mask = 0
        vertical_mask = 0
        for window in horizontal:
            horizontal_mask |= window.mask
        for window in vertical:
            vertical_mask |= window.mask
        motifs = self.motifs()
        return {
            "panel": self.name,
            "cells": self.size,
            "eligible_by_orientation": list(map(len, self.strata)),
            "windows": [len(horizontal), len(vertical)],
            "interior_windows": [sum(window.interior for window in axis) for axis in self.windows],
            "possible_crossing_cells": popcount(horizontal_mask & vertical_mask),
            "equal_slot_motifs": len(motifs),
        }

    def motifs(self):
        # A shared cell has to occupy the same role slot in both windows.
        return [(h, v, slot)
                for h in self.windows[0]
                for v in self.windows[1]
                if h.mask & v.mask
                for slot in range(3) if h.cells[slot] == v.cells[slot]]

    def expectation(self, counts):
        total = Fraction()
        for orientation in range(2):
            h_cells, h_starts = self.local[0][orientation]
            v_cells, v_starts = self.local[1][orientation]
            h_num, h_den = cover_counts(h_cells, h_starts, counts[0][orientation])
            v_num, v_den = cover_counts(v_cells, v_starts, counts[1][orientation])
            total += Fraction(sum(h_num.get(cell, 0) * weight for cell, weight in v_num.items()),
                              h_den * v_den)
        return total


def load_geometry():
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    panels = []
    for name in NAMES:
        trigrams = messages[name]["trigrams"]
        tiles = Counter()
        for trigram in trigrams:
            row, col = trigram["coordinates"][0]
            tiles[row // 2, col // 3] += 1
        assert set(tiles.values()) <= {1, 2}
        points = ({}, {})
        for index, trigram in enumerate(trigrams):
            assert trigram["index"] == index
            row, col = trigram["coordinates"][0]
            if index >= 25 and tiles[row // 2, col // 3] == 2:
                orientation = ("up", "down").index(trigram["type"])
                point = centroid(trigram)
                assert point not in points[orientation]
                points[orientation][point] = index
        panels.append(Panel(name, len(trigrams), points))
    return panels


def csv_labels(panels):
    values = {panel.name: [] for panel in panels}
    path = ROOT / "data/derived/trigrams.csv"
    with path.open(newline="") as handle:
        for record in csv.DictReader(handle):
            labels = values[record["message"]]
            label = int(record["value"])
            assert int(record["index"]) == len(labels) and int(record["digits_base5"], 5) == label
            labels.append(label)
    assert all(len(values[panel.name]) == panel.size for panel in panels)
    return [values[panel.name] for panel in panels]


@lru_cache(maxsize=8192)
def cover_counts(cells, starts, count):
    """Uniform non-overlapping window placements, with one numerator per cell."""
    if not count:
        return {}, 1
    size = len(cells)
    starts = set(starts)
    prefix = [[0] * (count + 1) for _ in range(size + 1)]
    suffix = [[0] * (count + 1) for _ in range(size + 1)]
    prefix[0][0] = suffix[size][0] = 1
    for end in range(1, size + 1):
        prefix[end] = prefix[end - 1].copy()
        if end - 3 in starts:
            for chosen in range(1, count + 1):
                prefix[end][chosen] += prefix[end - 3][chosen - 1]
    for start in range(size - 1, -1, -1):
        suffix[start] = suffix[start + 1].copy()
        if start in starts:
            for chosen in range(1, count + 1):
                suffix[start][chosen] += suffix[start + 3][chosen - 1]
    denominator = prefix[size][count]
    assert denominator == suffix[0][count] and denominator > 0
    numerators = Counter()
    for start in starts:
        weight = sum(prefix[start][before] * suffix[start + 3][count - 1 - before]
                     for before in range(count))
        for cell in cells[start:start + 3]:
            numerators[cell] += weight
    assert sum(numerators.values()) == 3 * count * denominator
    return numerators, denominator


def write_receipt(filename, receipt):
    (OUT / filename).write_text(json.dumps(receipt, indent=2) + "\n")
