#!/usr/bin/env python3
"""Screen the complete family of linear and quadratic numeric masks for W281."""

import argparse
from collections import Counter
from itertools import product
import json
import random
from time import perf_counter

import inputs
import replay
from screen import DECOY_SEED, Frame, N_SHUFFLES, SOURCE, SPACES, compare, decoys, encoding, utc
from tier1_numeric_isomorphs import pattern_and_order


FIELD = 83
LABEL_SEED = 20261204284
PLANT_SEED = 281905
OUT = inputs.ROOT / "results/work/W281/progressive.json"


def invert(s, e, field):
    a_over_four = pow(4, -1, field)
    b = (e - s) * a_over_four % field
    a = (s - 6 * b) * a_over_four % field
    return a, b


def candidate_from_first_word(glyphs):
    return invert(glyphs[4] - glyphs[0], glyphs[5] - glyphs[1], FIELD)


def mask(a, b, t, modulus=FIELD):
    return (a * t + b * (t * (t - 1) // 2)) % modulus


def alternate_mask(a, b, size):
    level, step = 0, a
    values = []
    for _ in range(size):
        values.append(level)
        level = (level + step) % FIELD
        step = (step + b) % FIELD
    return values


def candidates_by_acceleration(glyphs):
    inverse4 = pow(4, -1, FIELD)
    permitted = []
    for b in range(FIELD):
        a = (glyphs[4] - glyphs[0] - mask(0, b, 4)) * inverse4 % FIELD
        values = alternate_mask(a, b, 6)
        if (glyphs[5] - glyphs[1]) % FIELD == (values[5] - values[1]) % FIELD:
            permitted.append((a, b))
    return permitted


def replay_setting(tags, glyphs, positions, a, b, cut, fit):
    mask_values = alternate_mask(a, b, positions[-1] + 1)
    unmasked = tuple((glyph - mask_values[pos]) % FIELD for glyph, pos in zip(glyphs, positions))
    replay.check(tags, unmasked, cut, fit)
    if fit.conflict is None:
        predicted = tuple(unmasked[tags.index(tag)] for tag in tags)
        assert tuple((pred + mask_values[pos]) % FIELD for pred, pos in zip(predicted, positions)) == glyphs


def clocks(frame):
    yield "text", tuple(range(frame.cut + frame.tail_length))
    if frame.gap:
        yield "physical", tuple(j - frame.start for j in frame.positions())


def tiny_controls():
    cases = 0
    for field in (5, 7):
        for s, e in product(range(field), repeat=2):
            permitted = [(a, b) for a, b in product(range(field), repeat=2)
                         if (mask(a, b, 4, field), (mask(a, b, 5, field) - mask(a, b, 1, field)) % field)
                         == (s, e)]
            assert permitted == [invert(s, e, field)]
            cases += 1
    return cases


def full_controls(forms):
    rng = random.Random(PLANT_SEED)
    checked = 0
    for spaces, gap in product(SPACES, (0, 1)):
        tags, cut, tail = forms[spaces]
        frame = Frame("E1", spaces, 24, gap, cut, tail)
        for _, times in clocks(frame):
            for a, b in ((0, 0), (0, 7), (7, 0), (11, 12), (82, 82), (1, 0)):
                while True:
                    mapping = dict(zip(dict.fromkeys(tags), rng.sample(range(FIELD), len(set(tags)))))
                    glyphs = tuple((mapping[tag] + mask(a, b, t)) % FIELD for tag, t in zip(tags, times))
                    if all(x != y for x, y in zip(glyphs, glyphs[1:])):
                        break
                assert candidate_from_first_word(glyphs) == (a, b)
                assert candidates_by_acceleration(glyphs) == [(a, b)]
                adjusted = tuple((glyph - mask(a, b, t)) % FIELD for glyph, t in zip(glyphs, times))
                result = compare(tags, adjusted, cut)
                assert result.qualifies
                replay_setting(tags, glyphs, times, a, b, cut, result)

                edit = result.forecast[0]
                unused = next(g for g in range(FIELD) if g not in mapping.values())
                corrupt = list(glyphs)
                corrupt[edit] = (unused + mask(a, b, times[edit])) % FIELD
                broken = list(adjusted)
                broken[edit] = unused
                bad = compare(tags, broken, cut)
                assert bad.head_exact and bad.conflict[1] == edit
                replay_setting(tags, tuple(corrupt), times, a, b, cut, bad)
                checked += 1
    return checked


def score(menu, bodies, forms, *, audit=False):
    counts = Counter()
    exact = []
    for frame, clock, times in menu:
        body = bodies[frame.panel]
        glyphs = body[frame.start:frame.seam] + body[frame.tail_start:frame.tail_start + frame.tail_length]
        tags, cut, _ = forms[frame.spaces]
        a, b = candidate_from_first_word(glyphs)
        if audit:
            assert candidates_by_acceleration(glyphs) == [(a, b)]
        adjusted = tuple((glyph - mask(a, b, t)) % FIELD for glyph, t in zip(glyphs, times))
        fit = compare(tags, adjusted, cut)
        counts["anchor_equation_candidates"] += 1
        counts["linear_candidates"] += b == 0
        counts["anchor_exact"] += pattern_and_order(adjusted[:9])[0] == pattern_and_order(tags[:9])[0]
        counts["head_exact"] += fit.head_exact
        counts["linear_head_exact"] += fit.head_exact and b == 0
        counts["pair_exact"] += fit.conflict is None
        counts["qualified"] += fit.qualifies
        if audit or fit.conflict is None:
            replay_setting(tags, glyphs, times, a, b, cut, fit)
        if fit.conflict is None:
            exact.append({
                "frame": vars(frame), "clock": clock, "linear": b == 0,
                "mask_coefficients": (a, b),
                "forecast_cells": len(fit.forecast), "forecast_tags": fit.forecast_tags,
                "qualified": fit.qualifies,
            })
    return counts, exact


def permuted(bodies, rng, aggregate_pattern):
    order = rng.sample(range(FIELD), FIELD)
    draw = {p: tuple(order[g] for g in body) for p, body in bodies.items()}
    for p in bodies:
        assert Counter(draw[p]) == {order[g]: n for g, n in Counter(bodies[p]).items()}
    entire = tuple(g for body in draw.values() for g in body)
    assert pattern_and_order(entire)[0] == aggregate_pattern
    return draw


def forms_for(source):
    return {s: encoding(source, s, "tagged") for s in SPACES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true", help="run only target-free sanity checks")
    args = parser.parse_args()
    started = utc()
    conv = perf_counter()
    tiny = tiny_controls()
    forms = forms_for(SOURCE)
    plants = full_controls(forms)
    if args.preflight:
        print(f"W281 progressive preflight passed {tiny} tiny checks and {plants} planted cases", utc())
        return
    receipts, messages, atlas, physical = inputs.load()
    _, checked, _ = replay.coordinates(messages, atlas)
    assert physical == checked
    bodies = {p: tuple(cell["value"] for cell in cells) for p, cells in checked.items()}
    entire = tuple(g for body in bodies.values() for g in body)
    assert set(entire) == set(range(FIELD))
    pattern = pattern_and_order(entire)[0]
    menu = []
    for p, body in bodies.items():
        for spaces, (_, head, tail) in forms.items():
            for gap in (0, 1):
                for start in range(inputs.MASK, len(body) - head - tail - gap + 1):
                    frame = Frame(p, spaces, start, gap, head, tail)
                    menu.extend((frame, clock, times) for clock, times in clocks(frame))
    eye_counts, eye_witnesses = score(menu, bodies, forms, audit=True)

    labels_rng = random.Random(LABEL_SEED)
    label_controls = [score(menu, permuted(bodies, labels_rng, pattern), forms)[0]
                      for _ in range(N_SHUFFLES)]
    source_controls = []
    for source, _ in decoys(random.Random(DECOY_SEED)):
        result, _ = score(menu, bodies, forms_for(source))
        source_controls.append(result)
    tails = {label: (1 + sum(r["qualified"] >= eye_counts["qualified"] for r in results))
             / (len(results) + 1)
             for label, results in (("labels", label_controls), ("source", source_controls))}
    report = {
        "started_utc": started, "ended_utc": utc(), "wall_seconds": perf_counter() - conv,
        "inputs": receipts, "tiny_checks": tiny, "plant_seed": PLANT_SEED, "plants": plants,
        "frame_clocks": len(menu), "mask_menu": len(menu) * FIELD ** 2,
        "eye_counts": eye_counts, "eye_witnesses": eye_witnesses,
        "label_null": label_controls, "label_seed": LABEL_SEED,
        "source_null": source_controls, "source_seed": DECOY_SEED, "tails": tails,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("tiny_checks", "plants", "mask_menu", "eye_counts",
                                                   "tails", "wall_seconds")}, indent=2))


if __name__ == "__main__":
    main()
