"""Exact input allowlist, ordinal framing, and physical certificate addresses."""

import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys
from typing import NamedTuple

from algebra import Arrow

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W296"
BULK = ROOT / "generated/work_W296"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
PANEL_KEYS = {p: f"{'east' if p.startswith('E') else 'west'}{p[1]}" for p in PANELS}
GLYPHS = 83


class Passage(NamedTuple):
    name: str
    left: str
    left_start: int
    right: str
    right_start: int
    length: int
    distinct: int


def atlas_passages(atlas):
    passages = []
    for line in atlas.splitlines():
        match = re.match(
            r"\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) "
            r"\| (-?\d+) \| (\d+) \| (\d+)/(\d+) \|", line
        )
        if not match:
            continue
        name, left, a, end_a, right, b, end_b, offset, length, distinct, repeats = match.groups()
        a, end_a, b, end_b, offset, length, distinct, repeats = map(
            int, (a, end_a, b, end_b, offset, length, distinct, repeats)
        )
        assert end_a - a == end_b - b == length and b - a == offset
        assert distinct + repeats == length and left in PANELS and right in PANELS
        passages.append(Passage(name, left, a, right, b, length, distinct))
    assert [p.name for p in passages] == [f"P{i:02}" for i in range(1, 19)]
    return passages


def registrations(passages, values):
    arrows = []
    for row, p in enumerate(passages):
        for offset in range(p.length):
            x = values[p.left][p.left_start + offset + 1]
            y = values[p.right][p.right_start + offset + 1]
            arrows.append(Arrow(row, offset, x, y))
    return arrows


def eyes():
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import triangles
    sys.path.insert(0, str(ROOT / "scripts/work/W233"))
    from physical_audit import physical_cell

    files = {path: path.read_bytes() for path in (ATLAS, CSV, MESSAGES)}
    passages = atlas_passages(files[ATLAS].decode())
    messages = json.loads(files[MESSAGES])["messages"]
    assert messages.keys() == set(PANEL_KEYS.values())
    original_rows = list(csv.DictReader(io.StringIO(files[CSV].decode())))
    indexed = {(r["message"], int(r["index"])): r for r in original_rows}
    assert len(indexed) == len(original_rows)
    csv_values = {}
    grid_values = {}
    grid_cells = {}
    for panel in PANELS:
        key = PANEL_KEYS[panel]
        tape = sorted((i, r) for (name, i), r in indexed.items() if name == key)
        assert [i for i, _ in tape] == list(range(len(tape)))
        csv_values[panel] = [int(r["value"]) for _, r in tape]
        grid_cells[panel] = triangles(messages[key]["rows"])
        assert grid_cells[panel] == messages[key]["trigrams"]
        grid_values[panel] = [cell["value"] for cell in grid_cells[panel]]
        assert csv_values[panel] == grid_values[panel] == messages[key]["values"]
        for (i, r), cell in zip(tape, grid_cells[panel]):
            assert cell["index"] == i and int(r["row_pair"]) == cell["row_pair"]
            assert r["type"] == cell["type"]
            assert list(map(int, r["digits_base5"])) == cell["digits"]
    assert len(indexed) == sum(map(len, csv_values.values()))
    inventory = {x for values in csv_values.values() for x in values}
    assert inventory == set(range(GLYPHS))
    assert all(v[1] == 66 for v in csv_values.values())

    arrows = registrations(passages, csv_values)
    physical = []
    catalogue = []
    for row, p in enumerate(passages):
        fore, back = {}, {}
        # Independent framing via the sliced body endpoints and W233's cell audit.
        left = grid_cells[p.left][1:][p.left_start:p.left_start + p.length]
        right = grid_cells[p.right][1:][p.right_start:p.right_start + p.length]
        assert len(left) == len(right) == p.length
        for offset, (a, b) in enumerate(zip(left, right)):
            left_index, right_index = p.left_start + offset, p.right_start + offset
            x, first = physical_cell(PANEL_KEYS[p.left], left_index, messages, indexed)
            y, second = physical_cell(PANEL_KEYS[p.right], right_index, messages, indexed)
            assert x == a["value"] and y == b["value"]
            assert fore.setdefault(x, y) == y and back.setdefault(y, x) == x
            physical.append(Arrow(row, offset, x, y))
            endpoints = []
            for panel, label, cell in ((p.left, x, first), (p.right, y, second)):
                endpoints.append({
                    "panel": panel, "body": cell["body_offset"], "trigram": cell["trigram_index"],
                    "label": label, "eyes": cell["coordinates"], "digits": cell["digits"],
                })
            catalogue.append({"row": p.name, "offset": offset, "cells": endpoints})
        assert len(fore) == len(back) == p.distinct
    assert arrows == physical
    return passages, arrows, physical, {
        "inputs_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(data).hexdigest()
                          for path, data in files.items()},
        "panels": {panel: len(values) - 1 for panel, values in csv_values.items()},
        "passages": [p._asdict() for p in passages],
        "incidences_by_id": catalogue,
    }


def retained_ids(arrows, passages, trim, omitted):
    return [i for i, a in enumerate(arrows)
            if a.row != omitted and trim <= a.offset < passages[a.row].length - trim]


def configurations(arrows, passages):
    for trim in (0, 4):
        for omitted in range(-1, len(passages)):
            yield trim, omitted, retained_ids(arrows, passages, trim, omitted)


def save(name, value):
    data = (json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n").encode()
    assert len(data) < 1024 * 1024
    tmp = BULK / (name + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(RESULTS / name)
