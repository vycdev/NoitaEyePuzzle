"""Read the fixed protection and cross-check the canonical carriers for W405."""

import argparse
import csv
import json
from itertools import islice
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "generated/work_W405"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
PROTECTED = 25  # The physical frame followed by 24 canonical body cells.


def digits(value):
    high, remainder = divmod(value, 25)
    center, low = divmod(remainder, 5)
    return high, center, low


def csv_layout(full):
    layout = {name: [] for name in NAMES}
    values = {name: bytearray() for name in NAMES}
    limits = dict(zip(NAMES, LENGTHS))
    phase = {name: (0, 0) for name in NAMES}
    with CSV.open(newline="", encoding="utf-8") as source:
        for entry in csv.DictReader(source):
            name = entry["message"]
            index, pair = int(entry["index"]), int(entry["row_pair"])
            if index != len(layout[name]) or not 0 <= index < limits[name]:
                raise ValueError(f"Invalid CSV index: {name} {index}")
            previous_pair, offset = phase[name]
            if pair == previous_pair + 1:
                previous_pair, offset = pair, 0
            if pair != previous_pair:
                raise ValueError(f"Invalid CSV row pair: {name} {index}")
            column = 3 * (offset // 2)
            upper, lower = 2 * pair, 2 * pair + 1
            if offset % 2 == 0 and entry["type"] == "up":
                coords = ((upper, column), (upper, column + 1), (lower, column))
            elif offset % 2 == 1 and entry["type"] == "down":
                coords = ((lower, column + 2), (lower, column + 1), (upper, column + 2))
            else:
                raise ValueError(f"Invalid CSV triangle direction: {name} {index}")
            phase[name] = pair, offset + 1
            layout[name].append(coords)
            if full or index < PROTECTED:
                value = int(entry["value"])
                if not 0 <= value < 83 or "".join(map(str, digits(value))) != entry["digits_base5"]:
                    raise ValueError(f"Invalid CSV digits: {name} {index}")
                values[name].append(value)
    for name in NAMES:
        if len(layout[name]) != limits[name] or values[name][1] != 66:
            raise ValueError(f"Invalid panel dimensions or marker: {name}")
        expected = limits[name] if full else PROTECTED
        if len(values[name]) != expected:
            raise ValueError(f"Wrong protected or scored width: {name}")
    return layout, values


def physical_cells(rows):
    if len(rows) % 2:
        raise ValueError("Unpaired physical rows")
    for r in range(0, len(rows), 2):
        top, bottom = rows[r:r + 2]
        complete = len(top) == len(bottom) and len(top) % 3 == 0
        upward_end = len(top) == len(bottom) + 1 and len(top) % 3 == 2
        if not (complete or upward_end):
            raise ValueError("Invalid row span")
        for left in range(0, len(top), 3):
            if len(top) - left < 2 or len(bottom) - left < 1:
                raise ValueError("Partial upward triangle")
            yield ((r, left), (r, left + 1), (r + 1, left)), (top[left], top[left + 1], bottom[left])
            if len(top) - left >= 3:
                if len(bottom) - left < 3:
                    raise ValueError("Partial downward triangle")
                yield ((r + 1, left + 2), (r + 1, left + 1), (r, left + 2)), (
                    bottom[left + 2], bottom[left + 1], top[left + 2]
                )


def dimensions(layout):
    occupied = {}
    for triangle in layout:
        for row, col in triangle:
            if col in occupied.setdefault(row, set()):
                raise ValueError("Overlapping physical pupils")
            occupied[row].add(col)
    spans = []
    for row in range(len(occupied)):
        cols = occupied[row]
        if cols != set(range(len(cols))):
            raise ValueError("Hole in physical pupil coverage")
        spans.append(len(cols))
    if sum(spans) != 3 * len(layout):
        raise ValueError("Unaccounted physical pupils")
    return spans


def check_json(layout, csv_values, full):
    corpus = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    total = 0
    for name in NAMES:
        message = corpus[name]
        rows = message["rows"]
        if [len(row) for row in rows] != dimensions(layout[name]):
            raise ValueError(f"Physical dimensions differ between carriers: {name}")
        expected = csv_values[name]
        for i, (coords, triple) in enumerate(islice(physical_cells(rows), len(expected))):
            a, b, c = triple
            recorded = message["trigrams"][i]
            value = (a * 5 + b) * 5 + c
            if not all(0 <= d < 5 for d in triple) or coords != layout[name][i]:
                raise ValueError(f"Physical digits or coordinates differ: {name} {i}")
            if value != expected[i] or value != recorded["value"] or value != message["values"][i]:
                raise ValueError(f"Carrier values differ: {name} {i}")
            if list(triple) != recorded["digits"] or [list(p) for p in coords] != recorded["coordinates"]:
                raise ValueError(f"Physical versus redundant JSON triple differs: {name} {i}")
            total += 1
        if full and len(message["trigrams"]) != len(expected):
            raise ValueError(f"Trigram length differs: {name}")
    if total != sum(map(len, csv_values.values())):
        raise ValueError("Truncated independent carrier replay")
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("head", "eye"))
    options = parser.parse_args()
    full = options.stage == "eye"
    if full:
        receipt = ROOT / "results/work/W405/primary.json"
        if not json.loads(receipt.read_text())["primary_calibrated"]:
            raise SystemExit("The frozen calibration did not permit Eye suffix scoring")
    layout, values = csv_layout(full)
    compared = check_json(layout, values, full)
    print(f"{compared} canonical triples independently reconstructed from physical rows and CSV")
    packet = b"".join(values[name] for name in NAMES)
    if full:
        head = b"".join(values[name][:PROTECTED] for name in NAMES)
        if head != (WORK / "head.bin").read_bytes():
            raise ValueError("Eye packet changed the frozen setup prefix")
        with (WORK / "eye.bin").open("xb") as output:
            output.write(packet)
    else:
        (WORK / "head.bin").write_bytes(packet)
        layout_data = {name: {"spans": dimensions(layout[name]), "coords": layout[name]} for name in NAMES}
        (WORK / "layout.json").write_text(json.dumps(layout_data, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
