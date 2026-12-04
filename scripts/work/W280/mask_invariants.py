"""Check repeated page tags through shared per-group direction bijections."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from itertools import chain, groupby, permutations, product
from pathlib import Path
from time import perf_counter

from extensions import EXTENDED_LAYOUTS, pupil_stream
from fixtures import panel_geometry, plant_panel
from physical import load_eyes
from run import RESULTS, write_receipt
from run_extensions import matched_panel, shuffle_plan

SEED = 280226018
DRAWS = 199
TAGS = tuple(product(range(5), repeat=2))
ARMS = ("bijective", "additive", "geometric")
MASKS = {
    "bijective": tuple(permutations(range(5))),
    "additive": tuple(tuple((digit + shift) % 5 for digit in range(5)) for shift in range(5)),
    "geometric": tuple(tuple(0 if digit == 0 else 1 + (rotation + sign * (digit - 1)) % 4 for digit in range(5))
                       for sign in (-1, 1) for rotation in range(4)),
}


def signature(tag, arm):
    first, second = tag
    if arm == "bijective":
        return int(first != second)
    if arm == "additive":
        return (second - first) % 5
    if first == 0:
        return 0 if second == 0 else 1
    if second == 0:
        return 2
    distance = (second - first) % 4
    return 3 + min(distance, 4 - distance)


LABELS = {arm: tuple(signature(tag, arm) for tag in TAGS) for arm in ARMS}
ORACLES = {arm: tuple(min(perm[a] * 5 + perm[b] for perm in masks) for a, b in TAGS)
           for arm, masks in MASKS.items()}


def can_change(values, legal):
    if not values:
        return False, False
    first = values[0]
    point = next((index for index, value in enumerate(values) if value != first), None)
    if point is None:
        return True, True
    correct = 2 <= point <= len(values) - 2 and all(value == values[point] for value in values[point:])
    return correct and point in legal, correct


def run_oracle(values, legal):
    runs = tuple(len(list(run)) for _, run in groupby(values))
    if len(runs) == 1:
        return True, True
    if len(runs) == 2 and min(runs) >= 2:
        return runs[0] in legal, True
    return False, False


def measure_panel(panel, layouts=EXTENDED_LAYOUTS):
    trigrams = tuple(chain.from_iterable(panel.pairs))
    rows = panel.rows
    seam_positions = frozenset(panel.geometry.seams)
    orders = {layout[0] for layout in layouts}
    streams = {order: pupil_stream(trigrams, order) for order in orders}
    paths = {order: tuple(cells[slot] for cells in panel.geometry.body for slot in order) for order in orders}
    result = {}
    for layout in layouts:
        order, (first, last) = layout
        stream = streams[order]
        coord_path = paths[order]
        conditions = []
        for phase in range(5):
            starts = tuple(range(phase, len(stream) - 4, 5))
            legal = {index for index, start in enumerate(starts)
                     if 2 <= index <= len(starts) - 2 and start in seam_positions}
            physical_cuts = {index for index, start in enumerate(starts)
                             if 2 <= index <= len(starts) - 2 and
                             coord_path[start - 1][0] // 2 != coord_path[start][0] // 2}
            assert legal == physical_cuts
            numeric_tags = tuple(5 * stream[start + first] + stream[start + last] for start in starts)
            physical_tags = []
            for start in starts:
                a, b = coord_path[start + first]
                c, d = coord_path[start + last]
                physical_tags.append(5 * rows[a][b] + rows[c][d])
            assert numeric_tags == tuple(physical_tags)
            choices = {}
            for arm in ARMS:
                values = tuple(LABELS[arm][tag] for tag in numeric_tags)
                orbit_ids = tuple(ORACLES[arm][tag] for tag in physical_tags)
                expected = run_oracle(orbit_ids, physical_cuts)
                assert can_change(values, legal) == expected
                choices[arm] = expected
            conditions.append(choices)
        result[layout] = conditions
    return result


def measure(panels, keep_details=False):
    scores = tuple(measure_panel(panel) for panel in panels)
    summary = []
    for layout in EXTENDED_LAYOUTS:
        counts = {arm: tuple(tuple(sum(phase[arm][index] for phase in panel[layout]) for index in range(2))
                             for panel in scores) for arm in ARMS}
        summary.append({"layout": layout, "counts": counts})
    maxima = {arm: tuple(max(sum(count[index] > 0 for count in layout["counts"][arm]) for layout in summary)
                         for index in range(2)) for arm in ARMS}
    return maxima, summary if keep_details else None


def qualify():
    for arm in ARMS:
        for first in range(25):
            for second in range(25):
                assert (LABELS[arm][first] == LABELS[arm][second]) == (ORACLES[arm][first] == ORACLES[arm][second])

    geometry = panel_geometry((25, 26, 26, 26, 26, 21))
    rng = random.Random(280226019)
    activated = 0
    for phase in range(5):
        count = (3 * sum(geometry.pair_sizes) - phase) // 5
        cut = next((seam - phase) // 5 for seam in geometry.seams if seam % 5 == phase)
        for arm in ARMS:
            layout = EXTENDED_LAYOUTS[(phase * 11 + len(MASKS[arm])) % len(EXTENDED_LAYOUTS)]
            order, slots = layout
            inverse = tuple(order.index(slot) for slot in range(3))
            switch_pages = ((1, 2), (3, 3))
            same_orbit_pages = ((1, 2), (2, 3))
            cases = (
                ((1, 2),) * count,
                (switch_pages[0],) * cut + (switch_pages[1],) * (count - cut),
                (same_orbit_pages[0],) * cut + (same_orbit_pages[1],) * (count - cut),
                ((1, 2),) * (cut // 2) + ((3, 3),) * (cut - cut // 2) + ((1, 2),) * (count - cut),
            )
            for index, pages in enumerate(cases):
                pixels = [rng.randrange(5) for _ in range(3 * sum(geometry.pair_sizes))]
                seen = set()
                for group, page in enumerate(pages):
                    mask = MASKS[arm][(group + phase) % len(MASKS[arm])]
                    substituted = tuple(mask[value] for value in page)
                    seen.add(substituted)
                    for site, digit in zip(slots, substituted):
                        pixels[phase + group * 5 + site] = digit
                canonical = tuple(pixels[index + slot] for index in range(0, len(pixels), 3) for slot in inverse)
                panel = plant_panel(geometry, False, canonical)
                assert len(seen) > 1
                expected = (index != 3, index != 3)
                measured = measure_panel(panel, (layout,))[layout][phase][arm]
                assert measured == expected
                if index == 2:
                    assert signature(same_orbit_pages[0], arm) == signature(same_orbit_pages[1], arm)
                activated += 1
    return {"orbit_partition_checks": len(ARMS) * 25 ** 2, "planted_panels": activated,
            "orbit_counts": {arm: len(set(LABELS[arm])) for arm in ARMS}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qualification-only", action="store_true")
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    start = perf_counter()
    calibration = qualify()
    print(json.dumps(calibration), flush=True)
    if args.qualification_only:
        return

    panels, input_hashes = load_eyes()
    eye, layouts = measure(panels, keep_details=True)
    plans = tuple(shuffle_plan(panel) for panel in panels)
    rng = random.Random(SEED)
    samples = []
    for index in range(1, DRAWS + 1):
        packet = tuple(matched_panel(panel, plan, rng) for panel, plan in zip(panels, plans))
        score, _ = measure(tuple(panel for panel, _ in packet))
        samples.append({"scores": score, "attempts": tuple(attempt for _, attempt in packet)})
        if index % 50 == 0:
            print(f"Replayed {index} masked null sheets in {perf_counter() - start:.1f}s", flush=True)
    extreme = sum(draw["scores"]["bijective"][1] >= eye["bijective"][1] for draw in samples)
    tail = (1 + extreme) / (1 + len(samples))
    receipt = {"input_sha256": input_hashes, "seed": SEED, "qualification": calibration, "eye_scores": eye,
               "inclusive_tail": tail, "eye_layouts": layouts, "null_draws": samples,
               "phase_settings_replayed": (1 + len(samples)) * len(panels) * len(EXTENDED_LAYOUTS) * 5,
               "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    write_receipt("masked_tags.json", receipt, args.output)
    print(json.dumps({"eye_scores": eye, "inclusive_tail": tail, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
