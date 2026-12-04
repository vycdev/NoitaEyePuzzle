"""Frozen W264 region and visit screens, using only the two derived Eye tables."""

import csv
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

JSON_INPUT = ROOT / "data/derived/messages.json"
CSV_INPUT = ROOT / "data/derived/trigrams.csv"
RESULT = ROOT / "results/work/W264"
SEED = 2642144
DRAW_COUNT = 199
SPLIT = 6
MAPS = {"forward": (1, 2, 3, 4, 5), "reverse": (5, 4, 3, 2, 1)}
STEPS = ((0, -2), (0, 2), (-1, -1), (-1, 1), (1, -1), (1, 1))


@dataclass(frozen=True)
class Panel:
    name: str
    cells: dict
    trigrams: tuple

    def body(self):
        return tuple(self.cells[coords[0]] for coords in self.trigrams[1:])


def point(row, col):
    return row, 2 * col + row % 2


def inputs():
    payload = json.loads(JSON_INPUT.read_text())
    assert payload["orientation_labels"] == ["center", "up", "right", "down", "left"]
    csv_tables = defaultdict(list)
    with CSV_INPUT.open(newline="") as handle:
        for item in csv.DictReader(handle):
            csv_tables[item["message"]].append((
                int(item["index"]), int(item["row_pair"]), item["type"],
                item["digits_base5"], int(item["value"]),
            ))
    assert set(NAMES) == set(payload["messages"]) == set(csv_tables)
    panels = []
    for name in NAMES:
        message = payload["messages"][name]
        rows = message["rows"]
        cells = {point(row, col): digit for row, line in enumerate(rows)
                 for col, digit in enumerate(line)}
        literal = {(item["row"], item["x2"]): item["orientation"]
                   for item in message["glyphs"]}
        assert cells == literal and len(cells) == len(message["glyphs"])
        assert all(glyph["x2"] == point(glyph["row"], glyph["col"])[1]
                   for glyph in message["glyphs"])
        rebuilt = triangles(rows)
        assert rebuilt == message["trigrams"]
        assert [item["value"] for item in rebuilt] == message["values"]
        assert [csv_row(item) for item in rebuilt] == csv_tables[name]
        coords = tuple(tuple(point(r, c) for r, c in item["coordinates"]) for item in rebuilt)
        panels.append(Panel(name, cells, coords))
    assert sum(len(panel.trigrams) - 1 for panel in panels) == 1027
    return panels


def csv_row(item):
    return (item["index"], item["row_pair"], item["type"],
            "".join(map(str, item["digits"])), item["value"])


def components(cells):
    unseen = set(cells)
    while unseen:
        start = min(unseen)
        unseen.remove(start)
        stack = [start]
        component = {start}
        while stack:
            row, col = stack.pop()
            for dr, dc in STEPS:
                neighbor = row + dr, col + dc
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    component.add(neighbor)
                    stack.append(neighbor)
        yield component


def maximal_spans(component, step):
    dr, dc = step
    for row, col in sorted(component):
        if (row - dr, col - dc) in component:
            continue
        length = 1
        while (row + length * dr, col + length * dc) in component:
            length += 1
        if length >= 2:
            yield (row, col), length


def region_geometry(panel):
    records = []
    for index, pupils in enumerate(components(panel.cells)):
        eligible = len(pupils) >= 6 and len({row for row, _ in pupils}) >= 2
        record = {"component": index, "pupils": tuple(sorted(pupils)), "eligible": eligible}
        if eligible:
            horizontal = tuple(maximal_spans(pupils, (0, 2)))
            vertical = tuple(maximal_spans(pupils, (2, 0)))
            clue = min(((site, coords) for site, coords in enumerate(panel.trigrams)
                        if pupils.issuperset(coords)),
                       key=lambda item: (item[0], sorted(item[1])), default=None)
            record.update(horizontal=horizontal, vertical=vertical, clue=clue,
                          sizes=sorted({length for _, length in horizontal + vertical}))
        records.append(record)
    return records


def region_check(panel, geometry):
    checks = []
    for record in geometry:
        if not record["eligible"]:
            continue
        clue = record["clue"]
        digits = tuple(panel.cells[coord] for coord in clue[1]) if clue else None
        named = {label: sorted({mapping[digit] for digit in digits}) if digits else None
                 for label, mapping in MAPS.items()}
        checks.append({"component": record["component"], "digits": digits, "named": named,
                       "matches": {label: sizes == record["sizes"] for label, sizes in named.items()}})
    return checks


def bounded_runs(tape):
    position = 0
    runs = []
    for direction, group in groupby(tape):
        length = sum(1 for _ in group)
        runs.append((position, length, direction))
        position += length
    return runs[1:-1]


def visit_checks(tapes, split):
    panels = [bounded_runs(tape) for tape in tapes]
    anchor = {}
    for panel_index, runs in enumerate(panels[:split]):
        for start, length, direction in runs:
            anchor.setdefault(direction, (panel_index, start, length))
    checks = []
    for runs in panels:
        matches = [anchor.get(direction, (None, None, None))[2] == length
                   for _, length, direction in runs]
        adjacency = [a[1] != b[1] for a, b in zip(runs, runs[1:])]
        checks.append({"runs": runs, "matches": matches, "adjacency": adjacency})
    return anchor, checks


def scores(region, visits):
    totals = {label: sum(check["matches"][label] for panel in region[SPLIT:] for check in panel)
              for label in MAPS}
    trial = [outcome for panel in visits[SPLIT:]
             for outcome in panel["matches"] + panel["adjacency"]]
    totals["visit"] = Fraction(sum(trial), len(trial) or 1)
    return totals


def shuffle(panel, rng):
    first = {coords[0] for coords in panel.trigrams[1:]}
    result = {}
    for stratum in (first, panel.cells.keys() - first):
        coordinates = sorted(stratum)
        digits = [panel.cells[cell] for cell in coordinates]
        rng.shuffle(digits)
        result.update(zip(coordinates, digits))
    assert Counter(result.values()) == Counter(panel.cells.values())
    shuffled = Panel(panel.name, result, panel.trigrams)
    assert Counter(shuffled.body()) == Counter(panel.body())
    return shuffled


def toy_panel(lines):
    cells = {point(row, col): int(digit) for row, line in enumerate(lines)
             for col, digit in enumerate(line) if digit != "."}
    # Every plant puts a complete up triangle at the top left of its main region.
    clue = ((0, 0), (0, 2), (1, 1))
    assert cells.keys() >= set(clue)
    return Panel("toy", cells, (clue,))


def tape(runs):
    return tuple(direction for direction, length in runs for _ in range(length))


REGION_TOYS = (
    (("3333", "3333"), (0, 3), "forward", [4]),
    (("3220", "300"), (0, 3), "forward", [3, 4]),
    (("120", "10", "00"), (0, 2), "forward", [2, 3]),
    (("1200", "300", "00"), (0, 3), "forward", [2, 3, 4]),
    (("322", "222", "..2"), (2, 2), "reverse", [2, 3]),
    (("02000", "000"), (0, 4), "reverse", [3, 5]),
    (("1300", "1000", "00"), (0, 3), "reverse", [2, 4]),
    (("00000..4", "00000"), (0, 2), "reverse", [5]),
)

VISIT_TOYS = (
    (((4, 2), (0, 1), (1, 3), (0, 1), (1, 3), (4, 1)), 1, 2),
    (((0, 1), (3, 2), (2, 1), (3, 2), (4, 3), (1, 2)), 3, 1),
    (((1, 7), (0, 5), (1, 3), (0, 5), (1, 3), (3, 1)), 2, 5),
    (((2, 1), (4, 4), (3, 2), (2, 4), (3, 2), (4, 1)), 4, 1),
    (((1, 1), (3, 3), (2, 2), (1, 4), (0, 3), (2, 1)), 1, 2),
    (((4, 1), (3, 8), (1, 1), (3, 8), (1, 1), (2, 4)), 3, 7),
    (((3, 1), (4, 2), (1, 6), (0, 3), (2, 4), (4, 9)), 4, 3),
    (((0, 9), (1, 2), (0, 1), (1, 2), (0, 1), (1, 8)), 2, 4),
)


def controls():
    region = []
    for lines, gap, label, expected in REGION_TOYS:
        plant = toy_panel(lines)
        geometry = region_geometry(plant)
        positive = next(item for item in geometry if item["eligible"])
        assert positive["sizes"] == expected
        assert region_check(plant, geometry)[0]["matches"][label]
        cells = plant.cells.copy()
        del cells[point(*gap)]
        negative = Panel("gap", cells, plant.trigrams)
        gapped = region_geometry(negative)
        assert sum(item["eligible"] for item in gapped) == 1
        checks = region_check(negative, gapped)
        assert checks[0]["digits"] is not None and not checks[0]["matches"][label]
        region.append({"lines": lines, "gap": gap, "map": label, "plant_sizes": expected,
                       "gap_sizes": next(item["sizes"] for item in gapped if item["eligible"])})
    visits = []
    for specification, gap, replacement in VISIT_TOYS:
        plant = tape(specification)
        mutant = list(specification)
        mutant[gap] = (mutant[gap][0], replacement)
        _, checks = visit_checks((plant, plant, tape(mutant)), split=1)
        assert all(all(panel["matches"] + panel["adjacency"]) for panel in checks[:2])
        assert checks[2]["matches"].count(False) == 1 and not checks[2]["matches"][gap - 1]
        visits.append({"runs": specification, "changed_run": gap, "replacement": replacement,
                       "mutant_adjacency_failures": checks[2]["adjacency"].count(False)})
    return {"region_pairs": region, "visit_pairs": visits}


def compare_null(panels, geometry, observed):
    rng = random.Random(SEED)
    draws = []
    for _ in range(DRAW_COUNT):
        packet = [shuffle(panel, rng) for panel in panels]
        region = [region_check(panel, g) for panel, g in zip(packet, geometry)]
        _, visits = visit_checks([panel.body() for panel in packet], SPLIT)
        draws.append(scores(region, visits))
    tail = {}
    for label, actual in observed.items():
        ge = sum(draw[label] >= actual for draw in draws)
        tail[label] = {"observed": str(actual), "ge": ge,
                       "raw": (ge + 1) / (DRAW_COUNT + 1),
                       "adjusted": min(1.0, 3 * (ge + 1) / (DRAW_COUNT + 1)),
                       "scores": [str(draw[label]) for draw in draws]}
    return tail


def main():
    started = perf_counter()
    calibration = controls()
    panels = inputs()
    geometry = [region_geometry(panel) for panel in panels]
    region = [region_check(panel, g) for panel, g in zip(panels, geometry)]
    anchors, visits = visit_checks([panel.body() for panel in panels], SPLIT)
    draws = compare_null(panels, geometry, scores(region, visits))
    receipt = {"input_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (JSON_INPUT, CSV_INPUT)},
               "controls": calibration, "split": SPLIT, "seed": SEED, "draw_count": DRAW_COUNT,
               "panels": [{"name": panel.name, "pupils": len(panel.cells), "body": len(panel.body()),
                           "geometry": g, "region": r, "visit": v}
                          for panel, g, r, v in zip(panels, geometry, region, visits)],
               "visit_anchors": anchors, "null": draws, "elapsed_seconds": perf_counter() - started}
    (RESULT / "screen.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    print(json.dumps({"panels": [(p.name, len(p.trigrams)) for p in panels],
                      "null": {k: {field: value for field, value in v.items() if field != "scores"}
                               for k, v in draws.items()}, "seconds": receipt["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
