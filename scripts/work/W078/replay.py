"""Rebuild Eye glyphs physically and replay W078 with pairwise constraints."""

import hashlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, load, triangles

DIRECTORY = ROOT / "results/work/W078"
PIECES = (
    "Here I'm safe. I am safe. I left the others behind.",
    "And I have locked my research so that only those with real understanding can reach it.",
)


def physical_bodies():
    messages = load()
    result = {}
    for name in NAMES:
        message = messages[name]
        glyphs = [triangle["value"] for triangle in triangles(message["rows"])]
        assert glyphs == message["values"] and glyphs[1] == 66
        result[name[0].upper() + name[-1]] = glyphs[1:]
    return result


def replay_window(quote, window, start, split):
    failure = None
    for right in range(len(quote)):
        for left in range(right % 2, right, 2):
            same_letter = quote[left] == quote[right]
            same_glyph = window[left] == window[right]
            if same_letter != same_glyph:
                failure = {
                    "phase": (start + right) % 2, "indices": [left, right],
                    "letters": quote[left] + quote[right], "glyphs": [window[left], window[right]],
                    "kind": ("equal letters have different glyphs" if same_letter
                             else "different letters have equal glyphs"),
                }
                break
        if failure is not None:
            break
    prefix_exact = failure is None or failure["indices"][1] >= split
    counts, correct, distinct = [0, 0], [0, 0], [set(), set()]
    if prefix_exact:
        for i in range(split, len(quote)):
            training = next((j for j in range(i % 2, split, 2) if quote[j] == quote[i]), None)
            if training is not None:
                phase = (start + i) % 2
                counts[phase] += 1
                correct[phase] += window[i] == window[training]
                distinct[phase].add(quote[i])
    qualifies = failure is None and min(counts) >= 6 and correct == counts
    if qualifies:
        reencrypted = [window[next(j for j in range(i % 2, i + 1, 2) if quote[j] == letter)]
                       for i, letter in enumerate(quote)]
        assert reencrypted == window
    return {
        "prefix_exact": prefix_exact, "full_exact": failure is None, "qualifies": qualifies,
        "predictions": counts, "correct": correct, "distinct_predicted_letters": list(map(len, distinct)),
        "first_conflict": failure,
    }


def replay_scan(quote, split, bodies):
    return [
        {"body": name, "start": start, **replay_window(quote, body[start:start + len(quote)], start, split)}
        for name, body in bodies.items()
        for start in (0, 9, 24)
        if start + len(quote) <= len(body)
    ]


def shuffle_pieces(rng, prefix, suffix):
    parts = []
    for base, piece in ((0, prefix), (len(prefix), suffix)):
        chars = list(piece)
        for parity in range(2):
            offset = (base + parity) % 2
            original = list(piece[offset::2])
            permuted = original.copy()
            rng.shuffle(permuted)
            assert Counter(original) == Counter(permuted)
            chars[offset::2] = permuted
        parts.append("".join(chars))
    return "".join(parts)


def main():
    started = perf_counter()
    receipt = json.loads((DIRECTORY / "screen.json").read_text(encoding="utf-8"))
    prefix, suffix = (re.sub("[^A-Z]", "", piece.upper()) for piece in PIECES)
    assert (prefix, suffix) == (receipt["prefix"], receipt["suffix"])
    quote, split = prefix + suffix, len(prefix)

    eyes = physical_bodies()
    assert {name: len(body) for name, body in eyes.items()} == receipt["lengths"]
    assert {name: hashlib.sha256(bytes(body)).hexdigest() for name, body in eyes.items()} == receipt["eye_body_sha256"]
    eye = replay_scan(quote, split, eyes)
    assert eye == receipt["eye"]
    assert [[row["body"], row["start"]] for row in eye] == receipt["menu"]

    plant = receipt["plant_bodies"]
    assert {name: len(body) for name, body in plant.items()} == receipt["lengths"]
    assert replay_scan(quote, split, plant) == receipt["plant"]
    patch = receipt["patch"]
    name, i = patch["body"], patch["body_index"]
    start = i - patch["quote_index"]
    assert (name, start) == ("E3", 9) and i % 2 == patch["phase"]
    encoded = plant[name][start:start + len(quote)]
    cross_overlap = {encoded[j] for j in range(0, len(quote), 2)
                     for k in range(1, len(quote), 2) if encoded[j] == encoded[k] and quote[j] != quote[k]}
    assert sorted(cross_overlap) == receipt["plant_metadata"]["cross_phase_different_letter_glyphs"]
    assert cross_overlap and encoded[21] != encoded[22] and quote[21:23] == "TT"
    assert patch["quote_index"] == max(k for k in range(split, len(quote)) if quote[k] in quote[k % 2:split:2])
    assert patch["new_glyph"] == min(set(range(83)) - set(encoded) - {plant[name][i - 1], plant[name][i + 1]})
    assert patch["old_glyph"] == plant[name][i] != patch["new_glyph"]
    damaged = {**plant, name: plant[name][:i] + [patch["new_glyph"]] + plant[name][i + 1:]}
    assert replay_scan(quote, split, damaged) == receipt["fault"]
    for packet in (plant, damaged):
        assert all(a != b for body in packet.values() for a, b in zip(body, body[1:]))
    assert sum(row["qualifies"] for row in receipt["plant"]) == 1
    assert sum(row["qualifies"] for row in receipt["fault"]) == 0

    rng = random.Random(78002)
    assert receipt["null_seed"] == 78002 and len(receipt["null"]) == 199
    observed = sum(row["qualifies"] for row in eye)
    at_least = 0
    for wanted in receipt["null"]:
        shuffled = shuffle_pieces(rng, prefix, suffix)
        rows = replay_scan(shuffled, split, eyes)
        actual = {field: sum(row[field] for row in rows) for field in wanted}
        assert actual == wanted
        at_least += actual["qualifies"] >= observed
    assert at_least == receipt["null_at_least_observed"]
    assert (at_least + 1) / 200 == receipt["inclusive_tail"]

    result = {
        "eye_body_glyphs": sum(map(len, eyes.values())), "eye_windows": len(eye),
        "plant_and_fault_windows": len(receipt["plant"]) + len(receipt["fault"]),
        "null_windows": len(receipt["null"]) * len(eye), "inclusive_tail": receipt["inclusive_tail"],
        "runtime_seconds": perf_counter() - started,
    }
    (DIRECTORY / "replay.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
