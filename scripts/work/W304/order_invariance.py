"""Measure the part of each literal decode that can depend on title order."""

import itertools
import json
import time
from collections import Counter

from work.W304 import palette_bound as bound, replay, trial

RESULT = trial.ROOT / "results/work/W304/order_invariance.json"


def build_options(alphabet, rings):
    indices = [{char: i for i, char in enumerate(ring)} for ring in rings]
    return [
        [
            {ring[(rank[char] - step) % bound.SIZE] for ring, rank in zip(rings, indices)}
            for char in alphabet
        ]
        for step in range(bound.SIZE)
    ]


def replay_options(alphabet, rings):
    options = []
    for step in range(bound.SIZE):
        inverses = [
            {mapped: source for source, mapped in replay.rotation_map(ring, step).items()}
            for ring in rings
        ]
        options.append([{inverse[char] for inverse in inverses} for char in alphabet])
    return options


def count_panel(body, ranks, sign, growing, options, alphabet):
    counts = Counter({"cells": len(body), "all_rings_same": 0, "fixed_suffix": 0})
    for palette_name in bound.PALETTES:
        counts["forced_outside_" + palette_name] = 0
    for t, glyph in enumerate(body):
        lap = t // bound.STAGES + 1 if growing else 1
        step = sign * lap % bound.SIZE
        rank = ranks[glyph]
        chars = options[step][rank]
        if len(chars) == 1:
            counts["all_rings_same"] += 1
        previous = (rank - step) % bound.SIZE
        if rank >= 26 and previous >= 26:
            assert chars == {alphabet[previous]}
            counts["fixed_suffix"] += 1
        for label, palette in bound.PALETTES.items():
            if chars.isdisjoint(palette):
                counts["forced_outside_" + label] += 1
    return counts


def main():
    time_started = time.perf_counter()
    _, alphabet, source_rings = replay.source_rings(trial.SOURCE)
    _, rings = trial.build_rings()
    assert rings == source_rings
    options = build_options(alphabet, rings)
    assert options == replay_options(alphabet, source_rings)
    raw = replay.physical_bodies(trial.JSON, trial.CSV, trial.NAMES)
    chart = sorted({glyph for name in trial.NAMES for glyph in raw[name][1:]})
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    original = json.loads(trial.RESULT.read_text(encoding="utf-8"))
    profiles = []
    for grow, sign, indicator in itertools.product((True, False), (1, -1), (False, True)):
        per_panel = {
            name: count_panel(raw[name][1 + indicator:], ranks, sign, grow, options, alphabet)
            for name in trial.NAMES
        }
        counts = sum(per_panel.values(), Counter())
        forward, reverse = [
            original["fixed_eye"][trial.Setting("titles", order, grow, sign, indicator).label]["texts"]
            for order in ("forward", "reverse")
        ]
        for name, first, second in zip(trial.NAMES, forward, reverse):
            assert len(first) == len(second) == per_panel[name]["cells"]
            assert sum(a == b for a, b in zip(first, second)) >= per_panel[name]["all_rings_same"]
            for label, palette in bound.PALETTES.items():
                assert min(sum(char not in palette for char in text) for text in (first, second)) >= (
                    per_panel[name]["forced_outside_" + label]
                )
        profiles.append({
            "growing": grow, "sign": sign, "indicator": indicator,
            "counts": counts, "panels": per_panel,
        })
    receipt = {
        "command": "PYTHONPATH=scripts python3 -B -m work.W304.order_invariance",
        "rank_and_shift_sets_replayed": bound.SIZE ** 2,
        "settings": profiles, "seconds": time.perf_counter() - time_started,
    }
    RESULT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for profile in profiles:
        print(profile["growing"], profile["sign"], profile["indicator"], dict(profile["counts"]))
    print("seconds", receipt["seconds"])


if __name__ == "__main__":
    main()
