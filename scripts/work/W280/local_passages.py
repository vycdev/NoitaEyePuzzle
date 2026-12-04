"""Find exact late page-tag passages under a common layout in two panels."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import defaultdict
from itertools import chain, groupby
from pathlib import Path
from time import perf_counter

from extensions import EXTENDED_LAYOUTS, pupil_stream
from fixtures import panel_geometry, plant_panel
from physical import Panel, load_eyes, paint
from run import RESULTS, write_receipt
from run_extensions import FROZEN_OPENING, matched_panel, shuffle_plan

DRAWS = 199
ROW_SEED = 280226020
RELABEL_SEED = 280226021
LATE_START = 3 * FROZEN_OPENING
EMPTY_WINDOW = (0, 0, -1)


def best_runs(tags, starts, seams):
    runs = []
    index = 0
    best = EMPTY_WINDOW
    for _, group in groupby(tags):
        length = len(list(group))
        runs.append((length, starts[index]))
        best = min(best, (-length, starts[index], -1))
        index += length
    for (length, start), (other_length, cut) in zip(runs, runs[1:]):
        if length >= 2 and other_length >= 2 and cut in seams:
            best = min(best, (-length - other_length, start, cut))
    return best


def directed_runs(tags, starts, physical_cuts):
    """Use leftward and rightward equal-run lengths instead of run enumeration."""
    if not tags:
        return EMPTY_WINDOW
    left = [1] * len(tags)
    right = left.copy()
    for i in range(1, len(tags)):
        if tags[i] == tags[i - 1]:
            left[i] = left[i - 1] + 1
    for i in range(len(tags) - 2, -1, -1):
        if tags[i] == tags[i + 1]:
            right[i] = right[i + 1] + 1
    best = min((-length, starts[end + 1 - length], -1) for end, length in enumerate(left))
    for i in physical_cuts:
        if tags[i - 1] != tags[i] and min(left[i - 1], right[i]) >= 2:
            candidate = (-left[i - 1] - right[i], starts[i - left[i - 1]], starts[i])
            best = min(best, candidate)
    return best


def select_in_panel(panel, layouts):
    trigrams = tuple(chain.from_iterable(panel.pairs))
    orders = {layout[0] for layout in layouts}
    streams = {order: pupil_stream(trigrams, order) for order in orders}
    paths = {order: tuple(tri[slot] for tri in panel.geometry.body for slot in order) for order in orders}
    seams = frozenset(panel.geometry.seams)
    result = {}
    for layout in layouts:
        order, (first, last) = layout
        stream = streams[order]
        path = paths[order]
        placements = []
        for phase in range(5):
            starts = tuple(start for start in range(phase, len(stream) - 4, 5) if start >= LATE_START)
            physical_cuts = tuple(i for i, start in enumerate(starts) if i > 0 and
                                  path[start - 1][0] // 2 != path[start][0] // 2)
            assert tuple(starts[i] for i in physical_cuts) == tuple(start for start in starts[1:] if start in seams)
            numeric = tuple((stream[start + first], stream[start + last]) for start in starts)
            physical = []
            for start in starts:
                row_a, col_a = path[start + first]
                row_b, col_b = path[start + last]
                physical.append((panel.rows[row_a][col_a], panel.rows[row_b][col_b]))
            assert tuple(physical) == numeric
            measured = best_runs(numeric, starts, seams)
            assert measured == directed_runs(physical, starts, physical_cuts)
            placements.append((measured[0], phase, measured[1], measured[2]))
        result[layout] = min(placements)
    return result


def full_selector(panels, keep_details=False):
    ranked_panels = tuple(select_in_panel(panel, EXTENDED_LAYOUTS) for panel in panels)
    all_layouts = []
    for layout in EXTENDED_LAYOUTS:
        ranking = sorted((panel[layout][0], index) for index, panel in enumerate(ranked_panels))
        second = -ranking[1][0]
        all_layouts.append((second, layout, tuple(panel[layout] for panel in ranked_panels)))
    best = min(all_layouts, key=lambda row: (-row[0], row[1]))
    return best, all_layouts if keep_details else None


def relabeling_strata(panels):
    bodies = tuple(tuple(chain.from_iterable(panel.pairs)) for panel in panels)
    fixed = {trigram for body in bodies for trigram in body[:FROZEN_OPENING]}
    used = {trigram for body in bodies for trigram in body}
    strata = defaultdict(list)
    for trigram in sorted(used - fixed):
        strata[tuple(sorted(trigram))].append(trigram)
    return used, fixed, tuple(tuple(types) for types in strata.values() if len(types) >= 2)


def relabel_panels(panels, used, fixed, strata, rng):
    chart = {trigram: trigram for trigram in used}
    for types in strata:
        renamed = list(types)
        rng.shuffle(renamed)
        chart.update(zip(types, renamed))
    assert set(chart.values()) == used and all(chart[trigram] == trigram for trigram in fixed)
    assert all(sorted(trigram) == sorted(original) for original, trigram in chart.items())
    outputs = []
    for panel in panels:
        pairs = tuple(tuple(chart[trigram] for trigram in pair) for pair in panel.pairs)
        rows = paint(panel.geometry, pairs, panel.frame_digits)
        outputs.append(Panel(panel.geometry, pairs, rows))
    return tuple(outputs), sum(before != after for before, after in chart.items())


def qualify():
    rng = random.Random(280226022)
    geometry = panel_geometry((25, 26, 26, 26, 26, 26, 22))
    cases = []
    for phase in range(5):
        layout = EXTENDED_LAYOUTS[(phase * 13 + 4) % len(EXTENDED_LAYOUTS)]
        order, slots = layout
        inverse = tuple(order.index(slot) for slot in range(3))
        seam = next(seam for seam in geometry.seams if seam >= 100 and seam % 5 == phase)
        truth_cut = (seam - phase) // 5
        clean, mutated = [], []
        for changed in (False, True):
            raw = [rng.randrange(5) for _ in range(3 * sum(geometry.pair_sizes))]
            start = truth_cut - 5 if changed else (LATE_START - phase + 4) // 5 + 2
            for group in range(start, start + 10):
                page = (1, 2) if not changed or group < truth_cut else (3, 4)
                for position, digit in zip(slots, page):
                    raw[phase + group * 5 + position] = digit
            altered = raw.copy()
            for group in (start + 3, start + 7):
                position = phase + 5 * group + slots[0]
                altered[position] = (altered[position] + 1) % 5
            variants = []
            for source in (raw, altered):
                canonical = tuple(source[index + slot] for index in range(0, len(source), 3) for slot in inverse)
                variants.append(plant_panel(geometry, False, canonical))
            clean.append(variants[0])
            mutated.append(variants[1])
        positive, _ = full_selector(clean)
        negative, _ = full_selector(mutated)
        assert positive[0] >= 10 and negative[0] < 8
        cases.append((phase, positive[0], negative[0]))
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qualification-only", action="store_true")
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    start = perf_counter()
    controls = qualify()
    print(json.dumps({"qualification": controls}), flush=True)
    if args.qualification_only:
        return

    panels, input_hashes = load_eyes()
    observed, layouts = full_selector(panels, keep_details=True)
    plans = tuple(shuffle_plan(panel) for panel in panels)
    used, fixed, strata = relabeling_strata(panels)
    rng_row = random.Random(ROW_SEED)
    rng_label = random.Random(RELABEL_SEED)
    row_draws, relabel_draws = [], []
    for index in range(1, DRAWS + 1):
        row_shuffled = tuple(matched_panel(panel, plan, rng_row) for panel, plan in zip(panels, plans))
        relabeled, moved = relabel_panels(panels, used, fixed, strata, rng_label)
        row_score, _ = full_selector(tuple(panel for panel, _ in row_shuffled))
        label_score, _ = full_selector(relabeled)
        row_draws.append((row_score[0], tuple(attempt for _, attempt in row_shuffled)))
        relabel_draws.append((label_score[0], moved))
        if index % 50 == 0:
            print(f"Replayed {index * 2} local-passage null sheets in {perf_counter() - start:.1f}s", flush=True)
    ranks = tuple(1 + sum(score >= observed[0] for score, _ in draws) for draws in (row_draws, relabel_draws))
    tails = tuple(rank / (DRAWS + 1) for rank in ranks)
    receipt = {"input_sha256": input_hashes, "qualification": controls, "observed": observed, "layouts": layouts,
               "inclusive_tails": tails, "inclusive_rank_numerators": ranks, "row_seed": ROW_SEED,
               "relabel_seed": RELABEL_SEED, "row_draws": row_draws, "relabel_draws": relabel_draws,
               "fixed_labels": len(fixed), "mobile_labels": sum(map(len, strata)), "mobile_buckets": len(strata),
               "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    write_receipt("local_passages.json", receipt, args.output)
    print(json.dumps({"observed": observed, "inclusive_tails": tails, "fixed_labels": len(fixed),
                      "mobile_labels": sum(map(len, strata)), "mobile_buckets": len(strata),
                      "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
