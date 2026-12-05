"""Run and record W413's frozen exact chart screen."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from time import perf_counter, process_time

import controls
from feasibility import BitGeometry, ForwardGeometry, PERIOD, SIZE, screen, starts

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W413"
BULK = ROOT / "generated/work_W413"
NOTE = ROOT / "notes/work/WORK_W413.md"
JSON = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
PANELS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
WIDTHS = (26, 28)


def check(condition, *details):
    if not condition:
        raise ValueError(details)


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def save(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, allow_nan=False, separators=(",", ":"))
        file.write("\n")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def freeze():
    local = {Path(module.__file__).resolve() for module in list(sys.modules.values()) if getattr(module, "__file__", None)}
    local = {path for path in local if ROOT / "scripts" in path.parents}
    local.update((Path(__file__).resolve(), JSON, CSV, *controls.protocol.BOOKS.values()))
    inputs = {str(path.relative_to(ROOT)): digest(path) for path in sorted(local)}
    text = NOTE.read_text().split("## Test as fixed before running\n", 1)[1].split("\n## ", 1)[0].strip()
    save(RESULTS / "freeze.json", {"utc": now(), "python": sys.version.splitlines()[0], "inputs": inputs, "protocol": text})


def check_freeze():
    freeze_receipt = json.loads((RESULTS / "freeze.json").read_text())
    for name, value in freeze_receipt["inputs"].items():
        check(digest(ROOT / name) == value, name)


def carriers():
    """Get JSON values and independently reconstruct the CSV's numeric order."""
    messages = json.loads(JSON.read_text())["messages"]
    first = [messages[name]["values"] for name in PANELS]
    csv_records = {name: {} for name in PANELS}
    with CSV.open(newline="") as file:
        for record in csv.DictReader(file):
            name, index = record["message"], int(record["index"])
            digits = tuple(map(int, record["digits_base5"]))
            assert len(digits) == 3 and all(0 <= d <= 4 for d in digits)
            rank_value = int(record["digits_base5"], 5)
            assert rank_value == int(record["value"]) and index not in csv_records[name]
            csv_records[name][index] = (rank_value, int(record["row_pair"]), record["type"], digits)
    second = []
    for name in PANELS:
        records = csv_records[name]
        assert set(records) == set(range(len(records)))
        second.append([records[index][0] for index in range(len(records))])
        rows = messages[name]["rows"]
        physical = []
        used = set()
        for pair, (upper, lower) in enumerate(zip(rows[::2], rows[1::2])):
            for col in range(0, len(upper), 3):
                for kind, coords in (
                    ("up", ((0, col), (0, col + 1), (1, col))),
                    ("down", ((1, col + 2), (1, col + 1), (0, col + 2))),
                ):
                    if not all(c < len((upper, lower)[r]) for r, c in coords):
                        continue
                    assert used.isdisjoint((2 * pair + r, c) for r, c in coords)
                    used.update((2 * pair + r, c) for r, c in coords)
                    digits = tuple((upper, lower)[r][c] for r, c in coords)
                    physical.append((sum(x * 5 ** j for x, j in zip(digits, (2, 1, 0))), pair, kind, digits))
        assert used == {(r, c) for r, row in enumerate(rows) for c in range(len(row))}
        assert physical == [records[i] for i in range(len(physical))]
        assert set(records) == set(range(len(physical)))
    assert first == second and all(row[1] == 66 for row in first)
    first, second = ([row[1:] for row in carrier] for carrier in (first, second))
    assert tuple(map(len, first)) == tuple(controls.protocol.LENGTHS)
    chart = sorted({glyph for row in first for glyph in row})
    csv_chart = sorted({glyph for row in second for glyph in row[1:]})
    assert chart == csv_chart and len(chart) == SIZE
    return first, second, chart


def tiny_exhaustive():
    before, rng = perf_counter(), Random("W413|exhaustive")
    summary = {}
    for period, size, width in ((4, 5, 3), (6, 7, 4)):
        keys = {
            1: list(permutations(range(size), period)),
            2: sorted({key for subset in combinations(range(size), period // 2)
                       for key in permutations([s for s in subset for _ in range(2)])}),
        }
        counts = {m: Counter() for m in keys}
        for index in range(24):
            chart = rng.sample(range(size), size)
            home = (index % 2) + 1
            key = rng.choice(keys[home])
            true_mask = index % 4
            wire = []
            for panel, start in enumerate(starts(true_mask, 3, period // 2, 3)):
                ranks = []
                for i in range(4 + (index + panel) % 8):
                    ranks.append(rng.choice([p for p in range(width) if not ranks or p != ranks[-1]]))
                body = [chart[(p + key[(start + i) % period]) % size] for i, p in enumerate(ranks)]
                if index % 3 == 2:
                    rng.shuffle(body)
                wire.append([size, *body])
            rank_map = {g: r for r, g in enumerate(chart)}
            ranked = [[size, *(rank_map[g] for g in row[1:])] for row in wire]
            first, second = BitGeometry(ranked, period, size, width), ForwardGeometry(wire, chart, period, width)
            result = screen(first, second, 3, menu_panels=3, offset=period // 2, use_w395=(wire, chart, width))
            for mask in range(4):
                offsets = starts(mask, 3, period // 2, 3)
                for multiplicity, options in keys.items():
                    expected = any(direct_check(ranked, offsets, candidate, width, size) for candidate in options)
                    if true_mask == mask and index % 3 != 2 and multiplicity == home:
                        assert expected
                    detail = result["multiplicity"][str(multiplicity)]
                    status = detail["survivors"].get(mask, {}).get("status", "empty")
                    assert status == "admit" if expected else status in ("exclude", "empty")
                    counts[multiplicity][status] += 1
        for arms in counts.values():
            assert arms["admit"] and arms["exclude"] and arms["empty"]
        summary[period] = {"menu": {m: len(ks) for m, ks in keys.items()}, "outcomes": counts}
    return {"periods": summary, "wall_seconds": perf_counter() - before}


def direct_check(rows, offsets, key, width, size):
    for row, start in zip(rows, offsets):
        prev = None
        for i, rank in enumerate(row[1:]):
            letter = (rank - key[(i + start) % len(key)]) % size
            if letter >= width or letter == prev:
                return False
            prev = letter
    return True


def eye():
    begin, cpu = perf_counter(), process_time()
    first, second, chart = carriers()
    label_to_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    ranks = [[SIZE, *(label_to_rank[g] for g in row[1:])] for row in first]
    data = {"chart": chart, "panel_lengths": list(map(len, first)), "views": {}}
    for size in controls.BODIES:
        view = data["views"][str(size)] = {}
        for width in WIDTHS:
            primary = BitGeometry(ranks[:size], PERIOD, SIZE, width)
            forward = ForwardGeometry(second[:size], chart, PERIOD, width)
            detail = screen(primary, forward, size)
            for record in detail["multiplicity"].values():
                assert sum(record["counts"].values()) == 256
                for survivor in record["survivors"].values():
                    for route in survivor.get("routes", []):
                        if "witness" in route:
                            route["witness_sha256"] = sha256(bytes(route.pop("witness"))).hexdigest()
            view[str(width)] = detail
    data.update(started_inputs_checked=True, wall_seconds=perf_counter() - begin, cpu_seconds=process_time() - cpu)
    save(RESULTS / "eye.json", data)
    print({n: {w: {m: r["counts"] for m, r in a["multiplicity"].items()} for w, a in s.items()}
           for n, s in data["views"].items()}, flush=True)


def control():
    cases, generation = controls.generate()
    full = BULK / "controls.json"
    save(full, cases)
    print(generation, flush=True)
    audit = controls.evaluate(cases)
    audit.update(generation=generation, generated_sha256=digest(full))
    save(RESULTS / "controls.json", audit)
    print(audit["summary"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "tiny", "controls", "eye"))
    stage = parser.parse_args().stage
    if stage == "freeze":
        freeze()
        return
    check_freeze()
    if stage == "tiny":
        tiny = tiny_exhaustive()
        save(RESULTS / "tiny.json", tiny)
        print(tiny)
    else:
        {"controls": control, "eye": eye}[stage]()


if __name__ == "__main__":
    main()
