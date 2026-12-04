#!/usr/bin/env python3
"""W324 geometry, shoulder-only registration and conditional transfer score."""

import csv
import json
import random
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W303"))
from screen import digest, edit_rule, label_of, digits, read_rows, save, stamp  # noqa: E402

OUT = ROOT / "results/work/W324"
GENERATED = ROOT / "generated/work_W324"
CSV = ROOT / "data/derived/trigrams.csv"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
SPLITS = {"train": PANELS[:4], "hold": PANELS[4:]}
RAW = dict(zip(("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"), PANELS))
SHOULDER = (*range(8), *range(12, 20))
GAP = range(8, 12)
DRAWS = 399


def csv_rows():
    with CSV.open(newline="") as stream:
        reader = csv.reader(stream)
        assert next(reader) == ["message", "index", "row_pair", "type", "digits_base5", "value"]
        yield from reader


def read_layout():
    """Only address columns are used before the geometry certificate."""
    rows = {panel: [] for panel in PANELS}
    for raw, index, pair, *_ in csv_rows():
        panel = RAW[raw]
        assert int(index) == len(rows[panel])
        rows[panel].append(int(pair))
    assert sum(map(len, rows.values())) == 1036
    return rows


def eye_masks(rows):
    masks = {panel: set(range(24)) for panel in PANELS}
    for pair in read_rows(None).values():
        for panel, start, end in pair:
            groups = {rows[panel][start + 1], rows[panel][end]}
            masks[panel].update(range(start, end))
            masks[panel].update(i for i, row in enumerate(rows[panel][1:]) if row in groups)
    return masks


def read_labels(locations):
    """Read values only at explicitly admitted physical addresses."""
    labels = {panel: {} for panel in PANELS}
    for raw, index, _, _, base5, value in csv_rows():
        panel, body_index = RAW[raw], int(index) - 1
        if (panel, body_index) in locations:
            labels[panel][body_index] = int(value)
            assert int(base5, 5) == int(value)
    assert sum(map(len, labels.values())) == len(locations)
    return labels


def matching(edges):
    """Return one exact maximum matching of the panel-pair graph."""
    sizes = {panel for edge in edges for panel in edge}
    for size in range(len(sizes) // 2, 0, -1):
        for choice in combinations(sorted(edges), size):
            if len({panel for edge in choice for panel in edge}) == 2 * size:
                return choice
    return ()


def group_positions(tract, offsets):
    a, b, sa, sb = tract
    return tuple(((a, sa + i), (b, sb + i)) for i in offsets)


def locations(tracts, offsets):
    return {cell for tract in tracts for pair in group_positions(tract, offsets) for cell in pair}


def census(comparisons):
    edges = Counter((a[0], b[0]) for a, b in comparisons)
    witness = matching(edges)
    return {"count": sum(edges.values()), "pair_counts": {"-".join(k): v for k, v in edges.items()},
            "matching": len(witness), "matching_witness": witness}


@dataclass
class Layout:
    starts: dict
    unmasked_starts: dict
    menus: dict
    shoulder_cells: set

    @classmethod
    def build(cls, rows, masks):
        starts, unmasked = {}, {}
        for panel in PANELS:
            raw = rows[panel]
            unmasked[panel] = [
                i - 1 for i in range(1, len(raw))
                if raw[i - 1] != raw[i] and i - 1 not in masks[panel]
            ]
            starts[panel] = [
                i for i in unmasked[panel] if i + 20 <= len(raw) - 1
                and masks[panel].isdisjoint(range(i, i + 20))
            ]
        menus = {
            split: [(a, b, sa, sb) for a, b in combinations(panels, 2)
                    for sa, sb in product(starts[a], starts[b])]
            for split, panels in SPLITS.items()
        }
        shoulders = locations((key for menu in menus.values() for key in menu), SHOULDER)
        return cls(starts, unmasked, menus, shoulders)

    def sealed_gaps(self, tract):
        return [pair for pair in group_positions(tract, GAP)
                if self.shoulder_cells.isdisjoint(pair)]

    def positional(self, tracts, sealed=True):
        return census(pair for tract in tracts for pair in
                      (self.sealed_gaps(tract) if sealed else group_positions(tract, GAP)))


def supports(splits):
    return (splits["train"]["count"] > 0 and splits["hold"]["count"] >= 8
            and splits["hold"]["matching"] >= 2)


def register(layout, values):
    """Compute each chart using only the two anonymous shoulder partitions."""
    charts = {}
    for menu in layout.menus.values():
        for tract in menu:
            cells = group_positions(tract, SHOULDER)
            left = [values[a][i] for (a, i), _ in cells]
            right = [values[b][j] for _, (b, j) in cells]
            if sum(n > 1 for n in Counter(left).values()) < 2:
                continue
            if sum(n > 1 for n in Counter(right).values()) < 2:
                continue
            pairs = dict(zip(left, right))
            if len(set(pairs.values())) == len(pairs) and [pairs[x] for x in left] == right:
                charts[tract] = pairs
    return charts


def eligible(layout, charts, labels):
    raw, final = {}, {}
    for split, menu in layout.menus.items():
        raw[split], final[split], used = [], [], set()
        for tract in menu:
            if tract not in charts:
                continue
            chart = charts[tract]
            for left, right in layout.sealed_gaps(tract):
                predicted = chart.get(labels[left[0]][left[1]])
                if predicted is None:
                    continue
                raw[split].append((left, right, predicted))
                if used.isdisjoint((left, right)):
                    final[split].append((left, right, predicted))
                    used.update((left, right))
    return raw, final


def summarize(eligible_sites):
    return {k: census((a, b) for a, b, _ in sites) for k, sites in eligible_sites.items()}


def score(layout, labels, full=False):
    maps = register(layout, labels)
    raw, final = eligible(layout, maps, labels)
    coverage = summarize(final)
    observations = {
        split: [(a, b, p, labels[b[0]][b[1]], edit_rule(p, labels[b[0]][b[1]]))
                for a, b, p in sites]
        for split, sites in final.items()
    }
    counts = Counter(rule for _, _, _, _, rule in observations["train"] if rule is not None)
    rule = min(counts, key=lambda rule: (-counts[rule], rule), default=None)
    hits = [(a, b) for a, b, _, _, change in observations["hold"]
            if rule is not None and rule == change]
    pairs = {(a[0], b[0]) for a, b in hits}
    disjoint = matching(pairs)
    result = len(hits) if supports(coverage) and len(disjoint) >= 2 else 0
    if not full:
        return rule, result
    return {
        "rule": rule, "score": result,
        "charts": [(tract, sorted(chart.items())) for tract, chart in maps.items()],
        "raw": summarize(raw), "support": coverage,
        "observations": observations, "training_counts": sorted(counts.items()),
        "hit_pairs": disjoint, "hits": hits,
    }


def relabel(labels, rng, roles=False):
    moved = {}
    for panel in PANELS:
        if roles:
            order = list(range(3))
            rng.shuffle(order)
            new = {code: label_of([digits(code)[c] for c in order])
                   for code in set(labels[panel].values())}
        else:
            names = [list(range(5)) for _ in range(3)]
            for directions in names:
                rng.shuffle(directions)
            new = {code: label_of([names[c][symbol] for c, symbol in enumerate(digits(code))])
                   for code in set(labels[panel].values())}
        moved[panel] = {i: new[code] for i, code in labels[panel].items()}
    return moved


def test(layout, labels, seed):
    observed = score(layout, labels, full=True)
    rng = random.Random(seed)
    draws = [score(layout, relabel(labels, rng)) for _ in range(DRAWS)]
    numerator = 1 + sum(value >= observed["score"] for _, value in draws)
    return {"observed": observed, "null": {"seed": seed, "draws": DRAWS, "digest": digest(draws),
            "histogram": Counter(value for _, value in draws),
            "numerator": numerator, "denominator": DRAWS + 1},
            "call": observed["score"] > 0 and numerator <= 20}


def run_eye():
    started, tick = stamp(), perf_counter()
    calibration = json.loads((OUT / "plants.json").read_text())
    replay = json.loads((OUT / "plants_replay.json").read_text())
    assert replay["verified"] and replay["plant_receipt_digest"] == digest(calibration)
    rows = read_layout()
    masks = eye_masks(rows)
    layout = Layout.build(rows, masks)
    geometry = {
        "layout": {p: {"body_length": len(rows[p]) - 1, "mask": sorted(masks[p]),
                       "unmasked_starts": layout.unmasked_starts[p], "starts": layout.starts[p],
                       "native_widths": list(Counter(rows[p]).values())} for p in PANELS},
        "menus": layout.menus,
        "all_gap_positional_ceiling": {k: layout.positional(v, sealed=False)
                                       for k, v in layout.menus.items()},
        "sealed_gap_positional_ceiling": {k: layout.positional(v) for k, v in layout.menus.items()},
        "shoulder_cells": len(layout.shoulder_cells),
    }
    shoulders = read_labels(layout.shoulder_cells) if layout.shoulder_cells else {p: {} for p in PANELS}
    charts = register(layout, shoulders)
    candidates = {k: [tract for tract in v if tract in charts] for k, v in layout.menus.items()}
    registration = {
        "registered": candidates,
        "chart_members_by_first_occurrence": [(t, len(c), len(set(c.values()))) for t, c in charts.items()],
        "all_gap_registration_ceiling": {k: layout.positional(v, sealed=False)
                                         for k, v in candidates.items()},
        "sealed_gap_registration_ceiling": {k: layout.positional(v) for k, v in candidates.items()},
    }
    save(OUT / "eye_registration.json", {"geometry": geometry, "registration": registration})
    result = {"calibration_passed": calibration["passed"], "registration_digest": digest(registration),
              "source_gap_identities_admitted": 0, "target_gap_identities_admitted": 0,
              "score": None, "lead": False}
    if supports(registration["sealed_gap_registration_ceiling"]):
        source_gap = {left for tract in charts for left, _ in layout.sealed_gaps(tract)}
        partial = read_labels(layout.shoulder_cells | source_gap)
        raw, final = eligible(layout, charts, partial)
        result["source_gap_identities_admitted"] = len(source_gap)
        result["floor"] = {"raw": summarize(raw), "retained": summarize(final)}
        if supports(result["floor"]["retained"]):
            target_gap = {right for tract in charts for _, right in layout.sealed_gaps(tract)}
            result["target_gap_identities_admitted"] = len(target_gap)
            full = read_labels(layout.shoulder_cells | source_gap | target_gap)
            result["score"] = test(layout, full, 3245000)
            result["lead"] = result["score"]["call"] and calibration["passed"]
    else:
        result["stop"] = "registered positional ceiling"
    result.update(started_utc=started, finished_utc=stamp(), wall_seconds=perf_counter() - tick)
    save(OUT / "eyes.json", result)
    print(json.dumps({"menu": {k: len(v) for k, v in layout.menus.items()},
                      "registered": candidates, "geometry": geometry["all_gap_positional_ceiling"],
                      "ceiling": registration["sealed_gap_registration_ceiling"],
                      "stop": result.get("stop"), "lead": result["lead"]}))


if __name__ == "__main__":
    run_eye()
