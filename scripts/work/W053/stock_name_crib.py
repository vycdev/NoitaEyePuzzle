#!/usr/bin/env python3
"""Screen the two fixed F2266-58 names under one literal substitution."""

import hashlib
import json
import random
import sys
import time
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W014"))
from replay_rank_template import BODY_NAMES, injective, load_eyes

INPUT = ROOT / "data/derived/trigrams.csv"
OUTPUT = ROOT / "results/work/W053/crib.json"
NAMES = ("GUILLELMUS", "MARTINUS")
WINDOW_END = 48
MENU = tuple(product(range(2), (5, 9, 20, 24), range(3)))
BODY_PAIRS = tuple(combinations(BODY_NAMES, 2))
PLANT_SETTING = (0, 9, 2)
PLANT_SEED = 5301
NULL_SEED = 20261203053
NULL_DRAWS = 199


def fit(text, glyphs, known=None):
    """Train or extend an injective map, returning None on contradiction."""
    forward = dict(known or {})
    inverse = {glyph: letter for letter, glyph in forward.items()}
    for letter, glyph in zip(text, glyphs):
        if forward.get(letter, glyph) != glyph or inverse.get(glyph, letter) != letter:
            return None
        forward[letter] = glyph
        inverse[glyph] = letter
    return forward


def verify(bodies, names, order, start, gap, trials, witnesses):
    """Recount decisions from the explicit relations at absolute coordinates."""
    first, second = names[order], names[1 - order]
    fields = {}
    for body, cells in bodies.items():
        opening = {(letter, cells[start + i]) for i, letter in enumerate(first)}
        ending = {
            (letter, cells[start + len(first) + gap + i])
            for i, letter in enumerate(second)
        }
        first_ok = injective(opening)
        trained_ok = None
        if first_ok:
            trained_letters = {letter for letter, _ in opening}
            trained_ok = {pair for pair in ending if pair[0] in trained_letters} <= opening
        assert trials[body] == [first_ok, injective(ending), trained_ok, injective(opening | ending)]
        fields[body] = opening | ending
    expected = [(a, b) for a, b in BODY_PAIRS if injective(fields[a] | fields[b])]
    assert [witness["bodies"] for witness in witnesses] == expected


def scan(bodies, names):
    rows = []
    for order, start, gap in MENU:
        first, second = names[order], names[1 - order]
        first_end = start + len(first)
        second_start = first_end + gap
        end = second_start + len(second)
        assert 0 <= start < end <= WINDOW_END <= min(map(len, bodies.values()))
        trials = {}
        fits = {}
        for body, cells in bodies.items():
            opening = cells[start:first_end]
            ending = cells[second_start:end]
            trained = fit(first, opening)
            trained_ok = None
            joint = None
            if trained is not None:
                trained_ok = all(trained.get(letter, glyph) == glyph for letter, glyph in zip(second, ending))
                if trained_ok:
                    joint = fit(second, ending, trained)
            trials[body] = [trained is not None, fit(second, ending) is not None, trained_ok, joint is not None]
            if joint is not None:
                fits[body] = joint

        witnesses = []
        for a, b in BODY_PAIRS:
            # Both maps have exactly the same letter domain at this setting.
            if a in fits and fits[a] == fits.get(b):
                mapping = fits[a]
                replay = tuple(mapping[letter] for letter in first + second)
                for body in (a, b):
                    assert replay == bodies[body][start:first_end] + bodies[body][second_start:end]
                witnesses.append({"bodies": (a, b), "map": mapping, "replayed_cells": 2 * len(replay)})
        verify(bodies, names, order, start, gap, trials, witnesses)
        rows.append({
            "setting": (order, start, gap),
            "spans": [(start, first_end), (second_start, end)],
            "trials": trials,
            "witnesses": witnesses,
        })
    return rows


def run_plants():
    rng = random.Random(PLANT_SEED)
    letters = sorted(set("".join(NAMES)))
    glyphs = rng.sample(range(83), 2 * len(letters))
    maps = [dict(zip(letters, part)) for part in (glyphs[:len(letters)], glyphs[len(letters):])]
    unused = sorted(set(range(83)) - set(glyphs))
    reserved = unused.pop(0)
    bodies = {body: tuple(rng.sample(unused, WINDOW_END)) for body in BODY_NAMES}
    _, start, gap = PLANT_SETTING
    second_start = start + len(NAMES[0]) + gap
    end = second_start + len(NAMES[1])
    for body, mapping in zip(BODY_NAMES, (maps[0], maps[0], maps[1])):
        cells = list(bodies[body])
        cells[start:start + len(NAMES[0])] = [mapping[letter] for letter in NAMES[0]]
        cells[second_start:end] = [mapping[letter] for letter in NAMES[1]]
        bodies[body] = tuple(cells)

    positive = scan(bodies, NAMES)
    target_idx = MENU.index(PLANT_SETTING)
    target = positive[target_idx]
    assert [body for body, flags in target["trials"].items() if flags[-1]] == ["E1", "W1", "E2"]
    assert sum(len(row["witnesses"]) for row in positive) == 1
    assert target["witnesses"][0]["bodies"] == ("E1", "W1")
    assert target["witnesses"][0]["map"] == maps[0]

    change_at = second_start + NAMES[1].index("I")
    original = bodies["W1"][change_at]
    corrupted = dict(bodies)
    corrupted["W1"] = bodies["W1"][:change_at] + (reserved,) + bodies["W1"][change_at + 1:]
    negative = scan(corrupted, NAMES)
    assert negative[target_idx]["trials"]["W1"] == [True, True, False, False]
    assert [body for body, flags in negative[target_idx]["trials"].items() if flags[-1]] == ["E1", "E2"]
    assert all(not row["witnesses"] for row in negative)
    return {
        "positive": target,
        "corrupted": negative[target_idx],
        "corruption": {"body": "W1", "offset": change_at, "letter": "I", "from": original, "to": reserved},
    }


def ll_check(bodies, eye):
    """Record the literal obstruction separately from the map fit."""
    checks = []
    for row in eye:
        order, start, gap = row["setting"]
        ll_start = start + (len(NAMES[1]) + gap if order else 0) + NAMES[0].index("LL")
        checks.append({
            "offsets": [ll_start, ll_start + 1],
            "glyphs": {body: cells[ll_start:ll_start + 2] for body, cells in bodies.items()},
        })
    return checks


def run_nulls(bodies):
    rng = random.Random(NULL_SEED)
    draws = []
    for _ in range(NULL_DRAWS):
        shuffled = []
        for name in NAMES:
            letters = list(name)
            rng.shuffle(letters)
            shuffled.append("".join(letters))
        rows = scan(bodies, shuffled)
        shared = [len(row["witnesses"]) for row in rows]
        draws.append({
            "names": shuffled,
            "adjacent_repeat": any(
                a == b for name in shuffled for a, b in zip(name, name[1:])
            ),
            "local_counts": [sum(flags[-1] for flags in row["trials"].values()) for row in rows],
            "shared_counts": shared,
            "max_shared": max(shared),
        })
    return draws


def main():
    start_clock = time.perf_counter()
    plants = run_plants()
    raw = INPUT.read_bytes()
    bodies = load_eyes(raw)
    eye = scan(bodies, NAMES)
    double_l = ll_check(bodies, eye)
    draws = run_nulls(bodies)
    observed = max(len(row["witnesses"]) for row in eye)
    tail = 1 + sum(draw["max_shared"] >= observed for draw in draws)
    packet_count = 1 + 2 + len(draws)
    receipt = {
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "python": sys.version.split()[0],
        "names": NAMES,
        "body_order": BODY_NAMES,
        "body_lengths": {body: len(cells) for body, cells in bodies.items()},
        "menu": MENU,
        "menu_columns": ["first_name_index", "start", "gap"],
        "trial_flags": ["first_name", "second_name", "trained_agreement", "whole_pair"],
        "plant_seed": PLANT_SEED,
        "null_seed": NULL_SEED,
        "plants": plants,
        "eye": eye,
        "literal_double_l_by_setting": double_l,
        "adjacent_doubles_first_48": {
            body: sum(a == b for a, b in zip(cells[:47], cells[1:48]))
            for body, cells in bodies.items()
        },
        "null_draws": draws,
        "eye_max_shared": observed,
        "inclusive_tail": [tail, 1 + len(draws)],
        "independently_checked_local": packet_count * len(MENU) * len(BODY_NAMES),
        "independently_checked_cross_body": packet_count * len(MENU) * len(BODY_PAIRS),
        "seconds": time.perf_counter() - start_clock,
    }
    OUTPUT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("eye_max_shared", "inclusive_tail", "seconds")}))


if __name__ == "__main__":
    main()
