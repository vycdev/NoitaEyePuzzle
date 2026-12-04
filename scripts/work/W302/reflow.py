#!/usr/bin/env python3
"""Move the attested words across physical row starts without changing the text."""

import json
import random
import time
from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass
from itertools import accumulate, combinations, groupby

from margin import (
    LENGTHS, LITERAL, MODES, NULL_DRAWS, RAW_START, ROOT, TEXT, alignment, audit_alignment,
    equivalent_partition, inspect, plant_values, read_packets, synthetic_packet, wrong_tails,
)

ARMS = ("two-start", "three-start", "all-start contiguous", "all-start continued")
WORDS = tuple(word for span in LITERAL for word in span.split())
CUTS = tuple(accumulate(map(len, WORDS)))[:-1]
TOTAL = sum(LENGTHS)
PLANT_SEED = 302226800
NULL_SEED = 2026120430222688
OUTPUT = ROOT / "results/work/W302/reflow.json"


@dataclass(frozen=True, order=True)
class Placement:
    arm: str
    panel: str
    start: int
    cuts: tuple
    positions: tuple

    def summary(self):
        return {"arm": self.arm, "panel": self.panel, "raw_start": self.start, "cuts": self.cuts,
                "segment_raw_starts": tuple(self.positions[i] for i in (0,) + self.cuts)}


def menu(panels):
    layouts = []
    for panel, cells in panels.items():
        widths = tuple(sum(1 for _ in row) for _, row in groupby(cells, lambda cell: cell.pair))
        starts = (0,) + tuple(accumulate(widths))[:-1]
        for pair, start in enumerate(starts):
            if start < RAW_START:
                continue
            if pair + 1 < len(widths):
                following = starts[pair + 1]
                for cut in CUTS:
                    if cut <= widths[pair] and following + TOTAL - cut <= len(cells):
                        positions = tuple(range(start, start + cut)) + tuple(range(following, following + TOTAL - cut))
                        layouts.append(Placement(ARMS[0], panel, start, (cut,), positions))
            if pair + 2 < len(widths):
                for left, right in combinations(CUTS, 2):
                    lengths = (left, right - left, TOTAL - right)
                    if all(n <= width for n, width in zip(lengths, widths[pair:pair + 3])):
                        positions = tuple(pos for row, n in zip(starts[pair:pair + 3], lengths)
                                          for pos in range(row, row + n))
                        layouts.append(Placement(ARMS[1], panel, start, (left, right), positions))
        for start in range(RAW_START, len(cells) - TOTAL + 1):
            layouts.append(Placement(ARMS[2], panel, start, (), tuple(range(start, start + TOTAL))))
            following = bisect_left(starts, start + LENGTHS[0])
            if following < len(starts) and starts[following] + TOTAL - LENGTHS[0] <= len(cells):
                positions = tuple(range(start, start + LENGTHS[0])) + tuple(
                    range(starts[following], starts[following] + TOTAL - LENGTHS[0]))
                layouts.append(Placement(ARMS[3], panel, start, (LENGTHS[0],), positions))
    return sorted(layouts)


def walk_layout(cells, start, cuts, allow_final_wrap):
    """Advance physically one trigram at a time, checking declared row hops."""
    row = cells[start].pair
    pos = start
    seen = []
    for offset in range(TOTAL):
        if offset in cuts:
            row += 1
            while pos < len(cells) and cells[pos].pair < row:
                pos += 1
        if pos == len(cells):
            return ()
        if cells[pos].pair != row and (not allow_final_wrap or offset < cuts[-1]):
            return ()
        seen.append(pos)
        pos += 1
    return tuple(seen)


def physical_menu(panels):
    layouts = []
    for panel, cells in panels.items():
        for start in range(RAW_START, len(cells) - TOTAL + 1):
            contiguous = tuple(start + i for i in range(TOTAL))
            layouts.append(Placement(ARMS[2], panel, start, (), contiguous))
            for next_pos in range(start + LENGTHS[0], len(cells) - (TOTAL - LENGTHS[0]) + 1):
                if cells[next_pos].pair != cells[next_pos - 1].pair:
                    positions = contiguous[:LENGTHS[0]] + tuple(next_pos + i for i in range(TOTAL - LENGTHS[0]))
                    layouts.append(Placement(ARMS[3], panel, start, (LENGTHS[0],), positions))
                    break
            if cells[start].pair == cells[start - 1].pair:
                continue
            for cut in CUTS:
                positions = walk_layout(cells, start, (cut,), allow_final_wrap=True)
                if positions:
                    layouts.append(Placement(ARMS[0], panel, start, (cut,), positions))
            for cuts in combinations(CUTS, 2):
                positions = walk_layout(cells, start, cuts, allow_final_wrap=False)
                if positions:
                    layouts.append(Placement(ARMS[1], panel, start, cuts, positions))
    return sorted(layouts)


def evaluate(panels, physical, layouts, audited, text):
    stages = {" ".join((arm, mode)): Counter() for arm in ARMS for mode in MODES}
    hits = {arm: set() for arm in ARMS}
    exact = []
    decisions = {}
    for layout, counterpart in zip(layouts, audited):
        for mode in MODES:
            aligned = alignment(panels[layout.panel], layout.positions, text, mode)
            result = inspect(aligned)
            source = physical[counterpart.panel]
            replay = tuple(
                (source[pos].direction if mode == "split" else 0, char, source[pos].glyph)
                for char, pos in zip("".join(text), counterpart.positions)
            )
            audit_alignment(replay, result)
            decisions[layout, mode] = result
            stages[" ".join((layout.arm, mode))][result["stage"]] += 1
            if result["stage"] in ("qualified", "below_floor"):
                exact.append({**layout.summary(), "mode": mode, "glyphs": tuple(cell[2] for cell in replay),
                              "text": text, **result})
            if result["stage"] == "qualified":
                hits[layout.arm].add((layout.panel, layout.positions))
    return {arm: len(found) for arm, found in hits.items()}, stages, exact, decisions


def all_start_training(panels, physical):
    summary = {mode: Counter() for mode in MODES}
    exact = []
    for panel, cells in panels.items():
        for start in range(RAW_START, len(cells) - LENGTHS[0] + 1):
            positions = range(start, start + LENGTHS[0])
            for mode in MODES:
                aligned = alignment(cells, positions, TEXT[:1], mode)
                observed = inspect(aligned)["stage"] != "training_conflict"
                replay = alignment(physical[panel], positions, TEXT[:1], mode)
                assert observed == equivalent_partition(replay)
                summary[mode]["windows"] += 1
                if observed:
                    summary[mode]["exact"] += 1
                    exact.append({"panel": panel, "raw_start": start, "mode": mode})
    return summary, exact


def conditional_draw(rng):
    for attempt in range(1, 10001):
        words = list(WORDS[:3])
        for i, word in enumerate(WORDS[3:], 3):
            letters = list(word)
            if i != 4:
                rng.shuffle(letters)
            words.append("".join(letters))
        joined = "".join(words)
        if all(a != b for a, b in zip(joined, joined[1:])):
            assert joined[:14] == TEXT[0] and joined[18:24] == "FACTUM"
            assert all(Counter(a) == Counter(b) for a, b in zip(words, WORDS))
            return (joined[:14], joined[14:33], joined[33:]), attempt
    raise RuntimeError("no-double reshuffle cap reached")


def controls():
    widths = (26,) * 5
    main, independent = synthetic_packet([0] * sum(widths), widths)
    layouts = menu(main)
    audited = physical_menu(independent)
    assert layouts == audited
    receipts = []
    for case in range(8):
        arm, mode = ARMS[case // 2], MODES[case % 2]
        cuts = ((6,), (18, 41), (), (14,))[case // 2]
        start = 26 if case < 4 else 45
        intended = next(layout for layout in layouts
                        if (layout.arm, layout.start, layout.cuts) == (arm, start, cuts))
        values, charts, banks, placed = plant_values(intended.positions, widths, mode,
                                                     random.Random(PLANT_SEED + case))
        swap, wrong = next((swap, wrong) for swap, wrong in wrong_tails(
            intended.positions, values, charts, banks, placed)
            if all(a != b for a, b in zip(wrong, wrong[1:])))
        result = {"case": case, "seed": PLANT_SEED + case, "layout": intended.summary(),
                  "mode": mode, "wrong_tail_swap": swap}
        for name, packet in (("positive", values), ("wrong_tail", wrong)):
            main, physical = synthetic_packet(packet, widths)
            counts, _, exact, decisions = evaluate(main, physical, layouts, audited, TEXT)
            observed = decisions[intended, mode]
            assert observed["stage"] == ("qualified" if name == "positive" else "forecast_miss")
            assert all(a != b for a, b in zip(packet, packet[1:]))
            if name == "positive":
                assert all(charts[banks[pos]][ch] == packet[pos] for pos, ch in placed.items())
            result[name] = {"counts": counts, "intended_predictions": len(observed["forecasts"]),
                            "correct_predictions": observed["correct"], "exact_layouts": len(exact)}
        receipts.append(result)
    return receipts


def main():
    start = time.monotonic()
    planted = controls()
    panels, independent = read_packets()
    layouts = menu(panels)
    audited = physical_menu(independent)
    assert layouts == audited
    counts, stages, exact, _ = evaluate(panels, independent, layouts, audited, TEXT)
    rng = random.Random(NULL_SEED)
    null, attempts = [], []
    for _ in range(NULL_DRAWS):
        text, tries = conditional_draw(rng)
        attempts.append(tries)
        null.append(evaluate(panels, independent, layouts, audited, text)[0])
    training, exact_a = all_start_training(panels, independent)
    receipt = {
        "logical_layouts": Counter(layout.arm for layout in layouts),
        "distinct_layouts_by_arm": {arm: len({(layout.panel, layout.positions) for layout in layouts
                                            if layout.arm == arm}) for arm in ARMS},
        "distinct_layouts_pooled": len({(layout.panel, layout.positions) for layout in layouts}),
        "reflow_cuts": {" ".join(map(str, cuts)): sum(layout.cuts == cuts for layout in layouts
                                                    if layout.arm in ARMS[:2])
                        for cuts in [(cut,) for cut in CUTS] + list(combinations(CUTS, 2))},
        "printed_item_cut": sum(layout.cuts == (18,) for layout in layouts if layout.arm == ARMS[0]),
        "anywhere_a": training, "exact_a": exact_a,
        "stages": stages, "counts": counts, "complete_eye_candidates": exact,
        "null_seed": NULL_SEED, "null_counts": null, "null_attempts": attempts,
        "tail_numerator": 1 + sum(max(row.values()) >= max(counts.values()) for row in null),
        "tail_denominator": NULL_DRAWS + 1,
        "controls": planted, "elapsed_seconds": time.monotonic() - start,
    }
    OUTPUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items()
                      if key not in ("controls", "null_counts", "null_attempts", "reflow_cuts")}, indent=2))


if __name__ == "__main__":
    main()
