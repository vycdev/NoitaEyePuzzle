"""Replay W042 from physical rows and compare equality relations directly."""

import json
import random
import re
import sys
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, load, triangles

DIRECTORY = ROOT / "results/work/W042"
PREFIX = "Here I'm safe. I am safe. I left the others behind."
SUFFIX = "And I have locked my research so that only those with real understanding can reach it."


def pattern(sequence):
    return tuple(sequence.index(value) for value in sequence)


def verify_rows(rows, bodies, prefix, quote):
    menu = [(name, start) for name, body in bodies.items() for start in (0, 9, 24)
            if start + len(quote) <= len(body)]
    assert [(row["body"], row["start"]) for row in rows] == menu
    for row in rows:
        start = row["start"]
        glyphs = bodies[row["body"]][start:start + len(quote)]
        failure = next(((a, b) for b in range(len(quote)) for a in range(b)
                        if (quote[a] == quote[b]) != (glyphs[a] == glyphs[b])), None)
        assert row["prefix_exact"] == (failure is None or failure[1] >= len(prefix))
        assert row["full_exact"] == (failure is None)
        if failure is not None:
            a, b = failure
            assert row["first_conflict"] == {
                "indices": [a, b], "letters": quote[a] + quote[b],
                "glyphs": [glyphs[a], glyphs[b]],
                "kind": ("equal letters have different glyphs" if quote[a] == quote[b]
                         else "different letters have equal glyphs"),
            }
        predictions = [(i, glyphs[prefix.index(letter)])
                       for i, letter in enumerate(quote[len(prefix):], len(prefix))
                       if row["prefix_exact"] and letter in prefix]
        correct = sum(glyphs[i] == expected for i, expected in predictions)
        assert (len(predictions), correct) == (row["predictions"], row["correct"])
        assert row["qualifies"] == (failure is None and correct == len(predictions) >= 6)
        if row["qualifies"]:
            assert [glyphs[quote.index(letter)] for letter in quote] == glyphs
        if "left_the_glyphs" in row:
            assert row["left_the_glyphs"] == glyphs[21:23]


def main():
    started = perf_counter()
    receipt = json.loads((DIRECTORY / "screen.json").read_text(encoding="utf-8"))
    prefix, suffix = (re.sub(r"[^A-Z]", "", piece.upper()) for piece in (PREFIX, SUFFIX))
    assert (prefix, suffix) == (receipt["prefix"], receipt["suffix"])
    quote = prefix + suffix
    assert quote[21:23] == "TT"
    messages = load()
    eyes = {}
    for name in NAMES:
        message = messages[name]
        values = [triangle["value"] for triangle in triangles(message["rows"])]
        assert values == message["values"] and values[1] == 66
        eyes[name[0].upper() + name[-1]] = values[1:]
    assert {name: len(body) for name, body in eyes.items()} == receipt["lengths"]
    verify_rows(receipt["eye"], eyes, prefix, quote)

    plant = receipt["plant_bodies"]
    assert {name: len(body) for name, body in plant.items()} == receipt["lengths"]
    verify_rows(receipt["plant"], plant, prefix, quote)
    patch = receipt["patch"]
    name, i = patch["body"], patch["index"]
    assert plant[name][i] == patch["old_glyph"] != patch["new_glyph"]
    changed = {**plant, name: plant[name][:i] + [patch["new_glyph"]] + plant[name][i + 1:]}
    verify_rows(receipt["fault"], changed, prefix, quote)

    split = len(prefix)
    windows = [eyes[row["body"]][row["start"]:row["start"] + len(quote)] for row in receipt["eye"]]
    patterns = [(pattern(window[:split]), pattern(window)) for window in windows]
    rng = random.Random(42002)
    assert receipt["null_seed"] == 42002 and len(receipt["null"]) == 199
    for recorded in receipt["null"]:
        shuffled = []
        for piece in (prefix, suffix):
            chars = list(piece)
            rng.shuffle(chars)
            shuffled.append("".join(chars))
        null_prefix, null_suffix = shuffled
        null_full = null_prefix + null_suffix
        prefix_pattern, full_pattern = pattern(null_prefix), pattern(null_full)
        prefix_hits = sum(p == prefix_pattern for p, _ in patterns)
        full_hits = sum(f == full_pattern for _, f in patterns)
        qualifying = full_hits if sum(letter in null_prefix for letter in null_suffix) >= 6 else 0
        assert recorded == {"prefix_exact": prefix_hits, "full_exact": full_hits,
                            "qualifies": qualifying, "max": int(qualifying > 0)}

    assert receipt["eye_counts"] == {field: sum(row[field] for row in receipt["eye"])
                                     for field in ("prefix_exact", "full_exact", "qualifies")}
    observed = int(receipt["eye_counts"]["qualifies"] > 0)
    ge = sum(draw["max"] >= observed for draw in receipt["null"])
    assert observed == receipt["observed_max"] and ge == receipt["null_ge"]
    assert (1 + ge) / (1 + len(receipt["null"])) == receipt["inclusive_tail"]

    result = {"physical_body_glyphs": sum(map(len, eyes.values())),
              "eye_adjacent_repeats": sum(a == b for body in eyes.values()
                                          for a, b in zip(body, body[1:])),
              "eye_cells": len(receipt["eye"]),
              "control_cells": len(receipt["plant"]) + len(receipt["fault"]),
              "null_cells": len(windows) * len(receipt["null"]),
              "seconds": perf_counter() - started}
    (DIRECTORY / "replay.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
