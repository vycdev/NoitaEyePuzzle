"""Run the three frozen W280 relaxations on a fresh opening-preserving null."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from itertools import chain
from pathlib import Path
from time import perf_counter

from extensions import measure
from physical import Panel, load_eyes, paint
from run import RESULTS, write_receipt

SEED = 280226015
DRAWS = 199
FROZEN_OPENING = 24
MAX_TRIES = 128


def shuffle_plan(panel):
    orientations = tuple(triangle[0][0] % 2 for triangle in panel.geometry.body)
    plan = []
    start = 0
    for pair in panel.pairs:
        eligible = range(max(0, FROZEN_OPENING - start), len(pair))
        strata = tuple(tuple(index for index in eligible if orientations[start + index] == direction)
                       for direction in (0, 1))
        plan.append(strata)
        start += len(pair)
    return tuple(plan)


def matched_panel(panel, plan, rng):
    for attempt in range(1, MAX_TRIES + 1):
        reordered = [list(pair) for pair in panel.pairs]
        for pair, strata in zip(reordered, plan):
            for stratum in strata:
                values = [pair[index] for index in stratum]
                rng.shuffle(values)
                for index, value in zip(stratum, values):
                    pair[index] = value
        body = tuple(chain.from_iterable(reordered))
        if any(first == second for first, second in zip(body, body[1:])):
            continue
        assert body[:FROZEN_OPENING] == tuple(chain.from_iterable(panel.pairs))[:FROZEN_OPENING]
        for original, shuffled, strata in zip(panel.pairs, reordered, plan):
            for stratum in strata:
                assert Counter(original[index] for index in stratum) == Counter(shuffled[index] for index in stratum)
        pairs = tuple(tuple(pair) for pair in reordered)
        rows = paint(panel.geometry, pairs, panel.frame_digits)
        return Panel(panel.geometry, pairs, rows), attempt
    raise RuntimeError(f"No admissible no-double panel permutation in {MAX_TRIES} draws")


def shuffled_sheets(panels):
    rng = random.Random(SEED)
    plans = tuple(shuffle_plan(panel) for panel in panels)
    for _ in range(DRAWS):
        draw = tuple(matched_panel(panel, plan, rng) for panel, plan in zip(panels, plans))
        yield tuple(panel for panel, _ in draw), tuple(attempt for _, attempt in draw)


def tail_ranks(observed, draws):
    inclusive = (
        sum(metrics[0] <= observed[0] for metrics in draws),
        sum(metrics[1] <= observed[1] for metrics in draws),
        sum(metrics[2] >= observed[2] for metrics in draws),
    )
    tails = [(count + 1) / (len(draws) + 1) for count in inclusive]
    adjusted = [0.0] * len(tails)
    maximum = 0.0
    for rank, index in enumerate(sorted(range(len(tails)), key=tails.__getitem__)):
        maximum = max(maximum, min(1.0, tails[index] * (len(tails) - rank)))
        adjusted[index] = maximum
    return tails, adjusted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    start = perf_counter()
    panels, input_hashes = load_eyes()
    observed = measure(panels, keep_details=True)
    draws = []
    for draw, attempts in shuffled_sheets(panels):
        measured = measure(draw)
        assert observed["informative_rows"] == measured["informative_rows"]
        draws.append({"metrics": measured["metrics"], "attempts": attempts,
                      "edit_a": measured["edit_menus"]["A_seam"][0],
                      "edit_b": measured["edit_menus"]["B_any_cut"][0]})
    tails, adjusted = tail_ranks(observed["metrics"], [draw["metrics"] for draw in draws])
    receipt = {"input_sha256": input_hashes, "seed": SEED, "draw_count": DRAWS, "observed": observed,
               "frozen_opening_trigrams": FROZEN_OPENING, "tries_cap": MAX_TRIES,
               "null_draws": draws, "tails": tails, "holm": adjusted,
               "source_sha256": {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                                 for name in ("extensions.py", "physical.py", "run_extensions.py")}}
    write_receipt("extensions.json", receipt, args.output)
    head = {"metrics": observed["metrics"], "tails": tails, "holm": adjusted,
            "edit_menus": {key: value[:3] for key, value in observed["edit_menus"].items()},
            "repertoire": observed["repertoire"], "single_panel_minimum": observed["single_panel_minimum"],
            "informative_rows": observed["informative_rows"], "seconds": round(perf_counter() - start, 3)}
    print(json.dumps(head, indent=2))


if __name__ == "__main__":
    main()
