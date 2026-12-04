"""Screen the two fixed W001 clauses under W218's vertical-pair model."""

import csv
import hashlib
import itertools
import json
import random
import string
import sys
import time
from collections import Counter
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import corpus


TRACTS = ("east4", "east1")
LITERALS = (
    "There is no good that can",
    "Sublime that which is the lowest, and make that which is the highest, the lowest",
)
QUOTES = tuple("".join(c for c in text.upper() if c in string.ascii_uppercase)
               for text in LITERALS)
PRIMARY = tuple(itertools.product(range(4, 11), (False, True)))
MENU = PRIMARY + ((1, False), (1, True))
PLANT_SEED = 218120401
NULL_SEED = 218120402
NULL_COUNT = 399
NOTE = ROOT / "notes/work/WORK_W218.md"


class Cell(NamedTuple):
    pair: str
    glyph: int
    source_indices: tuple
    body_index: int
    training: bool


def layout(quote, width, reverse, suffix, ragged=False):
    """Return pairs with source indices, and the complete-block training mask."""
    retained = len(quote) // (2 * width) * (2 * width)
    remainder = len(quote) - retained
    first = remainder if suffix else 0
    blocks = [(start, width, start == first)
              for start in range(first, first + retained, 2 * width)]
    if ragged and remainder:
        assert remainder % 2 == 0
        edge = (0 if suffix else retained, remainder // 2, False)
        blocks = [edge] + blocks if suffix else blocks + [edge]
    cells = []
    for start, row_width, training in blocks:
        top = range(start, start + row_width)
        bottom = range(start + row_width, start + 2 * row_width)
        for i, j in zip(top, bottom):
            indices = (j, i) if reverse else (i, j)
            cells.append(("".join(quote[k] for k in indices), indices, training))
    return cells


def replay_layout(quote, width, reverse, suffix):
    """Rebuild the complete-block layout by visiting offsets from the anchor."""
    rows = len(quote) // (2 * width)
    output = []
    for row in range(rows):
        if suffix:
            row_start = len(quote) - (rows - row) * 2 * width
        else:
            row_start = row * 2 * width
        for column in range(width):
            top = row_start + column
            lower = row_start + width + column
            first, second = (lower, top) if reverse else (top, lower)
            output.append((quote[first] + quote[second], (first, second), row == 0))
    return output


def anchor(planned, body, suffix):
    start = len(body) - len(planned) if suffix else 0
    assert 0 <= start <= len(body) - len(planned)
    return [Cell(pair, body[start + i], indices, start + i, training)
            for i, (pair, indices, training) in enumerate(planned)]


def injective_chart(cells):
    forward, inverse = {}, {}
    for cell in cells:
        if (forward.setdefault(cell.pair, cell.glyph) != cell.glyph
                or inverse.setdefault(cell.glyph, cell.pair) != cell.pair):
            return None
    return forward, inverse


def score(tracts):
    training_pairs = [{c.pair for c in tract if c.training} for tract in tracts]
    known = training_pairs[0] | training_pairs[1]
    all_cells = list(itertools.chain.from_iterable(tracts))
    chart = injective_chart(all_cells)
    trained = injective_chart(c for c in all_cells if c.training)
    heldout = [[c for c in tract if not c.training and c.pair in known]
               for tract in tracts]
    eligible = [len(cells) for cells in heldout]
    errors = None if trained is None else [
        sum(trained[0][c.pair] != c.glyph for c in cells) for cells in heldout
    ]
    enough = sum(eligible) >= 6 and min(eligible) >= 2
    if chart is not None:
        forward, inverse = chart
        assert all(forward[c.pair] == c.glyph and inverse[c.glyph] == c.pair
                   for c in all_cells)
    return {
        "compatible": chart is not None,
        "training_compatible": trained is not None,
        "eligible": eligible,
        "eligible_distinct": [len({c.pair for c in cells}) for cells in heldout],
        "other_tract_only": [sum(c.pair not in own for c in cells)
                             for cells, own in zip(heldout, training_pairs)],
        "errors": errors,
        "enough": enough,
        "qualifies": chart is not None and enough and errors == [0, 0],
    }


def equality_replay(tracts, result, witnesses=False):
    """Compare equalities directly, with no learned pair-to-glyph chart."""
    pairs = [c.pair for tract in tracts for c in tract]
    glyphs = [c.glyph for tract in tracts for c in tract]
    assert result["compatible"] == (
        [pairs.index(p) for p in pairs] == [glyphs.index(g) for g in glyphs]
    )
    training = [c for tract in tracts for c in tract if c.training]
    train_pairs = [c.pair for c in training]
    train_glyphs = [c.glyph for c in training]
    assert result["training_compatible"] == (
        [train_pairs.index(p) for p in train_pairs]
        == [train_glyphs.index(g) for g in train_glyphs]
    )
    eligible = [[c for c in tract if not c.training and c.pair in train_pairs]
                for tract in tracts]
    assert result["eligible"] == [len(cells) for cells in eligible]
    if result["training_compatible"]:
        assert result["errors"] == [
            sum(c.glyph != train_glyphs[train_pairs.index(c.pair)] for c in cells)
            for cells in eligible
        ]
    if not witnesses:
        return None

    named_cells = [(name, c) for name, tract in zip(TRACTS, tracts) for c in tract]
    counts = Counter()
    first = {}
    for i, left in enumerate(named_cells):
        for right in named_cells[i + 1:]:
            same_pair = left[1].pair == right[1].pair
            same_glyph = left[1].glyph == right[1].glyph
            if same_pair == same_glyph:
                continue
            conflict = "split" if same_pair else "merge"
            location = "within_" + left[0] if left[0] == right[0] else "across"
            key = conflict + "_" + location
            counts[key] += 1
            if key not in first:
                first[key] = [dict(tract=name, **cell._asdict()) for name, cell in (left, right)]
    assert result["compatible"] == (not counts)
    return {"counts": counts, "first": first}


def run_menu(quotes, bodies, witnesses=False):
    results = {}
    for width, reverse in MENU:
        planned = []
        for i, quote in enumerate(quotes):
            cells = layout(quote, width, reverse, suffix=(i == 1))
            assert cells == replay_layout(quote, width, reverse, suffix=(i == 1))
            planned.append(cells)
        tracts = [anchor(plan, body, i == 1)
                  for i, (plan, body) in enumerate(zip(planned, bodies))]
        result = score(tracts)
        conflicts = equality_replay(tracts, result, witnesses)
        results[width, reverse] = result
        if witnesses:
            result["conflicts"] = conflicts
            result["tracts"] = []
            for quote, tract in zip(quotes, tracts):
                used = sorted(k for cell in tract for k in cell.source_indices)
                omitted = sorted(set(range(len(quote))) - set(used))
                assert len(used) + len(omitted) == len(quote)
                result["tracts"].append({
                    "retained": [used[0], used[-1] + 1],
                    "omitted_indices": omitted,
                    "omitted_letters": "".join(quote[k] for k in omitted),
                    "body_window": [tract[0].body_index, tract[-1].body_index + 1],
                    "cells": [c._asdict() for c in tract],
                })
        if reverse:
            other = results[width, False]
            assert all(other[key] == result[key] for key in (
                "compatible", "training_compatible", "eligible", "eligible_distinct",
                "other_tract_only", "errors", "enough", "qualifies"
            ))
    return results


def oracle(quote_pair, width):
    """Count exactly how many known-pair predictions either training split allows."""
    blocks = []
    for i, quote in enumerate(quote_pair):
        pairs = [p for p, _, _ in replay_layout(quote, width, False, i == 1)]
        blocks.append([pairs[j:j + width] for j in range(0, len(pairs), width)])
    multiplicities = [Counter(itertools.chain.from_iterable(tract)) for tract in blocks]
    combined = multiplicities[0] + multiplicities[1]
    scores = []
    for choice in itertools.product(*(range(len(tract)) for tract in blocks)):
        training = [Counter(tract[k]) for tract, k in zip(blocks, choice)]
        prediction = [sum(count - own[p] for p, count in tract.items()
                          if p in training[0] or p in training[1])
                      for tract, own in zip(multiplicities, training)]
        scores.append({"block_indices": choice, "predictions": prediction})
    return {
        "fixed_split": scores[0]["predictions"],
        "all_training_choices": scores,
        "max_predictable_total": max(sum(r["predictions"]) for r in scores),
        "max_predictable_per_tract": [max(r["predictions"][i] for r in scores)
                                      for i in range(2)],
        "total_repeat_budget": sum(count - 1 for count in combined.values()),
        "achievable_choices": sum(sum(r["predictions"]) >= 6 and min(r["predictions"]) >= 2
                                  for r in scores),
        "repeated_pairs": {p: [tract[p] for tract in multiplicities]
                           for p, count in combined.items() if count > 1},
    }


def fill_to_anchor(encoded, rng, suffix):
    filler = []
    previous = encoded[0] if suffix else encoded[-1]
    for _ in range(96 - len(encoded)):
        symbol = rng.choice([glyph for glyph in range(83) if glyph != previous])
        filler.append(symbol)
        previous = symbol
    return filler[::-1] + encoded if suffix else encoded + filler


def synthetic_packet(rng, index, width, reverse):
    pool = rng.sample(["".join(p) for p in itertools.permutations(string.ascii_uppercase, 2)], 50)
    key = dict(zip(pool, rng.sample(range(83), len(pool))))
    train = (pool[:width], pool[width:2 * width])
    lengths = (6 * width + 1 + index % (2 * width - 1),
               8 * width + 1 + (index + width) % (2 * width - 1))
    if index >= len(PRIMARY):
        lengths = tuple(map(len, QUOTES))
    quotes, bodies = [], []
    for i, length in enumerate(lengths):
        blocks = [train[i]]
        for _ in range(length // (2 * width) - 1):
            candidates = [p for p in train[1 - i] if p != blocks[-1][-1]]
            recurrent = rng.sample(candidates, 2)
            novel = rng.sample(pool[2 * width:], width - len(recurrent))
            blocks.append(recurrent + novel)
        tail = "".join(rng.choices(string.ascii_uppercase, k=length % (2 * width)))
        # Serialize the supplied pair rows directly, without calling the scanner's layout.
        upper, lower = (1, 0) if reverse else (0, 1)
        source = "".join("".join(p[row] for p in block)
                         for block in blocks for row in (upper, lower))
        quotes.append(source + tail if i == 0 else tail + source)
        encoded = [key[p] for block in blocks for p in block]
        bodies.append(fill_to_anchor(encoded, rng, suffix=(i == 1)))
        assert all(a != b for a, b in zip(bodies[i], bodies[i][1:]))
    return quotes, bodies


def swap_predictions(quotes, bodies, width, reverse):
    plans = [layout(quote, width, reverse, i == 1) for i, quote in enumerate(quotes)]
    known = {pair for plan in plans for pair, _, training in plan if training}
    for i, (plan, body) in enumerate(zip(plans, bodies)):
        candidates = [c for c in anchor(plan, body, i == 1)
                      if not c.training and c.pair in known]
        for a, b in itertools.combinations(candidates, 2):
            if a.glyph == b.glyph:
                continue
            modified = body.copy()
            modified[a.body_index], modified[b.body_index] = b.glyph, a.glyph
            if all(x != y for x, y in zip(modified, modified[1:])):
                assert Counter(body) == Counter(modified)
                result = bodies.copy()
                result[i] = modified
                return result, [TRACTS[i], a.body_index, b.body_index]
    raise AssertionError("no predicted-label swap that preserves adjacent inequality")


def run_plants():
    rng = random.Random(PLANT_SEED)
    matched = [(4 + i % 2, bool((i // 2) % 2)) for i in range(10)]
    results = []
    for index, setting in enumerate([*PRIMARY, *matched]):
        width, reverse = setting
        quotes, bodies = synthetic_packet(rng, index, width, reverse)
        positive = run_menu(quotes, bodies)
        rival, swapped = swap_predictions(quotes, bodies, width, reverse)
        negative = run_menu(quotes, rival)
        assert positive[setting]["qualifies"]
        assert sum(positive[setting]["other_tract_only"]) >= 6
        assert not negative[setting]["qualifies"]
        assert sum(negative[setting]["errors"]) == 2
        results.append({
            "setting": setting_name(setting),
            "source_lengths": list(map(len, quotes)),
            "positive_eligible": positive[setting]["eligible"],
            "positive_other_tract_only": positive[setting]["other_tract_only"],
            "positive_settings": [setting_name(k) for k, r in positive.items() if r["qualifies"]],
            "rival_swap": swapped,
            "rival_errors": negative[setting]["errors"],
            "rival_settings": [setting_name(k) for k, r in negative.items() if r["qualifies"]],
        })
    return results


def read_eye_bodies():
    messages = corpus.load()
    csv_rows = {name: {} for name in TRACTS}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["message"] in csv_rows:
                values = csv_rows[row["message"]]
                index = int(row["index"])
                assert index not in values
                values[index] = int(row["value"])
    bodies, physical = [], []
    for name in TRACTS:
        message = messages[name]
        triangles = corpus.triangles(message["rows"])
        physical_values = [cell["value"] for cell in triangles]
        assert triangles == message["trigrams"]
        assert physical_values == message["values"]
        assert list(csv_rows[name]) == list(range(len(physical_values)))
        assert physical_values == list(csv_rows[name].values())
        bodies.append(message["values"][1:])
        physical.append(triangles[1:])
    return bodies, physical


def run_nulls(bodies):
    rng = random.Random(NULL_SEED)
    original_histograms = list(map(Counter, QUOTES))
    outcomes = {setting: Counter() for setting in MENU}
    any_hits = Counter()
    for _ in range(NULL_COUNT):
        permutations = [list(quote) for quote in QUOTES]
        for p, original in zip(permutations, original_histograms):
            rng.shuffle(p)
            assert Counter(p) == original
        results = run_menu(permutations, bodies)
        for field in ("compatible", "enough", "qualifies"):
            any_hits[field] += any(results[k][field] for k in PRIMARY)
            for setting, result in results.items():
                outcomes[setting][field] += result[field]
    return {
        "replicates": NULL_COUNT,
        "any_primary": any_hits,
        "by_setting": {setting_name(k): v for k, v in outcomes.items()},
    }


def setting_name(setting):
    width, reverse = setting
    return f"{width}-{'bottom' if reverse else 'top'}"


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(started_utc):
    timer = time.perf_counter()
    note = NOTE.read_text(encoding="utf-8")
    protocol = note.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    assert all(f"`{literal}`" in protocol for literal in LITERALS)
    assert len(PRIMARY) == 14 and len(MENU) == 16
    plants = run_plants()
    literal_opportunities = {width: oracle(QUOTES, width) for width in (1, *range(4, 11))}
    bodies, physical = read_eye_bodies()
    eye = run_menu(QUOTES, bodies, witnesses=True)
    checked_cells = 0
    for (width, _), result in eye.items():
        assert result["eligible"] == literal_opportunities[width]["fixed_split"]
        for index, tract in enumerate(result["tracts"]):
            for cell in tract["cells"]:
                triangle = physical[index][cell["body_index"]]
                assert triangle["value"] == cell["glyph"]
                cell["raw_index"] = triangle["index"]
                cell["coordinates"] = triangle["coordinates"]
                checked_cells += 1
            for pair in result["conflicts"]["first"].values():
                for cell in pair:
                    if cell["tract"] == TRACTS[index]:
                        triangle = physical[index][cell["body_index"]]
                        cell["raw_index"] = triangle["index"]
                        cell["coordinates"] = triangle["coordinates"]
    null = run_nulls(bodies)
    p = (1 + null["any_primary"]["qualifies"]) / (1 + NULL_COUNT)
    verdict = "NOTHING"
    if any(eye[k]["compatible"] for k in PRIMARY):
        verdict = "SIGNAL" if any(eye[k]["qualifies"] for k in PRIMARY) and p <= .05 else "UNCLEAR"

    print(json.dumps({
        "started_utc": started_utc,
        "elapsed_seconds": time.perf_counter() - timer,
        "python": sys.version.split()[0],
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "program_sha256": file_hash(Path(__file__)),
        "input_sha256": {name: file_hash(ROOT / "data/derived" / name)
                         for name in ("messages.json", "trigrams.csv")},
        "seeds": {"plants": PLANT_SEED, "nulls": NULL_SEED},
        "primary_menu_size": len(PRIMARY),
        "diagnostic_menu_size": len(MENU) - len(PRIMARY),
        "normalized_quotes": QUOTES,
        "plant_results": plants,
        "body_lengths": list(map(len, bodies)),
        "covered_setting_cells_replayed": checked_cells,
        "literal_oracle": literal_opportunities,
        "eye": {setting_name(k): v for k, v in eye.items()},
        "null": null,
        "family_tail_if_observed_qualifies": p,
        "verdict": verdict,
    }, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1])
