"""Canonical W281 bodies and the published atlas start menu."""

import csv
from collections import defaultdict
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import triangles


ATLAS = "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
MESSAGES = "data/derived/messages.json"
TRIGRAMS = "data/derived/trigrams.csv"
NAMES = {
    "E1": "east1", "W1": "west1",
    "E2": "east2", "W2": "west2",
    "E3": "east3", "W3": "west3",
    "E4": "east4", "W4": "west4", "E5": "east5",
}
MASK = 24


def load():
    paths = (MESSAGES, TRIGRAMS, ATLAS)
    blobs = {path: (ROOT / path).read_bytes() for path in paths}
    receipts = {path: {"bytes": len(blob), "sha256": sha256(blob).hexdigest()}
                for path, blob in blobs.items()}
    messages = json.loads(blobs[MESSAGES])["messages"]
    atlas = blobs[ATLAS].decode("utf-8")
    csv_rows = defaultdict(list)
    for cell in csv.DictReader(io.StringIO(blobs[TRIGRAMS].decode("utf-8"))):
        csv_rows[cell["message"]].append(cell)
    assert set(csv_rows) == set(messages) == set(NAMES.values())

    physical = {}
    for panel, name in NAMES.items():
        message = messages[name]
        cells = triangles(message["rows"])
        assert cells == message["trigrams"]
        assert [cell["value"] for cell in cells] == message["values"]
        assert cells[1]["value"] == 66
        assert len(cells) == len(csv_rows[name])
        for cell, row in zip(cells, csv_rows[name]):
            assert (cell["index"], cell["row_pair"], cell["type"], cell["digits"], cell["value"]) == (
                int(row["index"]), int(row["row_pair"]), row["type"],
                list(map(int, row["digits_base5"])), int(row["value"]))
        physical[panel] = cells[1:]
    assert sum(map(len, physical.values())) == 1027
    return receipts, messages, atlas, physical


def atlas_rows(atlas):
    results = []
    for line in atlas.splitlines():
        fields = line.strip("|").split("|")
        if not re.fullmatch(r" P\d\d ", fields[0]) or len(fields) != 9:
            continue
        legs = re.findall(r"([EW][1-5]) \[(\d+),(\d+)\)", fields[1])
        assert len(legs) == 2
        results.append((fields[0].strip(), tuple((p, int(a), int(b)) for p, a, b in legs)))
    assert [row[0] for row in results] == [f"P{i:02}" for i in range(1, 19)]
    return results


def row_starts(physical):
    return {
        panel: {i for i in range(1, len(cells))
                if cells[i]["row_pair"] != cells[i - 1]["row_pair"]}
        for panel, cells in physical.items()
    }


def start_sources(seams, atlas):
    origins = {panel: defaultdict(set) for panel in NAMES}
    for panel, panel_seams in seams.items():
        for pos in panel_seams:
            if pos >= MASK:
                origins[panel][pos].add("row-pair")
    for passage, legs in atlas_rows(atlas):
        for panel, leg, _ in legs:
            for delta in range(4):
                if leg - delta >= MASK:
                    origins[panel][leg - delta].add(f"{passage}:{delta}")
    return {panel: {start: sorted(sources) for start, sources in sorted(starts.items())}
            for panel, starts in origins.items()}
