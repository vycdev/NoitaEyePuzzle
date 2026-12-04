#!/usr/bin/env python3
"""Certify exact edit counts for three static readings of the same literal."""

import json
import random
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations, product

from margin import (
    LENGTHS, MODES, RAW_START, ROOT, TEXT, alignment, audit_layouts, equivalent_partition,
    plant_values, read_packets, registered_layouts, synthetic_packet,
)
from reflow import ARMS as REFLOW_ARMS, menu, physical_menu

sys.path.insert(0, str(ROOT / "scripts/work/W168"))
from context_score import minimum_assignment, verify_certificate

sys.path.insert(0, str(ROOT / "scripts/work/W288"))
from erasures import assignment_cost

RULES = ("injective", "deterministic with collisions", "fixed glyph reading")
SEED = 302227000
OUTPUT = ROOT / "results/work/W302/substitutions.json"


def bijective_cost(aligned):
    cost_total = 0
    retained = set()
    for bank in sorted({item[0] for item in aligned}):
        rows = [(i, ch, glyph) for i, (direction, ch, glyph) in enumerate(aligned) if direction == bank]
        counts = Counter((ch, glyph) for _, ch, glyph in rows)
        letters = sorted({ch for _, ch, _ in rows})
        observed = {glyph for _, _, glyph in rows}
        fresh = sorted(set(range(83)) - observed)[:len(letters)]
        glyphs = sorted(observed) + fresh
        totals = Counter(ch for _, ch, _ in rows)
        matrix = [[totals[ch] - counts[ch, glyph] for glyph in glyphs] for ch in letters]
        chosen, u, v = minimum_assignment(matrix)
        cost_total += verify_certificate(matrix, chosen, u, v)
        binding = dict(zip(letters, (glyphs[column] for column in chosen)))
        retained.update(i for i, ch, glyph in rows if binding[ch] == glyph)
    assert cost_total == len(aligned) - len(retained)
    return cost_total, retained


def component_cost(replay):
    weighted = Counter(((bank, letter), (bank, glyph)) for bank, letter, glyph in replay)
    degree = Counter(glyph for _, glyph in weighted)
    private = {}
    for (letter, glyph), weight in sorted(weighted.items()):
        if degree[glyph] == 1 and (letter not in private or weight > weighted[letter, private[letter]]):
            private[letter] = glyph
    useful = {
        (letter, glyph) for (letter, glyph), weight in weighted.items()
        if glyph == private.get(letter)
        or (degree[glyph] > 1 and weight > weighted[letter, private.get(letter)])
    }
    useful_pairs = [((bank, letter), (bank, glyph)) for bank, letter, glyph in replay
                    if ((bank, letter), (bank, glyph)) in useful]
    letters = tuple(letter for letter, _ in useful_pairs)
    glyphs = tuple(glyph for _, glyph in useful_pairs)
    return len(replay) - len(useful_pairs) + assignment_cost(letters, glyphs)


def directional_cost(aligned, source_index):
    dest_index = 3 - source_index
    classes = defaultdict(Counter)
    for cell in aligned:
        classes[cell[0], cell[source_index]][cell[dest_index]] += 1
    selected = {source: counts.most_common(1)[0][0] for source, counts in classes.items()}
    kept = {i for i, cell in enumerate(aligned) if selected[cell[0], cell[source_index]] == cell[dest_index]}
    return len(aligned) - len(kept), kept


def check_cost(aligned, replay):
    value, kept = bijective_cost(aligned)
    assert value == component_cost(replay)
    assert equivalent_partition(tuple(cell for i, cell in enumerate(replay) if i in kept))
    costs = [value]
    for source_index in (1, 2):
        value, kept = directional_cost(aligned, source_index)
        minimum_conflicts = {}
        for i, cell in enumerate(replay):
            source = cell[0], cell[source_index]
            dest = cell[3 - source_index]
            # Each source class is complete multipartite across distinct destinations.
            neighbors = sum(other[0] == source[0] and other[source_index] == source[1]
                            and other[3 - source_index] != dest for other in replay)
            minimum_conflicts[source] = min(neighbors, minimum_conflicts.get(source, len(replay)))
            if i in kept:
                assert not any(
                    other[0] == source[0] and other[source_index] == source[1]
                    and other[3 - source_index] != dest for j, other in enumerate(replay) if j in kept
                )
        assert value == sum(minimum_conflicts.values())
        costs.append(value)
    return tuple(costs)


def tiny_exhaustive():
    types = tuple(product(range(2), "AB", range(2)))
    n = 0
    for aligned in product(types, repeat=4):
        observed = check_cost(aligned, aligned)
        minima = []
        for rule in RULES:
            for removed in range(5):
                found = False
                for kept in combinations(aligned, 4 - removed):
                    valid = True
                    for a, b in combinations(kept, 2):
                        if a[0] != b[0]:
                            continue
                        forward = a[1] != b[1] or a[2] == b[2]
                        inverse = a[2] != b[2] or a[1] == b[1]
                        if rule == RULES[0]:
                            valid &= forward and inverse
                        elif rule == RULES[1]:
                            valid &= forward
                        else:
                            valid &= inverse
                    if valid:
                        found = True
                        break
                if found:
                    minima.append(removed)
                    break
        assert tuple(minima) == observed
        n += 1
    return n


def controls():
    widths = (26,) * 5
    main, independent = synthetic_packet([0] * sum(widths), widths)
    layouts = menu(main)
    assert layouts == physical_menu(independent)
    results = []
    for case in range(8):
        arm, mode = REFLOW_ARMS[case // 2], MODES[case % 2]
        cuts = ((6,), (18, 41), (), (14,))[case // 2]
        start = 26 if case < 4 else 45
        layout = next(layout for layout in layouts
                      if (layout.arm, layout.start, layout.cuts) == (arm, start, cuts))
        values, charts, banks, placed = plant_values(layout.positions, widths, mode,
                                                     random.Random(SEED + case))
        by_token = defaultdict(list)
        for pos, char in placed.items():
            by_token[banks[pos], char].append(pos)
        untouched = sorted(set(range(83)) - {glyph for chart in charts for glyph in chart.values()})
        repeated_pos = next(pos for pos in placed if len(by_token[banks[pos], placed[pos]]) > 1)
        singleton = next(pos for pos in placed if len(by_token[banks[pos], placed[pos]]) == 1)
        occupied = min(values[pos] for pos in placed if banks[pos] == banks[singleton]
                       and values[pos] != values[singleton])
        repeated = [indices[0] for _, indices in sorted(by_token.items()) if len(indices) > 1][:3]
        assert len(repeated) == 3
        expected = (((0, 0, 0), ()),
                    ((1, 1, 0), ((repeated_pos, untouched[0]),)),
                    ((1, 0, 1), ((singleton, occupied),)),
                    ((3, 3, 0), tuple(zip(repeated, untouched[:3]))))
        audited = []
        for target, edits in expected:
            changed = values.copy()
            for pos, glyph in edits:
                changed[pos] = glyph
            panel, physical = synthetic_packet(changed, widths)
            main = alignment(panel["plant"], layout.positions, TEXT, mode)
            replay = alignment(physical["plant"], layout.positions, TEXT, mode)
            measured = check_cost(main, replay)
            assert measured == target
            audited.append({"costs": measured, "edited_raw_cells": tuple(pos for pos, _ in edits)})
        results.append({"case": case, "seed": SEED + case, "mode": mode,
                        "placement": layout.summary(), "costs": audited})
    return results


def summarize(geometries, panels, physical, text):
    histograms = {mode: {rule: Counter() for rule in RULES} for mode in MODES}
    minima = {mode: {rule: None for rule in RULES} for mode in MODES}
    best = {mode: {} for mode in MODES}
    for panel, positions, checked_positions in geometries:
        for mode in MODES:
            aligned = alignment(panels[panel], positions, text, mode)
            replay = alignment(physical[panel], checked_positions, text, mode)
            for rule, value in zip(RULES, check_cost(aligned, replay)):
                histograms[mode][rule][value] += 1
                incumbent = minima[mode][rule]
                if incumbent is None or value < incumbent:
                    minima[mode][rule] = value
                    best[mode][rule] = {"panel": panel, "raw_start": positions[0], "positions": positions}
    return {"minimum": minima, "histograms": histograms, "one_minimum_witness_per_rule": best}


def main():
    start = time.monotonic()
    tiny = tiny_exhaustive()
    planted = controls()
    panels, physical = read_packets()
    registered, _ = registered_layouts(panels)
    audit_registered = audit_layouts(physical)
    assert registered == audit_registered
    arm_geometries = defaultdict(list)
    for layout, counterpart in zip(registered, audit_registered):
        arm_geometries["registered " + layout.arm].append(
            (layout.panel, layout.positions(), counterpart.positions()))
    reflow = menu(panels)
    audit_reflow = physical_menu(physical)
    assert reflow == audit_reflow
    for layout, counterpart in zip(reflow, audit_reflow):
        arm_geometries[layout.arm].append((layout.panel, layout.positions, counterpart.positions))
    results = {arm: summarize(positions, panels, physical, TEXT) for arm, positions in arm_geometries.items()}
    training = [
        (panel, tuple(range(i, i + LENGTHS[0])), tuple(range(i, i + LENGTHS[0])))
        for panel, cells in panels.items() for i in range(RAW_START, len(cells) - LENGTHS[0] + 1)
    ]
    results["all uninterrupted A only"] = summarize(training, panels, physical, TEXT[:1])
    receipt = {"tiny_exact": tiny, "controls": planted, "scope": results,
               "elapsed_seconds": time.monotonic() - start}
    OUTPUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({arm: row["minimum"] for arm, row in results.items()}, indent=2))
    print("seconds", receipt["elapsed_seconds"])


if __name__ == "__main__":
    main()
