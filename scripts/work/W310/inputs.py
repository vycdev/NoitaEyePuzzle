"""Read only the registered Eye files and atlas passage table."""

import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess

from scan import NAMES, Run


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NOTE = ROOT / "notes/work/WORK_W310.md"
OUT = ROOT / "results/work/W310"
BULK = ROOT / "generated/work_W310"
JSON_PATH = ROOT / "data/derived/messages.json"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
ATLAS_PATH = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
BODY_PREFIX = 24


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


def short(name):
    return name[0].upper() + name[-1]


def atlas_intervals(text):
    intervals = []
    for line in text.splitlines():
        if re.match(r"^\| P\d\d \|", line) and "/" in line.split("|")[2]:
            fields = line.split("|")
            ends = re.findall(r"([EW][1-5]) \[(\d+),(\d+)\)", fields[2])
            assert len(ends) == 2
            intervals.append((fields[1].strip(), [(NAMES.index(p), int(lo), int(hi)) for p, lo, hi in ends]))
    assert [row_id for row_id, _ in intervals] == [f"P{i:02}" for i in range(1, 19)]
    return intervals


def make_runs(bodies, masks, join_rows=False):
    runs = []
    for panel, body in enumerate(bodies):
        index = 0
        while index < len(body):
            if index in masks[panel]:
                index += 1
                continue
            start, row = index, body[index][0]
            while (index < len(body) and index not in masks[panel]
                   and (join_rows or body[index][0] == row)):
                index += 1
            runs.append(Run(panel, row, start, tuple(value for _, value in body[start:index])))
    return runs


def read_inputs():
    csv_bytes, json_bytes, atlas_bytes = (path.read_bytes() for path in (CSV_PATH, JSON_PATH, ATLAS_PATH))
    pins = {str(path.relative_to(ROOT)): digest(blob) for path, blob in
            zip((CSV_PATH, JSON_PATH, ATLAS_PATH), (csv_bytes, json_bytes, atlas_bytes))}
    by_panel = {name: [] for name in NAMES}
    for record in csv.DictReader(io.StringIO(csv_bytes.decode())):
        name = short(record["message"])
        glyph = int(record["value"])
        assert int(record["index"]) == len(by_panel[name])
        assert int(record["digits_base5"], 5) == glyph
        by_panel[name].append((int(record["row_pair"]), glyph, record["type"], record["digits_base5"]))
    physical = {short(key): obj for key, obj in json.loads(json_bytes)["messages"].items()}
    for name in NAMES:
        records = by_panel[name]
        message = physical[name]
        assert [value for _, value, _, _ in records] == message["values"]
        assert records[1][1] == 66
    assert sum(map(len, by_panel.values())) == 1036
    bodies = [[(row, value) for row, value, _, _ in by_panel[p][1:]] for p in NAMES]
    atlas_text = atlas_bytes.decode()
    intervals = atlas_intervals(atlas_text)
    atlas_sets = [set() for _ in NAMES]
    for _, endpoints in intervals:
        for p, lo, hi in endpoints:
            assert 0 <= lo < hi <= len(bodies[p])
            atlas_sets[p].update(range(lo, hi))
    assert sum(map(len, atlas_sets)) == 363
    masks = [set(range(BODY_PREFIX)) | core for core in atlas_sets]
    return bodies, masks, by_panel, physical, atlas_text, intervals, pins
