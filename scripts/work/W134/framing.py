"""Read the fixed W134 atlas and reconcile the two derived Eye formats."""

import csv
import io
import json
import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ATLAS = "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
SOURCE = "notes/gather/GATHER_2253.md"
CSV = "data/derived/trigrams.csv"
JSON = "data/derived/messages.json"
ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
NAMES = {f"{side}{number}": f"{name}{number}"
         for side, name in (("E", "east"), ("W", "west")) for number in range(1, 6)}
BY_NAME = {name: panel for panel, name in NAMES.items()}


@dataclass(frozen=True)
class Passage:
    identifier: str
    left: tuple
    right: tuple
    width: int

    @property
    def legs(self):
        return self.left, self.right

    @property
    def body_pair(self):
        return tuple(sorted((self.left[0], self.right[0]), key=ORDER.index))


def load_text(path, hashes):
    raw = (ROOT / path).read_bytes()
    hashes[path] = sha256(raw).hexdigest()
    return raw.decode("utf-8")


def passages(hashes):
    atlas = load_text(ATLAS, hashes)
    rows = re.findall(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \|",
        atlas, re.M,
    )
    assert [row[0] for row in rows] == [f"P{i:02d}" for i in range(1, 19)]
    result = []
    for identifier, left, a, b, right, c, d, offset, width in rows:
        a, b, c, d, offset, width = map(int, (a, b, c, d, offset, width))
        assert b - a == d - c == width and c - a == offset
        result.append(Passage(identifier, (left, a), (right, c), width))
    # A second parser checks the endpoints before any extraction.
    table = atlas.split("## Passage table", 1)[1].split("## Context termination", 1)[0]
    for line, row in zip((line for line in table.splitlines() if line.startswith("| P")), result):
        identifier, endpoints, offset, width, *_ = [part.strip() for part in line.split("|")[1:-1]]
        assert identifier == row.identifier and int(width) == row.width
        assert endpoints == " / ".join(f"{p} [{start},{start + row.width})" for p, start in row.legs)
        assert int(offset) == row.right[1] - row.left[1]
    return result


def from_csv(document):
    records = {panel: [] for panel in ORDER}
    for record in csv.DictReader(io.StringIO(document)):
        panel = BY_NAME[record["message"]]
        assert int(record["index"]) == len(records[panel])
        digits = record["digits_base5"]
        assert len(digits) == 3 and all(digit in "01234" for digit in digits)
        value = int(record["value"])
        assert int(digits, 5) == value
        records[panel].append((int(record["row_pair"]), record["type"], digits, value))
    return records


def from_physical(message):
    rows = message["rows"]
    assert message["rendered_stream"] == "".join("".join(map(str, row)) + "5" for row in rows)
    assert len(rows) % 2 == 0
    eyes = {(r, c): eye for r, row in enumerate(rows) for c, eye in enumerate(row)}
    assert all(0 <= eye <= 4 for eye in eyes.values())
    used = set()
    records = []
    for r in range(0, len(rows), 2):
        for c in range(0, max(len(rows[r]), len(rows[r + 1])), 3):
            for kind, coords in (
                ("up", ((r, c), (r, c + 1), (r + 1, c))),
                ("down", ((r + 1, c + 2), (r + 1, c + 1), (r, c + 2))),
            ):
                present = [eye for eye in coords if eye in eyes]
                if not present:
                    continue
                assert len(present) == 3 and used.isdisjoint(present)
                used.update(present)
                digits = tuple(eyes[eye] for eye in coords)
                a, b, d = digits
                value = (a * 5 + b) * 5 + d
                stored = message["trigrams"][len(records)]
                assert stored == dict(index=len(records), row_pair=r // 2, type=kind,
                                      coordinates=[list(eye) for eye in coords],
                                      digits=list(digits), value=value)
                records.append((r // 2, kind, "".join(map(str, digits)), value))
    assert used == set(eyes) and len(records) == len(message["trigrams"])
    assert [record[-1] for record in records] == message["values"]
    return records


def eye_bodies(hashes):
    csv_records = from_csv(load_text(CSV, hashes))
    messages = json.loads(load_text(JSON, hashes))["messages"]
    assert set(messages) == {NAMES[panel] for panel in ORDER}
    bodies = {}
    for index, panel in enumerate(ORDER):
        message = messages[NAMES[panel]]
        assert message["engine_id"] == index
        physical = from_physical(message)
        assert physical == csv_records[panel], panel
        body = tuple(record[-1] for record in physical[1:])
        assert body[0] == 66
        assert all(a != b for a, b in zip(body, body[1:]))
        bodies[panel] = body
    assert sum(map(len, bodies.values())) == 1027
    assert len({glyph for body in bodies.values() for glyph in body}) == 83
    return bodies


def atlas_windows(bodies, rows):
    windows = {}
    for row in rows:
        left, right = (bodies[panel][start:start + row.width] for panel, start in row.legs)
        assert len(left) == len(right) == row.width
        assert all((left[i] == left[j]) == (right[i] == right[j])
                   for i in range(row.width) for j in range(i))
        windows[row.identifier] = left, right
    return windows
