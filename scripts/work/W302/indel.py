#!/usr/bin/env python3
"""Check all single letter omissions and surplus glyphs under the registered cuts."""

import json
import random
import time
from collections import Counter
from dataclasses import dataclass
from itertools import accumulate, groupby

from margin import (
    ARMS, LENGTHS, MODES, NULL_DRAWS, RAW_START, ROOT, TEXT, audit_alignment, inspect,
    plant_values, read_packets, synthetic_packet,
)
from reflow import NULL_SEED, conditional_draw

TOTAL = sum(LENGTHS)
CUTS = {"continued": (14,), "three-line": (14, 33), "contiguous": ()}
EDITS = tuple(("missing", index) for index in range(TOTAL)) + tuple(
    ("extra", index) for index in range(1, TOTAL))
CONTROL_SETTINGS = (
    ("three-line", "shared", 26, "missing", 39),
    ("three-line", "split", 26, "missing", 59),
    ("continued", "shared", 26, "extra", 5),
    ("continued", "split", 26, "missing", 3),
    ("contiguous", "shared", 45, "extra", 25),
    ("contiguous", "split", 45, "extra", 58),
    ("three-line", "split", 26, "missing", 33),
    ("continued", "split", 26, "extra", 14),
)
SEED = 302227100
OUTPUT = ROOT / "results/work/W302/indel.json"


@dataclass(frozen=True)
class Placement:
    panel: str
    arm: str
    start: int
    operation: str
    index: int
    positions: tuple

    def summary(self):
        return {"panel": self.panel, "arm": self.arm, "raw_start": self.start,
                "edit": self.operation, "literal_index": self.index}


def shifted_positions(starts, row_ends, count, arm, edit, index):
    endpoints = (0,) + CUTS[arm] + (TOTAL,)
    if len(starts) < len(endpoints) - 1:
        return ()
    positions = []
    for segment, (first, last) in enumerate(zip(endpoints, endpoints[1:])):
        start = starts[segment]
        has_missing = edit == "missing" and first <= index < last
        has_extra = edit == "extra" and first < index <= last
        span_size = last - first - has_missing + has_extra
        limit = row_ends[segment] if arm == "three-line" or segment < len(endpoints) - 2 else count
        if start + span_size > limit:
            return ()
        for source_index in range(first, last):
            if has_missing and source_index == index:
                positions.append(None)
            else:
                displacement = (has_extra and source_index >= index) - (has_missing and source_index > index)
                positions.append(start + source_index - first + displacement)
    return tuple(positions)


def menu(panels):
    rows = []
    for panel, cells in panels.items():
        widths = tuple(sum(1 for _ in row) for _, row in groupby(cells, lambda cell: cell.pair))
        stops = tuple(accumulate(widths))
        starts = (0,) + stops[:-1]
        # At least 59 glyphs, plus any unconsumed row tails, are necessary.
        for start in range(RAW_START, len(cells) - TOTAL + 2):
            for arm in ARMS:
                if arm == "contiguous":
                    segment_starts, segment_ends = (start,), (len(cells),)
                else:
                    if start not in starts:
                        continue
                    row = starts.index(start)
                    segment_starts, segment_ends = starts[row:row + 3], stops[row:row + 3]
                for operation, index in EDITS:
                    positions = shifted_positions(segment_starts, segment_ends, len(cells), arm, operation, index)
                    if positions:
                        rows.append(Placement(panel, arm, start, operation, index, positions))
    return rows


def physical_walk(cells, arm, start, operation, edit_index):
    row = cells[start].pair
    pos = start
    positions = []
    for i in range(TOTAL):
        if operation == "extra" and i == edit_index:
            is_bounded = arm == "three-line" or (arm == "continued" and i <= 14)
            if pos == len(cells) or (is_bounded and cells[pos].pair != row):
                return ()
            pos += 1
        if i in CUTS[arm]:
            row += 1
            while pos < len(cells) and cells[pos].pair < row:
                pos += 1
            if pos == len(cells) or cells[pos].pair != row:
                return ()
        if operation == "missing" and i == edit_index:
            positions.append(None)
            continue
        if pos == len(cells):
            return ()
        if (arm == "three-line" or (arm == "continued" and i < 14)) and cells[pos].pair != row:
            return ()
        positions.append(pos)
        pos += 1
    return tuple(positions)


def audit_menu(panels):
    result = []
    for panel, cells in panels.items():
        for start in range(RAW_START, len(cells)):
            for arm in ARMS:
                if arm != "contiguous" and cells[start - 1].pair == cells[start].pair:
                    continue
                for operation, index in EDITS:
                    positions = physical_walk(cells, arm, start, operation, index)
                    if positions:
                        result.append(Placement(panel, arm, start, operation, index, positions))
    return result


def score(panels, physical, layouts, audited, text):
    stages = Counter()
    qualify = {arm: set() for arm in ARMS}
    exact = []
    for row, replay in zip(layouts, audited):
        first = panels[row.panel]
        second = physical[replay.panel]
        addresses = [(i, pos) for i, pos in enumerate(row.positions) if pos is not None]
        ordinals = tuple(i for i, _ in addresses)
        indexed_text = "".join(text)
        for mode in MODES:
            aligned = tuple((first[pos].direction if mode == "split" else 0,
                             indexed_text[i], first[pos].glyph) for i, pos in addresses)
            result = inspect(aligned, ordinals)
            physical_read = tuple((second[pos].direction if mode == "split" else 0,
                                   indexed_text[i], second[pos].glyph)
                                  for i, pos in enumerate(replay.positions) if pos is not None)
            audit_alignment(physical_read, result, ordinals)
            stages[row.arm, row.operation, mode, result["stage"]] += 1
            if result["stage"] in ("qualified", "below_floor"):
                exact.append({**row.summary(), "mode": mode, "text": "".join(cell[1] for cell in physical_read),
                              "glyphs": tuple(cell[2] for cell in physical_read), **result})
            if result["stage"] == "qualified":
                qualify[row.arm].add((row.panel, row.positions))
    return {arm: len(found) for arm, found in qualify.items()}, stages, exact


def controls():
    widths = (26,) * 5
    main, independent = synthetic_packet([0] * sum(widths), widths)
    layouts, audited = menu(main), audit_menu(independent)
    assert layouts == audited
    results = []
    for case, (arm, mode, start, edit, index) in enumerate(CONTROL_SETTINGS):
        intended = next(row for row in layouts
                        if (row.arm, row.start, row.operation, row.index) == (arm, start, edit, index))
        retained = [(i, pos) for i, pos in enumerate(intended.positions) if pos is not None]
        source = "".join(TEXT)
        rng = random.Random(SEED + case)
        values, charts, banks, placed = plant_values(tuple(pos for _, pos in retained), widths, mode, rng,
                                                     "".join(source[i] for i, _ in retained))
        train = {(banks[pos], placed[pos]) for i, pos in retained if i < LENGTHS[0]}
        changed_pos = next(pos for i, pos in retained if i >= sum(LENGTHS[:2])
                           and (banks[pos], placed[pos]) in train)
        excluded = {glyph for chart in charts for glyph in chart.values()}
        excluded.update(values[changed_pos - 1:changed_pos + 2])
        wrong = values.copy()
        wrong[changed_pos] = min(set(range(83)) - excluded)
        result = {"seed": SEED + case, "layout": intended.summary(), "mode": mode,
                  "changed_raw_cell": changed_pos}
        # Only the intended layout needs a fresh full physical construction in
        # each control. Score the remaining legal positions as an off-target check.
        for variant, packet in (("positive", values), ("wrong_tail", wrong)):
            panels, physical = synthetic_packet(packet, widths)
            counts, _, exact = score(panels, physical, layouts, audited, TEXT)
            intended_rows = [row for row in exact if row["stage"] == "qualified" and row["mode"] == mode
                             and all(row[k] == v for k, v in intended.summary().items())]
            assert bool(intended_rows) == (variant == "positive")
            result[variant] = {"qualified": counts, "exact": len(exact), "intended": intended_rows}
        results.append(result)
    return results


def main():
    start = time.monotonic()
    planted = controls()
    panels, physical = read_packets()
    layouts, audited = menu(panels), audit_menu(physical)
    assert layouts == audited
    qualified, stages, exact = score(panels, physical, layouts, audited, TEXT)
    null = []
    if any(qualified.values()):
        rng = random.Random(NULL_SEED)
        for _ in range(NULL_DRAWS):
            shuffled, _ = conditional_draw(rng)
            null.append(score(panels, physical, layouts, audited, shuffled)[0])
    layout_counts = Counter((row.arm, row.operation) for row in layouts)
    anchored_contiguous = Counter(row.operation for row in layouts if row.arm == "contiguous"
                                  and physical[row.panel][row.start - 1].pair != physical[row.panel][row.start].pair)
    receipt = {"layouts": {" / ".join(str(item) for item in key): value for key, value in layout_counts.items()},
               "registered_contiguous_layouts": anchored_contiguous,
               "stages": {" / ".join(key): value for key, value in stages.items()}, "qualified": qualified,
               "exact": exact, "null_counts": null, "controls": planted,
               "elapsed_seconds": time.monotonic() - start}
    if null:
        receipt["tail"] = (1 + sum(max(row.values()) >= max(qualified.values()) for row in null), len(null) + 1)
    OUTPUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items()
                      if key not in ("controls", "null_counts")}, indent=2))


if __name__ == "__main__":
    main()
