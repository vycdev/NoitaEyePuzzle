"""Run the frozen W280 exact screen and its paired qualification first."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from time import perf_counter

from fixtures import qualify
from physical import LAYOUTS, PANEL_LABELS, ROOT, Panel, load_eyes, paint
from selector import assess_sheet, digits_text, layout_name, payload_and_reencode

NULL_SEED = 280226014
DRAWS = 199
RESULTS = ROOT / "results/work/W280"
SOURCE_FILES = ("fixtures.py", "physical.py", "run.py", "selector.py")


def write_receipt(filename, result, destination=RESULTS):
    (destination / filename).write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")


def shuffle_panel(panel, rng):
    shuffled = []
    for pair in panel.pairs:
        order = list(pair)
        rng.shuffle(order)
        assert Counter(order) == Counter(pair)
        shuffled.append(tuple(order))
    pairs = tuple(shuffled)
    return Panel(panel.geometry, pairs, paint(panel.geometry, pairs, panel.frame_digits))


def run_eyes():
    panels, input_hashes = load_eyes()
    score, layouts, scan, diagnostics = assess_sheet(panels, keep_details=True)
    survivors = []
    for layout in LAYOUTS:
        if not layouts[layout_name(layout)]["policies_either"]:
            continue
        for label, panel, placements in zip(PANEL_LABELS, panels, scan):
            for placed in placements[layout]:
                if placed.compatible:
                    payload = payload_and_reencode(panel, layout, placed)
                    survivors.append({"panel": label, "layout": layout_name(layout), "phase": placed.phase,
                                      "change_after_groups": placed.changes,
                                      "payload": [digits_text(triple) for triple in payload]})

    rng = random.Random(NULL_SEED)
    draw_scores, draw_layouts = [], []
    for _ in range(DRAWS):
        shuffled = tuple(shuffle_panel(panel, rng) for panel in panels)
        null_score, summaries, _, _ = assess_sheet(shuffled)
        draw_scores.append(null_score)
        draw_layouts.append(summaries)
    inclusive_tail = (1 + sum(null >= score for null in draw_scores)) / (DRAWS + 1)
    receipt = {
        "input_sha256": input_hashes,
        "script_sha256": {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                          for name in SOURCE_FILES},
        "body_trigrams": {label: len(panel.geometry.body) for label, panel in zip(PANEL_LABELS, panels)},
        "discarded_frame_digits": {label: panel.frame_digits for label, panel in zip(PANEL_LABELS, panels)},
        "physical_row_pair_seams_pupils": {label: panel.geometry.seams for label, panel in zip(PANEL_LABELS, panels)},
        "eye_score": score, "eye_layouts": layouts, "eye_diagnostics": dict(zip(PANEL_LABELS, diagnostics)),
        "verified_payload_candidates": survivors, "draws": DRAWS, "seed": NULL_SEED,
        "null_scores": draw_scores, "null_layouts": draw_layouts, "inclusive_tail": inclusive_tail,
        "panel_layout_phases_replayed": (1 + DRAWS) * len(panels) * len(LAYOUTS) * 5,
    }
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qualification-only", action="store_true")
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    start = perf_counter()
    qualification = qualify()
    write_receipt("qualification.json", qualification, args.output)
    print(f"Qualification: {qualification['clean_placements_replayed']} clean and "
          f"{qualification['shifted_panels_without_any_fit']} shifted placements, "
          f"plus seven boundary cases × four layouts, {perf_counter() - start:.3f}s", flush=True)
    if args.qualification_only:
        return
    start = perf_counter()
    result = run_eyes()
    write_receipt("exact.json", result, args.output)
    print(json.dumps({"eye_score": result["eye_score"], "eye_layouts": result["eye_layouts"],
                      "null_scores": dict(Counter(result["null_scores"])),
                      "inclusive_tail": result["inclusive_tail"],
                      "seconds": round(perf_counter() - start, 3)}, indent=2))


if __name__ == "__main__":
    main()
