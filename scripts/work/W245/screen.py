"""Count literal core comparisons and score masked boundary runs."""

import argparse
import csv
import itertools
import json
import random
import re
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ATLAS_NOTE = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
OUTPUT = ROOT / "results/work/W245"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LONG_NAMES = tuple(("east" if name.startswith("E") else "west") + name[1:] for name in PANELS)
PANEL_NUMBER = {name: index for index, name in enumerate(PANELS)}
OPENING = 24
WIDTH = 8


@dataclass(frozen=True)
class Core:
    id: str
    first: int
    start: int
    second: int
    other_start: int
    length: int

    @property
    def displacement(self):
        return self.other_start - self.start

    def cell(self, column):
        return self.first, self.start + column, self.second, self.other_start + column


@dataclass
class Geometry:
    all_cores: tuple
    core_cells: dict
    flank_cells: dict
    rows: dict


def load_atlas():
    row_pattern = re.compile(
        r"^\| (P\d\d) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \|", re.M,
    )
    cores = []
    for id_, a, i, j, b, k, m, displacement, length in row_pattern.findall(ATLAS_NOTE.read_text()):
        first, second = PANEL_NUMBER[a], PANEL_NUMBER[b]
        i, j, k, m, displacement, length = map(int, (i, j, k, m, displacement, length))
        assert first < second and j - i == m - k == length and k - i == displacement
        cores.append(Core(id_, first, i, second, k, length))
    assert tuple(row.id for row in cores) == tuple(f"P{i:02d}" for i in range(1, 19))
    return tuple(cores)


def load_csv():
    framed = {name: [] for name in LONG_NAMES}
    metadata = {name: [] for name in LONG_NAMES}
    with CSV_PATH.open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            name = row["message"]
            i, pair, value = (int(row[key]) for key in ("index", "row_pair", "value"))
            digits = row["digits_base5"]
            assert len(digits) == 3 and int(digits, 5) == value
            assert i == len(framed[name])
            framed[name].append(value)
            metadata[name].append((i, pair, row["type"], digits, value))
    assert sum(map(len, framed.values())) == 1036
    assert len({row[0] for row in framed.values()}) == 9
    assert {row[1] for row in framed.values()} == {66}
    bodies = tuple(tuple(framed[name][1:]) for name in LONG_NAMES)
    assert len(set(itertools.chain.from_iterable(bodies))) == 83
    assert all(a != b for row in bodies for a, b in zip(row, row[1:]))
    return bodies, metadata


def ensure_core_patterns(cores, bodies):
    for core in cores:
        left = bodies[core.first][core.start:core.start + core.length]
        right = bodies[core.second][core.other_start:core.other_start + core.length]
        assert len(left) == len(right) == core.length
        assert len(set(zip(left, right))) == len(set(left)) == len(set(right)), core.id


def build_geometry(lengths, all_cores, selected, width=WIDTH, mask_cores=None):
    banned = [{*range(min(OPENING, length))} for length in lengths]
    for core in all_cores if mask_cores is None else mask_cores:
        for panel, start in ((core.first, core.start), (core.second, core.other_start)):
            assert 0 <= start < start + core.length <= lengths[panel]
            banned[panel].update(range(start, start + core.length))
    core_cells = defaultdict(list)
    flank_cells = defaultdict(list)
    row_counts = {}
    for core in selected:
        for column in range(core.length):
            core_cells[core.cell(column)].append(core.id)
        sides = {"left": range(-1, -width - 1, -1),
                 "right": range(core.length, core.length + width)}
        row_counts[core.id] = counts = {}
        for side, columns in sides.items():
            in_bounds = scored = 0
            for column in columns:
                a, i, b, j = cell = core.cell(column)
                if not (0 <= i < lengths[a] and 0 <= j < lengths[b]):
                    break
                in_bounds += 1
                if i not in banned[a] and j not in banned[b]:
                    flank_cells[cell].append(f"{core.id}:{side}")
                    scored += 1
            counts[side] = [in_bounds, scored]
    return Geometry(all_cores, dict(core_cells), dict(flank_cells), row_counts)


def literal_hits(opportunities, bodies):
    return {cell for cell in opportunities
            if bodies[cell[0]][cell[1]] == bodies[cell[2]][cell[3]]}


def runs(hits):
    """Keep every maximal contiguous run, including singletons."""
    result = []
    for a, i, b, j in sorted(hits):
        if (a, i - 1, b, j - 1) in hits:
            continue
        size = 1
        while (a, i + size, b, j + size) in hits:
            size += 1
        result.append((a, i, b, j, size))
    return tuple(result)


def matching(edges):
    """Maximum disjoint subset, breaking equal-size ties by natural pair order."""
    edges = tuple(sorted(set(edges)))

    def search(index, used):
        if index == len(edges):
            return ()
        a, b = edges[index]
        omit = search(index + 1, used)
        if a in used or b in used:
            return omit
        take = ((a, b),) + search(index + 1, used | {a, b})
        return min(omit, take, key=lambda pairs: (-len(pairs), pairs))

    return search(0, set())


def score(hits):
    spans = runs(hits)
    best = matching((a, b) for a, _, b, _, size in spans if size >= 2)
    return (len(best), len(hits)), spans, best


def equality_pattern(body):
    spellings = {}
    return tuple(spellings.setdefault(glyph, len(spellings)) for glyph in body)


def classes(body, fixed):
    pool = defaultdict(list)
    for glyph, count in sorted(Counter(body).items()):
        if glyph not in fixed:
            pool[count].append(glyph)
    return tuple(tuple(pool[key]) for key in sorted(pool))


def sample_labels(bodies, seed, count, additional_fixed=None):
    rng = random.Random(seed)
    fixed = [set(body[:OPENING]) for body in bodies]
    if additional_fixed is not None:
        for reserved, added in zip(fixed, additional_fixed):
            reserved.update(added)
    groups = [classes(body, protected) for body, protected in zip(bodies, fixed)]
    patterns = [equality_pattern(body) for body in bodies]
    histograms = [Counter(body) for body in bodies]
    for _ in range(count):
        packet = []
        for index, body in enumerate(bodies):
            chart = {}
            for group in groups[index]:
                order = list(group)
                rng.shuffle(order)
                chart.update(zip(group, order))
            changed = tuple(chart.get(glyph, glyph) for glyph in body)
            assert changed[:OPENING] == body[:OPENING]
            assert Counter(changed) == histograms[index]
            assert equality_pattern(changed) == patterns[index]
            packet.append(changed)
        yield tuple(packet)


def ordered_cells(cells, hits, bodies):
    return [{"cell": coordinates(cell), "labels": [bodies[cell[0]][cell[1]], bodies[cell[2]][cell[3]]],
             "provenance": cells[cell], "hit": cell in hits} for cell in sorted(cells)]


def coordinates(cell):
    a, i, b, j, *rest = cell
    return [PANELS[a], i, PANELS[b], j, *rest]


def summarize_geometry(geometry, bodies):
    core_hits = literal_hits(geometry.core_cells, bodies)
    flank_hits = literal_hits(geometry.flank_cells, bodies)
    observed, spans, selected = score(flank_hits)
    ceiling, all_spans, all_selected = score(set(geometry.flank_cells))
    return {
        "core_opportunities": len(geometry.core_cells), "core_hits": len(core_hits),
        "core_occurrences": sum(map(len, geometry.core_cells.values())),
        "core_cells": ordered_cells(geometry.core_cells, core_hits, bodies),
        "flank_opportunities": len(geometry.flank_cells), "flank_hits": len(flank_hits),
        "flank_occurrences": sum(map(len, geometry.flank_cells.values())),
        "flank_cells": ordered_cells(geometry.flank_cells, flank_hits, bodies),
        "row_sides_in_bounds_then_masked_in": geometry.rows,
        "score": observed, "hit_runs": [coordinates(run) for run in spans],
        "selected_pairs": [(PANELS[a], PANELS[b]) for a, b in selected],
        "ceiling": ceiling, "eligible_runs": [coordinates(run) for run in all_spans],
        "ceiling_pairs": [(PANELS[a], PANELS[b]) for a, b in all_selected],
    }


def write_receipt(filename, content):
    (OUTPUT / filename).write_text(json.dumps(content, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    started = time.monotonic()
    from controls import run_controls
    from replay import audit_corpus, audit_geometry, audit_score

    control_report = run_controls()
    write_receipt("controls.json", control_report)
    if args.controls_only:
        print(json.dumps({key: value for key, value in control_report.items() if key != "trials"}))
        return
    cores = load_atlas()
    bodies, metadata = load_csv()
    physical, triangles = audit_corpus(bodies, metadata)
    ensure_core_patterns(cores, bodies)
    selected = tuple(core for core in cores if abs(core.displacement) == 1)
    geometry = build_geometry(tuple(map(len, bodies)), cores, selected)
    replay = audit_geometry(physical, cores, selected, geometry)
    result = summarize_geometry(geometry, bodies)
    draws = []
    for packet in sample_labels(bodies, 24512026, 399):
        hits = literal_hits(geometry.flank_cells, packet)
        null_score, _, _ = score(hits)
        audit_score(packet, geometry.flank_cells, hits, null_score)
        draws.append(null_score)
    ge = sum(item >= result["score"] for item in draws)
    result.update({
        "selected_rows": [row.id for row in selected], "literal_scale": "zero-based body",
        "null_seed": 24512026, "null_scores": draws, "null_ge": ge, "inclusive_tail": (1 + ge) / 400,
        "replay": replay, "triangles_verified": triangles,
    })
    write_receipt("primary.json", result)
    print(json.dumps({key: result[key] for key in ("selected_rows", "core_opportunities", "core_hits",
          "flank_opportunities", "flank_hits", "score", "ceiling", "null_ge", "inclusive_tail")}))
    print(f"Wall time {time.monotonic() - started:.3f}s")


if __name__ == "__main__":
    main()
