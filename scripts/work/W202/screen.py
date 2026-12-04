"""The eight fixed issuer-and-issue checks, plants, and whole-menu quote null."""

from collections import Counter
import csv
from itertools import product
import json
from random import Random
from time import perf_counter

import replay


ROOT = replay.ROOT
RESULTS = ROOT / "results/work/W202"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
MOD = 83
SEED = 20261203202
ISSUER = "EPISCOPUS SERVUS SERVORUM DEI"
ISSUES = ("IN PERPETUUM", "SALUTEM ET APOSTOLICAM BENEDICTIONEM")
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
NULLS = 399
MENU = tuple(product((0, 1), (0, 1), (0, 1)))


def normalize(text):
    return "".join(letter for letter in text.upper() if letter in LETTERS)


HEAD = normalize(ISSUER)
TAILS = tuple(map(normalize, ISSUES))
ALPHABET = tuple(range(MOD))


def read_eyes():
    packets = {name: [] for name in replay.NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            values = packets[row["message"]]
            assert int(row["index"]) == len(values)
            value = int(row["value"])
            assert value == int(row["digits_base5"], 5)
            values.append(value)
    raw = tuple(tuple(values) for values in packets.values())
    assert raw == replay.physical_packets()
    bodies = tuple(values[1:] for values in raw)
    assert tuple(map(len, bodies)) == LENGTHS
    assert all(body[0] == 66 for body in bodies)
    alphabet = tuple(sorted(set().union(*bodies)))
    assert len(alphabet) == MOD
    return bodies, alphabet


def bind(text, ids, begin, end, forward, reverse):
    for j in range(begin, end):
        letter, slot = text[j], ids[j]
        if letter in forward and ids[forward[letter]] != slot:
            return forward[letter], j
        if slot in reverse and text[reverse[slot]] != letter:
            return reverse[slot], j
        forward.setdefault(letter, j)
        reverse.setdefault(slot, j)
    return None


def grade(body, alphabet, ranks, setting, head, tail):
    start, step, _ = setting
    text = head + tail
    boundary = len(head)
    observed = body[start : start + len(text)]
    assert len(observed) == len(text)
    ids = tuple((ranks[glyph] + step * (start + i)) % MOD for i, glyph in enumerate(observed))
    forward, reverse = {}, {}
    forecasts = []
    novel = [(start + i, text[i]) for i in range(boundary, len(text)) if text[i] not in head]

    conflict = bind(text, ids, 0, boundary, forward, reverse)
    stage = "issuer"
    if conflict is None:
        for i in range(boundary, len(text)):
            if text[i] in forward:
                expected = alphabet[(ids[forward[text[i]]] - step * (start + i)) % MOD]
                forecasts.append((start + i, text[i], expected, observed[i]))
        mismatch = next((pos - start for pos, _, expected, seen in forecasts if expected != seen), None)
        if mismatch is not None:
            stage = "forecast"
            conflict = forward[text[mismatch]], mismatch
        else:
            conflict = bind(text, ids, boundary, len(text), forward, reverse)
            stage = "compatible" if conflict is None else "full_span"

    certificate = None
    if conflict is not None:
        i, j = conflict
        certificate = {
            "body_cells": [start + i, start + j],
            "raw_indices": [start + i + 1, start + j + 1],
            "letters": [text[i], text[j]],
            "raw_glyphs": [observed[i], observed[j]],
            "corrected_ranks": [ids[i], ids[j]],
        }
    return {
        "stage": stage,
        "conflict": certificate,
        "forecasts": forecasts,
        "novel": novel,
    }


def menu_scan(bodies, alphabet, head, issues):
    ranks = {glyph: rank for rank, glyph in enumerate(alphabet)}
    cycles = {step: replay.clock_rows(alphabet, max(map(len, bodies)), step) for step in (0, 1)}
    outputs = []
    for setting in MENU:
        start, step, issue = setting
        tail = issues[issue]
        end = start + len(head + tail)
        rows = [grade(body, alphabet, ranks, setting, head, tail) for body in bodies]
        for body, row in zip(bodies, rows):
            replay.verify_row(head + tail, len(head), start, body, cycles[step], row)
        branches, evidence = {}, {}
        for i, row in enumerate(rows):
            if row["stage"] == "compatible" and len(row["forecasts"]) >= 5:
                key = bodies[i][:end]
                branches.setdefault(key, []).append(PANELS[i])
                trace = tuple((pos, glyph) for pos, _, glyph, _ in row["forecasts"])
                evidence.setdefault(trace, [])
                if key not in evidence[trace]:
                    evidence[trace].append(key)
        assert (len(branches), len(evidence)) == replay.branch_count(rows, bodies, end)
        outputs.append({
            "setting": setting,
            "counts": dict(Counter(row["stage"] for row in rows)),
            "branches": list(branches.values()),
            "forecast_classes": [[branches[key] for key in keys] for keys in evidence.values()],
            "score": len(evidence),
            "panels": dict(zip(PANELS, rows)),
        })
    return outputs


def plant(setting, repetition, seed):
    start, step, issue = setting
    rng = Random(seed)
    source = HEAD + TAILS[issue]
    first = tuple(dict.fromkeys(source[:5]))
    charts, prefixes, forecasts = [], [], []
    for branch in range(2):
        for attempt in range(1024):
            fixed = {letter: charts[0][letter] for letter in first} if branch else {}
            unassigned = sorted(set(ALPHABET) - set(fixed.values()))
            rng.shuffle(unassigned)
            chart = dict(fixed)
            chart.update(zip((letter for letter in LETTERS if letter not in fixed), unassigned))
            encoded = tuple((chart[letter] - step * (start + i)) % MOD for i, letter in enumerate(source))
            if step and any(a == b for a, b in zip(encoded, encoded[1:])):
                continue
            trace = tuple(encoded[i] for i in range(len(HEAD), len(source)) if source[i] in HEAD)
            if branch and trace == forecasts[0]:
                continue
            charts.append(chart)
            prefixes.append(encoded)
            forecasts.append(trace)
            break
        else:
            raise RuntimeError("Plant chart cap")
    if start:
        starter = rng.choice([glyph for glyph in ALPHABET if glyph not in {p[0] for p in prefixes}])
        prefixes = [(starter,) + p for p in prefixes]
    assignments = {i: branch for i, branch in zip(
        (repetition, repetition + 1, repetition + 3, repetition + 4), (0, 0, 1, 1)
    )}
    bodies = []
    for i, length in enumerate(LENGTHS):
        prefix = prefixes[assignments[i]] if i in assignments else ()
        bodies.append(prefix + tuple(rng.randrange(MOD) for _ in range(length - len(prefix))))
    return tuple(bodies), assignments, charts


def shuffled(rng, text):
    letters = list(text)
    rng.shuffle(letters)
    assert Counter(letters) == Counter(text)
    return "".join(letters)


def maximum(menu):
    return max(row["score"] for row in menu)


def main():
    clock = perf_counter()
    plants = []
    for s, setting in enumerate(MENU):
        for k in range(3):
            seed = SEED + 1 + 3 * s + k
            bodies, assignments, charts = plant(setting, k, seed)
            menu = menu_scan(bodies, ALPHABET, HEAD, TAILS)
            row = menu[s]
            groups = [[PANELS[i] for i, v in assignments.items() if v == branch] for branch in (0, 1)]
            assert row["branches"] == groups and row["score"] == 2
            start, step, issue = setting
            source = HEAD + TAILS[issue]
            physical = replay.clock_rows(ALPHABET, max(LENGTHS), step)
            for i, branch in assignments.items():
                reencryption = tuple(physical[start + j][charts[branch][letter]] for j, letter in enumerate(source))
                assert reencryption == bodies[i][start : start + len(source)]
            plants.append({"seed": seed, "setting": setting, "branches": groups, "score": row["score"],
                           "menu_scores": [arm["score"] for arm in menu]})
    eyes, alphabet = read_eyes()
    observed = menu_scan(eyes, alphabet, HEAD, TAILS)
    score = maximum(observed)

    rng = Random(SEED)
    null_scores = []
    for _ in range(NULLS):
        head = shuffled(rng, HEAD)
        issues = tuple(shuffled(rng, issue) for issue in TAILS)
        null_scores.append(maximum(menu_scan(eyes, alphabet, head, issues)))
    upper = 1 + sum(n >= score for n in null_scores)
    output = {
        "head": HEAD,
        "issues": TAILS,
        "alphabet": alphabet,
        "lengths": LENGTHS,
        "seed": SEED,
        "plants": plants,
        "eye_menu": observed,
        "eye_score": score,
        "null_scores": null_scores,
        "p_numerator": upper,
        "p_denominator": NULLS + 1,
        "elapsed_seconds": perf_counter() - clock,
    }
    (RESULTS / "screen.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: output[key] for key in ("eye_score", "p_numerator", "p_denominator",
                                                  "elapsed_seconds")}))
    print("plants:", len(plants))
    for row in observed:
        print(row["setting"], row["counts"], row["score"])
    print("null maxima:", dict(Counter(null_scores)))


if __name__ == "__main__":
    main()
