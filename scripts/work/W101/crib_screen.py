#!/usr/bin/env python3
"""Check two fixed Genoese act openings and held-out person names."""

import hashlib
import json
import random
import string
import sys
import time
from collections import Counter
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W014"))
from replay_rank_template import BODY_NAMES, load_eyes
from corpus import NAMES, triangles

CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
RESULT = ROOT / "results/work/W101/crib.json"
STARTS = (0, 1, 4, 8)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LITERALS = (
    ("Carta aufersionis que fecerunt Rainaldus et", "Aubertus"),
    ("Ego Faciolus de Mari confiteor tibi", "Nicolao Anioino"),
)
MENU = tuple(product(range(len(LITERALS)), STARTS, BODY_NAMES))
PAIRS = tuple((left, right) for left, right in combinations(MENU, 2) if left[2] != right[2])
PLANTS = (
    (101226690, (0, 0, "E1"), (1, 8, "W1")),
    (101226691, (0, 1, "E2"), (0, 4, "W2")),
    (101226692, (1, 8, "E4"), (1, 0, "E5")),
)
NULL_DRAWS = 399
NULL_SEED = 2026120310122669


def normalize(fields):
    return tuple("".join(char for char in text.upper() if char in string.ascii_uppercase) for text in fields)


def window(bodies, fields, placement):
    formula, start, body = placement
    head, name = fields[formula]
    glyphs = bodies[body][start:start + len(head) + len(name)]
    assert len(glyphs) == len(head) + len(name)
    return head, name, tuple((body, start + i, letter, glyph) for i, (letter, glyph) in enumerate(zip(head + name, glyphs)))


def extend(cells, forward, inverse):
    """Store the first cell for each assignment and report the first conflict."""
    for cell in cells:
        _, _, letter, glyph = cell
        old_letter = forward.get(letter, cell)
        old_glyph = inverse.get(glyph, cell)
        if old_letter[3] != glyph:
            return ("forward", old_letter, cell)
        if old_glyph[2] != letter:
            return ("inverse", old_glyph, cell)
        forward.setdefault(letter, cell)
        inverse.setdefault(glyph, cell)
    return None


def checked_map(cells, forward, inverse):
    mapping = {letter: cell[3] for letter, cell in forward.items()}
    decoder = {glyph: cell[2] for glyph, cell in inverse.items()}
    assert tuple(mapping[cell[2]] for cell in cells) == tuple(cell[3] for cell in cells)
    assert tuple(decoder[cell[3]] for cell in cells) == tuple(cell[2] for cell in cells)
    return mapping


def screen_window(bodies, fields, placement):
    head, _, cells = window(bodies, fields, placement)
    forward, inverse = {}, {}
    head_cells = cells[:len(head)]
    name_cells = cells[len(head):]
    conflict = extend(head_cells, forward, inverse)
    if conflict is not None:
        return {"stage": "head_conflict", "conflict": conflict, "predictions": ()}
    predictions = tuple((forward[cell[2]], cell) for cell in name_cells if cell[2] in forward)
    conflict = extend(name_cells, forward, inverse)
    if conflict is not None:
        return {"stage": "name_conflict", "conflict": conflict, "predictions": predictions}
    mapping = checked_map(cells, forward, inverse)
    return {"stage": "candidate" if len(predictions) >= 3 else "few_predictions",
            "map": mapping, "predictions": predictions, "cells": cells}


def scan(bodies, fields):
    rows = {placement: screen_window(bodies, fields, placement) for placement in MENU}
    pair_rows = {}
    for left, right in PAIRS:
        if rows[left]["stage"] != "candidate" or rows[right]["stage"] != "candidate":
            continue
        cells = rows[left]["cells"] + rows[right]["cells"]
        forward, inverse = {}, {}
        conflict = extend(cells, forward, inverse)
        if conflict is None:
            pair_rows[left, right] = {"map": checked_map(cells, forward, inverse), "cells": len(cells)}
        else:
            pair_rows[left, right] = {"conflict": conflict}
    return rows, pair_rows


def brute_conflict(cells):
    """Test ordered pairs of cells without building forward or inverse maps."""
    for position, cell in enumerate(cells):
        old = cells[:position]
        for prior in old:
            if prior[2] == cell[2] and prior[3] != cell[3]:
                return ("forward", prior, cell)
        for prior in old:
            if prior[3] == cell[3] and prior[2] != cell[2]:
                return ("inverse", prior, cell)
    return None


def verify(bodies, fields, rows, pair_rows):
    accepted = {}
    for (formula, start, body), row in rows.items():
        head, name = fields[formula]
        placement = formula, start, body
        cells = tuple((body, i, letter, bodies[body][i]) for i, letter in enumerate(head + name, start))
        conflict = brute_conflict(cells)
        if conflict is not None and conflict[2][1] < start + len(head):
            assert row == {"stage": "head_conflict", "conflict": conflict, "predictions": ()}
            continue
        predictions = tuple((cells[head.index(cell[2])], cell) for cell in cells[len(head):] if cell[2] in head)
        assert row["predictions"] == predictions
        if conflict is not None:
            assert row["stage"] == "name_conflict" and row["conflict"] == conflict
            continue
        if len(predictions) < 3:
            assert row["stage"] == "few_predictions"
        else:
            assert row["stage"] == "candidate"
            accepted[placement] = cells
        assert row["cells"] == cells and row["map"] == {cell[2]: cell[3] for cell in cells}
    eligible = set()
    for left, right in combinations(accepted, 2):
        if left[2] == right[2]:
            continue
        eligible.add((left, right))
        cells = accepted[left] + accepted[right]
        conflict = brute_conflict(cells)
        if conflict is not None:
            assert pair_rows[left, right] == {"conflict": conflict}
        else:
            assert pair_rows[left, right] == {"map": {cell[2]: cell[3] for cell in cells}, "cells": len(cells)}
    assert eligible == set(pair_rows)


def run_checked(bodies, fields):
    rows, pair_rows = scan(bodies, fields)
    verify(bodies, fields, rows, pair_rows)
    return rows, pair_rows


def summarize(rows, pairs):
    stages = [dict(Counter(row["stage"] for key, row in rows.items() if key[0] == formula)) for formula in (0, 1)]
    counts = Counter("same" if left[0] == right[0] else "mixed" for (left, right), row in pairs.items() if "map" in row)
    return {"stages": stages, "same_pairs": counts["same"], "mixed_pairs": counts["mixed"],
            "score": sum(counts.values())}


def serialize(rows, pairs):
    return {
        "totals": summarize(rows, pairs),
        "locals": [{"placement": placement, **row} for placement, row in rows.items()],
        "pairs": [{"placements": placements, **row} for placements, row in pairs.items()],
    }


def make_plant(fields, seed, placements):
    rng = random.Random(seed)
    chart = dict(zip(string.ascii_uppercase, rng.sample(range(83), 26)))
    out_of_chart = sorted(set(range(83)) - set(chart.values()))
    reserved = out_of_chart.pop(0)
    packet = {}
    for body, length in zip(BODY_NAMES, LENGTHS):
        cells = []
        for _ in range(length):
            maybe_last = cells[-1:]
            cells.append(rng.choice([glyph for glyph in out_of_chart if glyph not in maybe_last]))
        packet[body] = tuple(cells)
    for formula, start, body in placements:
        literal = "".join(fields[formula])
        glyphs = tuple(chart[letter] for letter in literal)
        cells = packet[body]
        packet[body] = cells[:start] + glyphs + cells[start + len(glyphs):]
    return packet, chart, reserved


def qualify_controls(fields):
    results = []
    for seed, left, right in PLANTS:
        pair = tuple(sorted((left, right), key=MENU.index))
        packet, chart, reserved = make_plant(fields, seed, (left, right))
        positive, pos_pairs = run_checked(packet, fields)
        assert {k for k, row in positive.items() if row["stage"] == "candidate"} == {left, right}
        assert set(pos_pairs) == {pair}
        letters = set("".join(fields[left[0]] + fields[right[0]]))
        assert pos_pairs[pair]["map"] == {letter: chart[letter] for letter in letters}

        source, target = positive[right]["predictions"][0]
        body, offset, _, _ = target
        cells = packet[body]
        wrong_name = {**packet, body: cells[:offset] + (reserved,) + cells[offset + 1:]}
        wrong_rows, wrong_pairs = run_checked(wrong_name, fields)
        wrong_target = (body, offset, target[2], reserved)
        assert wrong_rows[right]["conflict"] == ("forward", source, wrong_target)
        assert [k for k, row in wrong_rows.items() if row["stage"] == "candidate"] == [left]
        assert not wrong_pairs

        renamed = {**packet, body: tuple((glyph + 1) % 83 for glyph in cells)}
        renamed_rows, renamed_pairs = run_checked(renamed, fields)
        assert {k for k, row in renamed_rows.items() if row["stage"] == "candidate"} == {left, right}
        assert set(renamed_pairs) == {pair} and "conflict" in renamed_pairs[pair]
        results.append({"seed": seed, "placements": (left, right), "supplied_chart": chart,
                        "positive": [positive[left], positive[right], pos_pairs[pair]],
                        "wrong_name": wrong_rows[right], "renamed": renamed_pairs[pair],
                        "arm_counts": [summarize(rows, pairs) for rows, pairs in
                                       ((positive, pos_pairs), (wrong_rows, wrong_pairs), (renamed_rows, renamed_pairs))]})
    return results


def shuffle_fields(rng):
    fields = []
    for parts in LITERALS:
        shuffled_parts = []
        for field in parts:
            shuffled_words = []
            for word in field.upper().split():
                letters = list(word)
                rng.shuffle(letters)
                shuffled_words.append("".join(letters))
            shuffled_parts.append(" ".join(shuffled_words))
        fields.append(tuple(shuffled_parts))
    return tuple(fields)


def read_eyes():
    raw_csv, raw_json = CSV.read_bytes(), JSON.read_bytes()
    csv = load_eyes(raw_csv)
    messages = json.loads(raw_json)["messages"]
    physical = {}
    for label, name in zip(BODY_NAMES, NAMES):
        values = tuple(trigram["value"] for trigram in triangles(messages[name]["rows"]))
        assert values == tuple(messages[name]["values"])
        physical[label] = values[1:]
    assert physical == csv and tuple(map(len, csv.values())) == LENGTHS
    return csv, physical, {"trigrams.csv": hashlib.sha256(raw_csv).hexdigest(),
                           "messages.json": hashlib.sha256(raw_json).hexdigest()}


def main():
    begin = time.perf_counter()
    fields = tuple(normalize(parts) for parts in LITERALS)
    assert len(MENU) == 72 and len(PAIRS) == 2304
    plants = qualify_controls(fields)
    csv, physical, hashes = read_eyes()
    eye = scan(csv, fields)
    verify(physical, fields, *eye)
    selected = serialize(*eye)
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(NULL_DRAWS):
        words = shuffle_fields(rng)
        shuffled_fields = tuple(normalize(parts) for parts in words)
        shuffled = scan(csv, shuffled_fields)
        verify(physical, shuffled_fields, *shuffled)
        nulls.append({"fields": words, **summarize(*shuffled)})
    observed = selected["totals"]["score"]
    receipt = {"inputs_sha256": hashes, "python": sys.version.split()[0], "literals": LITERALS,
               "normalized": fields, "starts": STARTS, "body_lengths": dict(zip(BODY_NAMES, LENGTHS)),
               "placements": len(MENU), "pair_comparisons": len(PAIRS), "controls": plants,
               "eye": selected, "null_seed": NULL_SEED, "nulls": nulls,
               "inclusive_tail": [1 + sum(draw["score"] >= observed for draw in nulls), 1 + NULL_DRAWS],
               "seconds": time.perf_counter() - begin}
    RESULT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"eye": selected["totals"], "null_scores": Counter(draw["score"] for draw in nulls),
                      "inclusive_tail": receipt["inclusive_tail"], "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
