#!/usr/bin/env python3
"""Check one fixed reading per glyph under the registered one-shift alignments."""

import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import dataclass

from indel import CONTROL_SETTINGS, audit_menu, menu
from margin import (
    ARMS, LENGTHS, MODES, NULL_DRAWS, ROOT, TEXT, inspect, plant_values, read_packets,
    synthetic_packet,
)
from reflow import NULL_SEED, conditional_draw

SEED = 302227200
OUTPUT = ROOT / "results/work/W302/homophonic_indel.json"


@dataclass(frozen=True)
class Score:
    minimum: int
    training_legal: bool
    forecast: tuple
    private: int
    bindings: int
    exact: bool
    qualified: bool


def typed_cells(cells, positions, mode):
    return tuple((i, (cells[pos].direction if mode == "split" else 0, cells[pos].glyph))
                 for i, pos in enumerate(positions) if pos is not None)


def measure(typed, letters):
    sizes = defaultdict(Counter)
    training = {}
    legal = True
    forecasts = []
    for i, glyph in typed:
        letter = letters[i]
        sizes[glyph][letter] += 1
        if i < LENGTHS[0]:
            legal &= training.setdefault(glyph, letter) == letter
        elif glyph in training:
            forecasts.append((i, training[glyph], glyph))
    if not legal:
        forecasts = []
    count = len(forecasts)
    bindings = len({glyph for _, _, glyph in forecasts})
    private = sum(not 18 <= i < 24 for i, _, _ in forecasts)
    minimum = sum(sum(counts.values()) - max(counts.values()) for counts in sizes.values())
    qualified = minimum == 0 and count >= 6 and bindings >= 4 and private >= 3
    return Score(minimum, legal, tuple(forecasts), private, bindings, minimum == 0, qualified)


def audit(typed, letters, result):
    by_key = defaultdict(list)
    for i, glyph in typed:
        by_key[glyph].append(i)
    missed = 0
    kept = set()
    for indices in by_key.values():
        nearest = min(indices, key=lambda i: sum(letters[i] != letters[j] for j in indices))
        kept.update(i for i in indices if letters[i] == letters[nearest])
        missed += sum(letters[i] != letters[nearest] for i in indices)
    assert len(typed) - len(kept) == missed == result.minimum
    train = [(i, glyph) for i, glyph in typed if i < LENGTHS[0]]
    legal = all(left != right or letters[i] == letters[j]
                for i, left in train for j, right in train)
    assert legal == result.training_legal
    forecasts = []
    if legal:
        for i, glyph in typed:
            if i < LENGTHS[0]:
                continue
            for j, origin in train:
                if glyph == origin:
                    forecasts.append((i, letters[j], glyph))
                    break
    assert tuple(forecasts) == result.forecast
    assert len({glyph for _, _, glyph in forecasts}) == result.bindings
    assert len([i for i, _, _ in forecasts if i < 18 or i > 23]) == result.private
    assert result.exact == (missed == 0)
    assert result.qualified == (missed == 0 and len(forecasts) >= 6 and result.private >= 3 and result.bindings >= 4)
    if result.exact:
        inverse = {glyph: letters[indices[0]] for glyph, indices in by_key.items()}
        decoded = tuple(inverse[glyph] for _, glyph in typed)
        assert decoded == tuple(letters[i] for i, _ in typed)
        assert all(glyph in {key for key, letter in inverse.items()
                             if letter == decoded[k] and key[0] == glyph[0]}
                   for k, (_, glyph) in enumerate(typed))


def scan(panels, physical, layouts, audited, text):
    unique = {arm: set() for arm in ARMS}
    matches = []
    histograms = defaultdict(Counter)
    flow = defaultdict(Counter)
    ready = []
    letters = "".join(text)
    for layout, counterpart in zip(layouts, audited):
        for mode in MODES:
            typed = typed_cells(panels[layout.panel], layout.positions, mode)
            replay = typed_cells(physical[counterpart.panel], counterpart.positions, mode)
            score = measure(typed, letters)
            audit(replay, letters, score)
            key = layout.arm, layout.operation, mode
            histograms[key][score.minimum] += 1
            if score.training_legal:
                flow[key]["training fits"] += 1
            floor = len(score.forecast) >= 6 and score.private >= 3 and score.bindings >= 4
            if floor:
                flow[key]["forecast floor available"] += 1
                required = tuple((i, letter) for i, letter, _ in score.forecast)
                first_seen = {}
                ties = []
                for i, glyph in replay:
                    previous = first_seen.setdefault(glyph, i)
                    if i >= LENGTHS[0] and previous >= LENGTHS[0] and i != previous:
                        ties.append((previous, i))
                ready.append((layout, mode, required, tuple(ties)))
            if score.exact:
                flow[key]["exact"] += 1
                matches.append({**layout.summary(), "mode": mode, "qualified": score.qualified,
                                "body_indices": tuple(pos - 1 for pos in layout.positions if pos is not None),
                                "forecasts": score.forecast, "bindings": score.bindings, "private": score.private,
                                "text": "".join(letters[i] for i, _ in replay),
                                "glyphs": tuple(glyph[1] for _, glyph in replay)})
            if score.qualified:
                flow[key]["qualified"] += 1
                unique[layout.arm].add((layout.panel, layout.positions))
    return {arm: len(found) for arm, found in unique.items()}, matches, histograms, flow, ready


def conditioned_score(ready, text):
    letters = "".join(text)
    accepted = {arm: set() for arm in ARMS}
    for layout, _, required, ties in ready:
        if all(letters[i] == letter for i, letter in required) and all(letters[i] == letters[j] for i, j in ties):
            accepted[layout.arm].add((layout.panel, layout.positions))
    return {arm: len(found) for arm, found in accepted.items()}


def contains_double(glyphs):
    return any(a == b for a, b in zip(glyphs, glyphs[1:]))


def controls():
    widths = (26,) * 5
    main, independent = synthetic_packet([0] * sum(widths), widths)
    layouts, audited = menu(main), audit_menu(independent)
    assert layouts == audited
    receipts = []
    letters = "".join(TEXT)
    for case, (arm, mode, start, edit, index) in enumerate(CONTROL_SETTINGS):
        intended = next(row for row in layouts
                        if (row.arm, row.start, row.operation, row.index) == (arm, start, edit, index))
        retained = tuple((i, p) for i, p in enumerate(intended.positions) if p is not None)
        positions = tuple(p for _, p in retained)
        values, charts, banks, placed = plant_values(positions, widths, mode, random.Random(SEED + case),
                                                     "".join(letters[i] for i, _ in retained))
        prior_letters = {(banks[pos], placed[pos]) for i, pos in retained if i < LENGTHS[0]}
        predictable = [pos for i, pos in retained if i >= sum(LENGTHS[:2])
                       and (banks[pos], placed[pos]) in prior_letters]
        positive = values.copy()
        changed = predictable[0]
        used = {value for chart in charts for value in chart.values()}
        used.update(values[changed - 1:changed + 2])
        positive[changed] = min(set(range(83)) - used)
        wrong = positive.copy()
        pos, replacement = next(
            (pos, chart_glyph) for pos in predictable[1:]
            for bank, letter in sorted(prior_letters)
            if bank == banks[pos] and letter != placed[pos]
            for chart_glyph in (charts[bank][letter],)
            if chart_glyph not in positive[pos - 1: pos + 2]
        )
        wrong[pos] = replacement
        assert not contains_double(positive) and not contains_double(wrong)
        result = {"seed": SEED + case, "layout": intended.summary(), "mode": mode,
                  "homophone_raw_position": changed, "collision_raw_position": pos}
        for label, sequence in (("homophonic", positive), ("wrong_tail", wrong)):
            packet, physical = synthetic_packet(sequence, widths)
            typed = typed_cells(packet["plant"], intended.positions, mode)
            replay = typed_cells(physical["plant"], intended.positions, mode)
            observed = measure(typed, letters)
            audit(replay, letters, observed)
            assert observed.qualified == (label == "homophonic")
            assert observed.minimum == (0 if label == "homophonic" else 1)
            aligned = tuple((bank, letters[i], glyph) for i, (bank, glyph) in typed)
            assert inspect(aligned, tuple(i for i, _ in typed))["stage"] not in ("qualified", "below_floor")
            result[label] = {"minimum": observed.minimum, "forecast_count": len(observed.forecast),
                             "qualified": observed.qualified}
        receipts.append(result)
    return receipts


def main():
    start = time.monotonic()
    planted = controls()
    panels, physical = read_packets()
    layouts, audited = menu(panels), audit_menu(physical)
    assert layouts == audited
    qualified, exact, histograms, flow, ready = scan(panels, physical, layouts, audited, TEXT)
    assert qualified == conditioned_score(ready, TEXT)
    draws = []
    if any(qualified.values()):
        rng = random.Random(NULL_SEED)
        for _ in range(NULL_DRAWS):
            text, _ = conditional_draw(rng)
            draws.append(conditioned_score(ready, text))
    receipt = {"layouts": len(layouts), "qualified": qualified, "exact": exact,
               "histograms": {" / ".join(key): dict(sorted(counts.items())) for key, counts in histograms.items()},
               "flow": {" / ".join(key): counts for key, counts in flow.items()},
               "null_counts": draws, "controls": planted, "elapsed_seconds": time.monotonic() - start}
    if draws:
        receipt["tail"] = (1 + sum(max(row.values()) >= max(qualified.values()) for row in draws), len(draws) + 1)
    OUTPUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"layouts": len(layouts), "qualified": qualified, "exact": len(exact),
                      "minima": {key: min(counts) for key, counts in receipt["histograms"].items()},
                      "seconds": receipt["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
