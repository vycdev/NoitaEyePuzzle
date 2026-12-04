#!/usr/bin/env python3
"""Certify whether the repeated six-distinct-letter core can share one chart."""

import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations

from margin import (
    MODES, RAW_START, ROOT, equivalent_partition, read_packets, registered_layouts,
    synthetic_packet,
)

WORD = "FACTUM"
GAPS = (0, 1, 2, 3, 4, 5)
SEED = 302226900
OUTPUT = ROOT / "results/work/W302/marker.json"


@dataclass(frozen=True)
class Occurrence:
    start: int
    gap: int
    positions: tuple
    glyphs: tuple
    directions: tuple

    def coordinates(self):
        return self.start, self.gap


def positions(start, gap):
    return tuple(start + i + int(bool(gap) and i >= gap) for i in range(len(WORD)))


def windows(cells):
    result = []
    for gap in GAPS:
        width = len(WORD) + bool(gap)
        for start in range(RAW_START, len(cells) - width + 1):
            coords = positions(start, gap)
            picked = tuple(cells[pos] for pos in coords)
            result.append(Occurrence(start, gap, coords, tuple(cell.glyph for cell in picked),
                                     tuple(cell.direction for cell in picked)))
    return sorted(result, key=Occurrence.coordinates)


def indexed_matches(panels):
    matches = {mode: set() for mode in MODES}
    for panel, cells in panels.items():
        by_mode = {mode: defaultdict(list) for mode in MODES}
        for window in windows(cells):
            if len(set(window.glyphs)) == 6:
                by_mode["shared"][window.glyphs].append(window)
            split_signature = tuple(zip(window.directions, window.glyphs))
            if len(set(split_signature)) == 6:
                by_mode["split"][split_signature].append(window)
        for mode, groups in by_mode.items():
            for repeated_group in groups.values():
                for earlier, later in combinations(repeated_group, 2):
                    if earlier.positions[-1] < later.start:
                        matches[mode].add((panel, earlier.coordinates(), later.coordinates()))
    return matches


def physical_windows(cells):
    """Enumerate intervals and explicitly remove one interior cell, if needed."""
    result = []
    for start in range(RAW_START, len(cells)):
        for end in (start + 6, start + 7):
            if end > len(cells):
                continue
            omissions = (None,) if end - start == 6 else range(start + 1, end - 1)
            for omission in omissions:
                indices = tuple(i for i in range(start, end) if i != omission)
                values = tuple(cells[i].glyph for i in indices)
                track = tuple(cells[i].direction for i in indices)
                result.append((start, end, omission - start if omission else 0, values, track,
                               len(set(values)) == 6, len(set(zip(track, values))) == 6))
    return result


def direct_pair_scan(panels):
    matches = {mode: set() for mode in MODES}
    histograms = {mode: {n: Counter() for n in range(3)} for mode in MODES}
    scope = Counter()
    registered_distance = {mode: {18: Counter(), 30: Counter()} for mode in MODES}
    for panel, cells in panels.items():
        occurrences = physical_windows(cells)
        scope["occurrences"] += len(occurrences)
        scope["plain_occurrences"] += sum(row[2] == 0 for row in occurrences)
        for first, second in combinations(occurrences, 2):
            start_a, end_a, gap_a, labels_a, dir_a, shared_a, split_a = first
            start_b, _, gap_b, labels_b, dir_b, shared_b, split_b = second
            if end_a > start_b:
                continue
            same_track = dir_a == dir_b
            shared_eligible = shared_a and shared_b
            split_eligible = split_a and split_b and same_track
            number_gapped = int(bool(gap_a)) + int(bool(gap_b))
            scope["disjoint_pairs"] += 1
            if split_a and split_b and not same_track:
                scope["locally_legal_split_but_direction_mismatched"] += 1
            if not (shared_eligible or split_eligible):
                continue
            agree = sum(a == b for a, b in zip(labels_a, labels_b))
            for mode, eligible in (("shared", shared_eligible), ("split", split_eligible)):
                if not eligible:
                    continue
                histograms[mode][number_gapped][agree] += 1
                if agree == 6:
                    matches[mode].add((panel, (start_a, gap_a), (start_b, gap_b)))
                if not number_gapped and start_b - start_a in registered_distance[mode]:
                    registered_distance[mode][start_b - start_a][agree] += 1
    return matches, histograms, registered_distance, scope


def actual_registered_pairs(panels, physical):
    layouts, _ = registered_layouts(panels)
    rows = []
    for layout in layouts:
        start_a, start_b = layout.starts[0], layout.starts[1] + 4
        cells = physical[layout.panel]
        pairs = tuple(zip(cells[start_a:start_a + 6], cells[start_b:start_b + 6]))
        rows.append({"panel": layout.panel, "arm": layout.arm, "starts": (start_a, start_b),
                     "direction_matches": sum(a.direction == b.direction for a, b in pairs),
                     "glyph_matches": sum(a.glyph == b.glyph for a, b in pairs)})
    return rows


def fill_marker_packet(rng, starts, gap, left, right, forbidden=()):
    width = 26 * 5
    marked = dict(zip(positions(starts[0], gap) + positions(starts[1], gap), left + right))
    pool = sorted(set(range(83)) - set(left) - set(right) - set(forbidden))
    values = []
    for pos in range(width):
        if pos in marked:
            values.append(marked[pos])
        else:
            values.append(rng.choice([item for item in pool if not values or item != values[-1]]))
    assert all(a != b for a, b in zip(values, values[1:]))
    return values


def controls():
    receipts = []
    for case in range(4):
        mode = MODES[case // 2]
        gap = 3 if case % 2 else 0
        rng = random.Random(SEED + case)
        glyphs = rng.sample(range(83), 7)
        word = glyphs[:6]
        if mode == "split" and gap:
            word[4] = word[0]
        values = fill_marker_packet(rng, (26, 52), gap, word, word, forbidden=(glyphs[6],))
        wrong = values.copy()
        wrong[positions(52, gap)[-1]] = glyphs[6]
        intended = ("plant", (26, gap), (52, gap))
        control = {"seed": SEED + case, "mode": mode, "gap": gap}
        for label, sequence in (("positive", values), ("negative", wrong)):
            assert all(a != b for a, b in zip(sequence, sequence[1:]))
            packet, physical = synthetic_packet(sequence, (26,) * 5)
            index = indexed_matches(packet)
            direct, _, _, _ = direct_pair_scan(physical)
            assert index == direct
            assert (intended in index[mode]) == (label == "positive")
            if mode == "split" and gap:
                assert intended not in index["shared"]
            control[label] = {chart: len(found) for chart, found in index.items()}
        receipts.append(control)

    rng = random.Random(SEED + 4)
    left_and_right = rng.sample(range(83), 12)
    values = fill_marker_packet(rng, (26, 53), 0, left_and_right[:6], left_and_right[6:])
    packet, physical = synthetic_packet(values, (26,) * 5)
    picked = [physical["plant"][index] for start in (26, 53) for index in positions(start, 0)]
    assert equivalent_partition(tuple((cell.direction, char, cell.glyph)
                                      for char, cell in zip(WORD * 2, picked)))
    assert not equivalent_partition(tuple((0, char, cell.glyph) for char, cell in zip(WORD * 2, picked)))
    assert ("plant", (26, 0), (53, 0)) not in indexed_matches(packet)["split"]
    return receipts, {"starts": (26, 53), "directions": tuple(cell.direction for cell in picked),
                      "glyphs": tuple(cell.glyph for cell in picked)}


def main():
    start = time.monotonic()
    planted, phase_witness = controls()
    panels, physical = read_packets()
    indexed = indexed_matches(panels)
    direct, histograms, distances, scope = direct_pair_scan(physical)
    assert indexed == direct
    receipt = {"menu": scope, "exact_matches": {mode: sorted(rows) for mode, rows in indexed.items()},
               "histograms_by_gapped_word_count": histograms, "contiguous_distances": distances,
               "registered": actual_registered_pairs(panels, physical), "controls": planted,
               "opposite_phase_control": phase_witness, "elapsed_seconds": time.monotonic() - start}
    OUTPUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items()
                      if key not in ("registered", "controls", "opposite_phase_control")}, indent=2))


if __name__ == "__main__":
    main()
