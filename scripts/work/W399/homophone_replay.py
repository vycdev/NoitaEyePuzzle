"""Independent physical and equality-group replay for the homophone follow-up."""

from __future__ import annotations

import json
from collections import Counter
from itertools import combinations, groupby, product
from time import perf_counter

from scripts.work.W263 import replay as published
from scripts.work.W399 import homophones, screen as run
from scripts.work.W399.replay import canonical


def physical_windows(atlas, bodies):
    windows = {}
    clipped = 0
    for name, legs in atlas.items():
        width = legs[0][2] - legs[0][1]
        for reverse, (a, b) in enumerate((legs, legs[::-1])):
            for i in range(width - 8):
                coords = tuple(tuple((panel, pos) for pos in range(begin + i, begin + i + 39))
                               for panel, begin, _ in (a, b))
                if any(cells[-1][1] >= len(bodies[cells[0][0]]) for cells in coords):
                    clipped += 2
                    continue
                for order in ("matched", "crossed"):
                    windows[(name, reverse, order, i)] = coords
    return windows, clipped


def decode_minimum(cells):
    ordered = sorted(cells)
    changes = []
    chart = {}
    for glyph, group in groupby(ordered, key=lambda cell: cell[0]):
        positions = [(letter, locked, side, i) for _, letter, locked, side, i in group]
        pinned = {letter for letter, locked, _, _ in positions if locked}
        if len(pinned) > 1:
            return None, None, None
        if pinned:
            letter, = pinned
        else:
            pluralities = sorted((-count, letter) for letter, count in Counter(cell[0] for cell in positions).items())
            _, letter = pluralities[0]
        chart[glyph] = letter
        changes.extend((side, i, original, letter) for original, _, side, i in positions if original != letter)
    return len(changes), changes, chart


def cells_of(tape, text, side, pin_width=9):
    return [(glyph, letter, i < pin_width, side, i) for i, (glyph, letter) in enumerate(zip(tape, text))]


def shifted(cells, offset, modulus=83):
    return [((glyph + modulus - offset) % modulus, *data) for glyph, *data in cells]


def independent_exact(glyphs, heads, tails):
    words = [head + tail for head, tail in zip(heads, tails)]
    charts = []
    # Within either leg, no shift can repair a glyph used for two different letters.
    for tape, word in zip(glyphs, words):
        table = sorted(zip(tape, word))
        if any(a == b and x != y for (a, x), (b, y) in zip(table, table[1:])):
            return []
        charts.append(set(table))
    fits = []
    bad = {(b + 83 - a) % 83 for a, first in charts[0] for b, second in charts[1] if first != second}
    for d in sorted(set(range(83)) - bad):
        revised = [glyphs[0], [(b + 83 - d) % 83 for b in glyphs[1]]]
        teachers = set((glyph, letter) for tape, head in zip(revised, heads) for glyph, letter in zip(tape, head))
        counts = tuple(sum((rank, letter) in teachers for rank, letter in zip(tape[len(head):], tail))
                       for tape, head, tail in zip(revised, heads, tails))
        fits.append((d, counts, "hit" if min(counts) >= 5 else "fit_below_transfer"))
    return fits


def evaluate_exact(quotes, by_order, numbers, coords):
    fits = Counter()
    hits = []
    for key, glyphs in numbers.items():
        heads, ends = by_order[key[2]]
        for delta, counts, state in independent_exact(glyphs, heads, ends):
            tier = "nonzero" if delta else "common"
            fits[(key[2], tier, state)] += 1
            if state == "hit":
                hits.append((key, delta))
    levels = {}
    for order in ("matched", "crossed"):
        for law in ("common", "shift"):
            keys = sorted({key for key, delta in hits if key[2] == order and (delta == 0 or law == "shift")})
            positions = {key: set().union(*coords[key]) for key in keys}
            pair = next(([left, right] for left, right in combinations(keys, 2)
                         if positions[left].isdisjoint(positions[right])), None)
            levels[f"{order}/{law}"] = {"score": bool(keys) + bool(pair), "pairs": pair, "windows": len(keys)}
    return levels, fits


def orders(text):
    return {"matched": (text[:2], text[2:]), "crossed": (text[:2], text[2:][::-1])}


def audit_distance(quotes, distances, numbers):
    seen = []
    best_witnesses = {}
    source_orders = orders(quotes)
    for key, glyphs in numbers.items():
        heads, tails = source_orders[key[2]]
        words = [head + tail for head, tail in zip(heads, tails)]
        left, right = [cells_of(tape, word, side) for side, (tape, word) in enumerate(zip(glyphs, words))]
        by_leg = [decode_minimum(cells) for cells in (left, right)]
        separate = None if any(row[0] is None for row in by_leg) else sum(row[0] for row in by_leg)
        candidates = [decode_minimum(left + shifted(right, delta)) if separate is not None else (None, None, None)
                      for delta in range(83)]
        feasible = [delta for delta, (cost, _, _) in enumerate(candidates) if cost is not None]
        delta = min(feasible, key=lambda d: (candidates[d][0], d)) if feasible else None
        exact = {"key": key, "independent": separate, "common": candidates[0][0],
                 "shift": candidates[delta][0] if delta is not None else None,
                 "delta": delta, "stem_feasible_shifts": len(feasible)}
        if canonical(exact) != distances[key]:
            raise ValueError(f"Homophone edit certificate disagrees at {key}")
        options = {"independent": by_leg, "common": [candidates[0]],
                   "shift": [candidates[delta]] if delta is not None else []}
        for law, records in options.items():
            if exact[law] is not None and (law not in best_witnesses or exact[law] < best_witnesses[law]["minimum"]):
                charts = [item[2] for item in records]
                changes = sorted(change for item in records for change in item[1])
                changes_check = []
                for side, (tape, word) in enumerate(zip(glyphs, words)):
                    offset = delta if law == "shift" and side == 1 else 0
                    decoder = charts[side] if law == "independent" else charts[0]
                    for i, (glyph, letter) in enumerate(zip(tape, word)):
                        alternate = decoder[(glyph - offset) % 83]
                        if alternate != letter:
                            changes_check.append((side, i, letter, alternate))
                if changes != changes_check or len(changes) != exact[law] or any(i < 9 for _, i, _, _ in changes):
                    raise ValueError("Direct replay did not verify the minimum-edit witness")
                best_witnesses[law] = {"key": key, "minimum": exact[law], "delta": delta if law == "shift" else None,
                                       "changes": changes, "charts": charts}
        seen.append(exact)
    return seen, best_witnesses


def tiny_oracle():
    cases = 0
    for n, m, pin_width in ((2, 2, 1), (2, 3, 1), (2, 3, 2)):
        for raw in product(range(3), repeat=n + m):
            left, right = raw[:n], raw[n:]
            for chars in product("AB", repeat=n + m):
                if chars[:pin_width] != chars[n:n + pin_width]:
                    continue
                packed = [homophones.grouped_tape(tape, text, pin_width)
                          for tape, text in zip((left, right), (chars[:n], chars[n:]))]
                _, accelerated = homophones.paired_costs(packed, modulus=3)
                for d in range(3):
                    adjusted = left + tuple((glyph - d) % 3 for glyph in right)
                    valid = [sum(decoder[glyph] != letter for glyph, letter in zip(adjusted, chars))
                             for decoder in product("AB", repeat=3)
                             if all(decoder[adjusted[i]] == chars[i] for i in (*range(pin_width), *range(n, n + pin_width)))]
                    reference = min(valid) if valid else None
                    if accelerated[d] != reference:
                        raise ValueError("Exhaustive homophonic decoder check failed")
                    cases += 1
    return cases


def replay_controls(quotes, coords, atlas, control_sets):
    counts = Counter()
    hist = Counter()
    for packet in control_sets:
        bodies = packet["bodies"]
        if any(a == b for body in bodies.values() for a, b in zip(body, body[1:])):
            raise ValueError("Adjacent repeat in a homophone plant")
        numbers = {key: tuple([bodies[p][i] for p, i in side] for side in terms) for key, terms in coords.items()}
        scores, _ = evaluate_exact(quotes, orders(quotes), numbers, coords)
        if canonical(scores) != packet["summary"]:
            raise ValueError("Homophone control scores disagree")
        occupied = set()
        for planted in packet["truth"]:
            key = tuple(planted["key"])
            heads, tails = orders(quotes)[key[2]]
            shift = planted["delta"]
            raw_glyphs = numbers[key]
            fits = {delta: (counts, status) for delta, counts, status in independent_exact(raw_glyphs, heads, tails)}
            chart = {int(glyph): letter for glyph, letter in planted["chart"].items()}
            leg_order = atlas[key[0]][::-1] if key[1] else atlas[key[0]]
            core_tapes = [bodies[panel][begin:end] for panel, begin, end in leg_order]
            if published.first_inequality(*core_tapes):
                raise ValueError("Synthetic atlas legs lost their common equality pattern")
            for (panel, begin, _), cells in zip(leg_order, coords[key]):
                physical = {(panel, i) for i in range(begin, cells[-1][1] + 1)}
                if occupied & physical:
                    raise ValueError("Control has two overlapping envelope sites")
                occupied |= physical
            mistakes = []
            for side, glyphs in enumerate(raw_glyphs):
                d = shift if side else 0
                text = heads[side] + tails[side]
                for i, (glyph, letter) in enumerate(zip(glyphs, text)):
                    adjusted = (glyph - d) % 83
                    if chart[adjusted] != letter:
                        mistakes.append((side, i, adjusted))
            if packet["negative"]:
                expected = [(side, i, value) for side, i, _, value in planted["changed"]]
                if shift in fits or mistakes != expected or len(mistakes) != 2:
                    raise ValueError("A homophone forecast mutation did not replay")
            else:
                if mistakes or fits[shift][1] != "hit":
                    raise ValueError("A homophone witness did not replay")
                hist[tuple(fits[shift][0])] += 1
        counts[(packet["order"], packet["law"], packet["negative"])] += 1
    if sorted(counts.values()) != [6] * 4 + [24] * 4:
        raise ValueError("Homophone control cohorts are incomplete")
    return [[*k, n] for k, n in sorted(counts.items())], [[*k, n] for k, n in sorted(hist.items())]


def main():
    started = perf_counter()
    bodies, physical_count = published.physical_bodies()
    atlas = published.load_atlas()
    coords, clipped = physical_windows(atlas, bodies)
    numbers = {key: tuple([bodies[p][i] for p, i in side] for side in terms) for key, terms in coords.items()}
    main_result = json.loads((run.OUT / "PRIMARY.json").read_text(encoding="utf-8"))
    receipt = json.loads((run.OUT / "HOMOPHONES.json").read_text(encoding="utf-8"))
    quotes = main_result["quotes"]
    distances = {tuple(row["key"]): row for row in receipt["distances"]}
    if len(coords) != receipt["eligible_windows"] or set(coords) != set(distances):
        raise ValueError("Homophone placement geometry disagrees")
    _, closest = audit_distance(quotes, distances, numbers)
    scores, counts = evaluate_exact(quotes, orders(quotes), numbers, coords)
    if canonical(scores) != receipt["scores"] or sorted([*k, n] for k, n in counts.items()) != receipt["fit_hist"]:
        raise ValueError("Homophone fit replay disagrees")
    for item, expected in zip(main_result["nulls"], receipt["null_scores"]):
        actual, _ = evaluate_exact(item["quotes"], orders(item["quotes"]), numbers, coords)
        if max(arm["score"] for arm in actual.values()) != expected:
            raise ValueError("Homophone null replay disagrees")
    path = run.GENERATED / "homophone_controls.json"
    if run.digest(path) != receipt["controls_checksum"]:
        raise ValueError("Homophone control file changed")
    examples, forecasts = replay_controls(quotes, coords, atlas, json.loads(path.read_text(encoding="utf-8")))
    result = {"physical_trigrams": physical_count, "replayed_windows": len(coords), "clipped_windows": clipped,
              "verified_shift_cells": 83 * len(coords), "closest_witnesses": closest,
              "replayed_nulls": len(main_result["nulls"]), "exhaustive_toy_cases": tiny_oracle(),
              "controls": examples, "forecasts": forecasts, "runtime_seconds": perf_counter() - started}
    run.write_json(run.OUT / "HOMOPHONE_REPLAY.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("closest_witnesses", "forecasts")}))


if __name__ == "__main__":
    main()
