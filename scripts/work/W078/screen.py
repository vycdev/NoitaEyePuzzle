"""Screen the W042 literal quote using distinct even and odd body charts."""

import hashlib
import json
import random
import sys
from pathlib import Path
from string import ascii_uppercase
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.work.W042.screen import LENGTHS, MENU, NAMES, PREFIX, SUFFIX, first_conflict, load_eyes

DIRECTORY = ROOT / "results/work/W078"
QUOTE = PREFIX + SUFFIX
GLYPHS = range(83)
PLANT_CELL = ("E3", 9)
PLANT_SEED = 78001
NULL_SEED = 78002
NULL_DRAWS = 199
SPLIT = len(PREFIX)


def phase_conflict(text, glyphs, start):
    conflicts = []
    for phase in (0, 1):
        offset = (phase - start) % 2
        conflict = first_conflict(text[offset::2], glyphs[offset::2])
        if conflict is not None:
            left, right = conflict["indices"]
            conflict["indices"] = [2 * left + offset, 2 * right + offset]
            conflicts.append({"phase": phase, **conflict})
    return min(conflicts, key=lambda row: row["indices"][::-1], default=None)


def check(quote, glyphs, start):
    prefix_conflict = phase_conflict(quote[:SPLIT], glyphs[:SPLIT], start)
    if prefix_conflict is not None:
        return {
            "prefix_exact": False, "full_exact": False, "qualifies": False,
            "predictions": [0, 0], "correct": [0, 0], "distinct_predicted_letters": [0, 0],
            "first_conflict": prefix_conflict,
        }

    counts, correct, distinct = [], [], []
    for phase in (0, 1):
        offset = (phase - start) % 2
        chart = dict(zip(quote[offset:SPLIT:2], glyphs[offset:SPLIT:2]))
        predictions = [(i, chart[quote[i]]) for i in range(SPLIT + (offset - SPLIT) % 2, len(quote), 2)
                       if quote[i] in chart]
        counts.append(len(predictions))
        correct.append(sum(glyphs[i] == expected for i, expected in predictions))
        distinct.append(len({quote[i] for i, _ in predictions}))

    conflict = phase_conflict(quote, glyphs, start)
    qualifies = conflict is None and min(counts) >= 6 and correct == counts
    if qualifies:
        chart = {((start + i) % 2, letter): glyph for i, (letter, glyph) in enumerate(zip(quote, glyphs))}
        assert [chart[(start + i) % 2, letter] for i, letter in enumerate(quote)] == list(glyphs)
    return {
        "prefix_exact": True, "full_exact": conflict is None, "qualifies": qualifies,
        "predictions": counts, "correct": correct, "distinct_predicted_letters": distinct,
        "first_conflict": conflict,
    }


def scan(quote, bodies):
    return [{"body": name, "start": start, **check(quote, bodies[name][start:start + len(quote)], start)}
            for name, start in MENU]


def counts(rows):
    return {field: sum(row[field] for row in rows) for field in ("prefix_exact", "full_exact", "qualifies")}


def no_doubles(glyphs):
    return all(a != b for a, b in zip(glyphs, glyphs[1:]))


def make_plant():
    rng = random.Random(PLANT_SEED)
    target, start = PLANT_CELL
    for attempt in range(1, 10001):
        charts = [dict(zip(ascii_uppercase, rng.sample(GLYPHS, len(ascii_uppercase)))) for _ in range(2)]
        encoded = [charts[(start + i) % 2][letter] for i, letter in enumerate(QUOTE)]
        even, odd = (dict(zip(encoded[p::2], QUOTE[p::2])) for p in (0, 1))
        cross_overlap = sorted(glyph for glyph in even.keys() & odd.keys() if even[glyph] != odd[glyph])
        if no_doubles(encoded) and cross_overlap:
            break
    else:
        raise RuntimeError("no qualifying no-double charts in the frozen generation cap")

    bodies = {}
    for name, length in zip(NAMES, LENGTHS):
        body = []
        for i in range(length):
            relative = i - start
            if name == target and 0 <= relative < len(encoded):
                body.append(encoded[relative])
                continue
            forbidden = set(body[-1:])
            if name == target and relative == -1:
                forbidden.add(encoded[0])
            body.append(rng.choice([glyph for glyph in GLYPHS if glyph not in forbidden]))
        assert no_doubles(body)
        bodies[name] = body

    quote_index = max(i for i in range(SPLIT, len(QUOTE)) if QUOTE[i] in PREFIX[i % 2::2])
    index = start + quote_index
    body = bodies[target]
    forbidden = set(encoded) | {body[index - 1], body[index + 1]}
    patch = {
        "body": target, "body_index": index, "quote_index": quote_index, "phase": index % 2,
        "old_glyph": body[index], "new_glyph": min(set(GLYPHS) - forbidden),
    }
    return bodies, patch, {"attempt": attempt, "cross_phase_different_letter_glyphs": cross_overlap}


def shuffle_quote(rng):
    permuted = list(QUOTE)
    for low, high in ((0, SPLIT), (SPLIT, len(QUOTE))):
        for parity in (0, 1):
            indices = range(low + (parity - low) % 2, high, 2)
            letters = [QUOTE[i] for i in indices]
            rng.shuffle(letters)
            for i, letter in zip(indices, letters):
                permuted[i] = letter
    return "".join(permuted)


def main():
    started = perf_counter()
    assert len(MENU) == 12 and len(PREFIX) == 37 and len(QUOTE) == 107
    plant, patch, plant_metadata = make_plant()
    target, index = patch["body"], patch["body_index"]
    fault = {**plant, target: plant[target].copy()}
    fault[target][index] = patch["new_glyph"]
    assert no_doubles(fault[target])
    plant_rows, fault_rows = scan(QUOTE, plant), scan(QUOTE, fault)
    true_cell = MENU.index(PLANT_CELL)
    original, damaged = plant_rows[true_cell], fault_rows[true_cell]
    assert original["qualifies"] and counts(plant_rows)["qualifies"] == 1
    assert damaged["prefix_exact"] and not damaged["full_exact"] and counts(fault_rows)["qualifies"] == 0
    assert damaged["predictions"] == original["predictions"]
    expected_correct = original["correct"].copy()
    expected_correct[patch["phase"]] -= 1
    assert damaged["correct"] == expected_correct

    eyes = load_eyes()
    eye_rows = scan(QUOTE, eyes)
    rng = random.Random(NULL_SEED)
    null = [counts(scan(shuffle_quote(rng), eyes)) for _ in range(NULL_DRAWS)]
    observed = counts(eye_rows)["qualifies"]
    at_least = sum(draw["qualifies"] >= observed for draw in null)
    result = {
        "prefix": PREFIX, "suffix": SUFFIX, "menu": MENU, "lengths": dict(zip(NAMES, LENGTHS)),
        "eye_body_sha256": {name: hashlib.sha256(bytes(body)).hexdigest() for name, body in eyes.items()},
        "plant_seed": PLANT_SEED, "null_seed": NULL_SEED, "plant_metadata": plant_metadata,
        "eye": eye_rows, "plant": plant_rows, "fault": fault_rows, "plant_bodies": plant, "patch": patch,
        "null": null, "null_at_least_observed": at_least, "inclusive_tail": (1 + at_least) / (1 + NULL_DRAWS),
        "runtime_seconds": perf_counter() - started,
    }
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    (DIRECTORY / "screen.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "eyes": counts(eye_rows), "plant": counts(plant_rows), "fault": counts(fault_rows),
        "null_total": {field: sum(draw[field] for draw in null) for field in null[0]},
        "inclusive_tail": result["inclusive_tail"], "runtime_seconds": result["runtime_seconds"],
    }, indent=2))


if __name__ == "__main__":
    main()
