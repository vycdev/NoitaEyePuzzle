"""Certify a repertoire obstruction for every arithmetic lap winding."""

import json
import time
from collections import Counter

from work.W304 import palette_bound as bound, replay, trial

RESULT = trial.ROOT / "results/work/W304/arithmetic_bound.json"


def winding_costs(stream, masks, phase):
    rows = []
    for left, right in bound.intervals(len(stream), phase):
        lap = [masks[glyph] for glyph in stream[left:right]]
        rows.append([
            sum(not (membership & (1 << step)) for membership in lap)
            for step in range(bound.SIZE)
        ])
    costs = []
    for increment in range(bound.SIZE):
        offsets = [q * increment for q in range(len(rows))]
        for start in range(bound.SIZE):
            errors = [row[(start + offset) % bound.SIZE] for row, offset in zip(rows, offsets)]
            costs.append((sum(errors), sum(count != 0 for count in errors)))
    return costs


def winding_oracle(stream, allowed, phase):
    laps = {}
    for clock, glyph in enumerate(stream, phase):
        lap = laps.setdefault(clock // bound.STAGES, Counter())
        lap[glyph] += 1
    counts = [
        [
            sum(multiplicity for glyph, multiplicity in lap.items() if step not in allowed[glyph])
            for step in range(bound.SIZE)
        ]
        for lap in laps.values()
    ]
    costs = []
    for increment in range(bound.SIZE):
        aligned = []
        for q, row in enumerate(counts):
            shift = (q * increment) % bound.SIZE
            aligned.append(row[shift:] + row[:shift])
        costs.extend(
            (sum(errors), len(errors) - errors.count(0))
            for errors in zip(*aligned)
        )
    return costs


def control_stream(text, phase, start, increment, alphabet):
    """Permute the letters by an alternating reversal and cyclic cut."""
    head = alphabet[:26]
    output = []
    for clock, char in enumerate(text, phase):
        lap, stage = divmod(clock, bound.STAGES)
        letters = head if lap % 2 == 0 else head[::-1]
        ring = letters[stage:] + letters[:stage] + alphabet[26:]
        step = (start + increment * lap) % bound.SIZE
        emitted = (ring[step:] + ring[:step])[ring.index(char)]
        output.append(alphabet.index(emitted))
    return output


def plant_checks(alphabet, palette, masks, allowed):
    passages = [trial.PLANT_PASSAGES[0][:112], trial.PLANT_PASSAGES[8][:120]]
    if palette == bound.PALETTES["expanded"]:
        passages = [text + " (10 am)" for text in passages]
    n = 0
    for text in passages:
        assert set(text) <= set(palette)
        for phase in range(bound.STAGES):
            for start, increment in ((5, 0), (1, 1), (82, 82), (29, 42)):
                stream = control_stream(text, phase, start, increment, alphabet)
                costs = winding_costs(stream, masks, phase)
                assert costs == winding_oracle(stream, allowed, phase)
                assert costs[increment * bound.SIZE + start] == (0, 0)
                n += 1
    return n


def summarize(costs):
    return {
        "minimum_cells": min(cells for cells, laps in costs),
        "minimum_laps": min(laps for cells, laps in costs),
        "pairs_with_no_forced_cells": costs.count((0, 0)),
    }


def main():
    timestamp = time.perf_counter()
    previous = json.loads(bound.RESULT.read_text(encoding="utf-8"))
    _, alphabet, _ = replay.source_rings(trial.SOURCE)
    physical = replay.physical_bodies(trial.JSON, trial.CSV, trial.NAMES)
    chart = sorted({glyph for name in trial.NAMES for glyph in physical[name][1:]})
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    checked = {}
    for label, palette in bound.PALETTES.items():
        masks = bound.possible_shifts(alphabet, palette)
        allowed = bound.rotate_oracle(alphabet, palette)
        assert masks == [sum(1 << step for step in shifts) for shifts in allowed]
        plants = plant_checks(alphabet, palette, masks, allowed)
        panels = {}
        for name in trial.NAMES:
            panels[name] = {}
            for frame, offset in (("data", 1), ("indicator", 2)):
                cipher = [ranks[glyph] for glyph in physical[name][offset:]]
                summaries = []
                original = previous["alphabets"][label]["eye"][name][frame]
                for phase in range(bound.STAGES):
                    costs = winding_costs(cipher, masks, phase)
                    assert costs == winding_oracle(cipher, allowed, phase)
                    summary = summarize(costs)
                    assert summary["minimum_cells"] >= original["per_phase_forced_and_longest"][phase][0]
                    summaries.append(summary)
                panels[name][frame] = {
                    "per_phase": summaries,
                    "minimum_cells": min(row["minimum_cells"] for row in summaries),
                    "minimum_laps": min(row["minimum_laps"] for row in summaries),
                    "phase_winding_pairs_with_no_forced_cells": sum(
                        row["pairs_with_no_forced_cells"] for row in summaries
                    ),
                }
        checked[label] = {"synthetic_positives": plants, "eye": panels}
    receipt = {
        "command": "PYTHONPATH=scripts python3 -B -m work.W304.arithmetic_bound",
        "arithmetic_windings_per_phase": bound.SIZE ** 2,
        "eye_cost_pairs_replayed": len(bound.PALETTES) * len(trial.NAMES) * 2
        * bound.STAGES * bound.SIZE ** 2,
        "results": checked, "seconds": time.perf_counter() - timestamp,
    }
    RESULT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for label, result in checked.items():
        print(label, "positive controls", result["synthetic_positives"])
        for name, frames in result["eye"].items():
            print(name, [(frame["minimum_cells"], frame["minimum_laps"],
                          frame["phase_winding_pairs_with_no_forced_cells"])
                         for frame in frames.values()])
    print("seconds", receipt["seconds"])


if __name__ == "__main__":
    main()
