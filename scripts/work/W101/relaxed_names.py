#!/usr/bin/env python3
"""Check whether a fixed glyph reading with two omissions can predict names."""

import json
import random
import string
import time
from collections import Counter, defaultdict
from itertools import combinations
from typing import NamedTuple

from crib_screen import LITERALS, ROOT, normalize, read_eyes, shuffle_fields
from word_seams import mask_routes

RESULT = ROOT / "results/work/W101/relaxed_names.json"
SEAM_RECEIPT = ROOT / "results/work/W101/word_seams.json"
OMISSIONS = 2
MIN_PREDICTED = 3
NULL_DRAWS = 99
NULL_SEED = 10152266


class Route(NamedTuple):
    placement: tuple
    glyphs: tuple
    repeats: tuple


def repeated_positions(glyphs):
    by_glyph = defaultdict(list)
    for i, glyph in enumerate(glyphs):
        by_glyph[glyph].append(i)
    return tuple(tuple(group) for group in by_glyph.values() if len(group) > 1)


def options(text, repeats):
    minimum = 0
    conflicting = []
    for group in repeats:
        if len(group) == 2:
            a, b = group
            if text[a] == text[b]:
                continue
            minimum += 1
            if minimum > OMISSIONS:
                return None
            conflicting.append(((a,), (b,)))
            continue
        by_letter = defaultdict(list)
        for i in group:
            by_letter[text[i]].append(i)
        if len(by_letter) == 1:
            continue
        minimum += len(group) - max(map(len, by_letter.values()))
        if minimum > OMISSIONS:
            return None
        conflicting.append(tuple(tuple(i for i in group if text[i] != letter) for letter in by_letter))
    patterns = [()]
    for choices in conflicting:
        patterns = [base + change for base in patterns for change in choices if len(base) + len(change) <= OMISSIONS]
    return minimum, patterns


def predictions(glyphs, head_length, erased):
    available = {glyph: i for i, glyph in reversed(tuple(enumerate(glyphs[:head_length]))) if i not in erased}
    return tuple((available[glyph], i) for i, glyph in enumerate(glyphs[head_length:], head_length)
                 if i not in erased and glyph in available)


def supported_readings(route, text, head_length, patterns):
    """Extra erasures can resolve conflicts across different placements."""
    for base in patterns:
        extra_positions = [i for i in range(len(text)) if i not in base]
        for n in range(OMISSIONS - len(base) + 1):
            for extra in combinations(extra_positions, n):
                erased = tuple(sorted(base + extra))
                predicted = predictions(route.glyphs, head_length, erased)
                if len(predicted) >= MIN_PREDICTED:
                    reading = {glyph: letter for i, (glyph, letter) in enumerate(zip(route.glyphs, text)) if i not in erased}
                    yield erased, predicted, reading


def exhaustive(route, text, head_length):
    """Use direct removal and distinct-cell counts as an independent oracle."""
    readings = {}
    minimum = None
    maximum_predictions = 0
    for n in range(OMISSIONS + 1):
        for erased in combinations(range(len(text)), n):
            kept = tuple((i, glyph, letter) for i, (glyph, letter) in enumerate(zip(route.glyphs, text)) if i not in erased)
            demanded = {(glyph, letter) for _, glyph, letter in kept}
            if len({glyph for glyph, _ in demanded}) != len(demanded):
                continue
            if minimum is None:
                minimum = n
            pairs = []
            for i, glyph, letter in kept:
                if i < head_length:
                    continue
                witness = next((j for j, g, t in kept if j < head_length and (g, t) == (glyph, letter)), None)
                if witness is not None:
                    pairs.append((witness, i))
            maximum_predictions = max(maximum_predictions, len(pairs))
            if len(pairs) >= MIN_PREDICTED:
                readings[erased] = (tuple(pairs), dict(demanded))
    return minimum, maximum_predictions, readings


def verify(route, text, head_length, minimum, maximum_predictions, patterns):
    verified = exhaustive(route, text, head_length)
    assert verified[:2] == (minimum, maximum_predictions)
    observed = {erased: (pairs, reading) for erased, pairs, reading in
                supported_readings(route, text, head_length, patterns)}
    assert verified[2] == observed


def prepare_routes(bodies):
    output = []
    for formula, parts in enumerate(LITERALS):
        words = " ".join(parts).upper().split()
        routes = []
        for body, cells in bodies.items():
            for (start, mask), offsets in mask_routes(words, len(cells)):
                glyphs = tuple(cells[i] for i in offsets)
                routes.append(Route((formula, body, start, mask), glyphs, repeated_positions(glyphs)))
        output.append(routes)
    return output


def common_reading(a, b):
    for erased_a, predictions_a, map_a in a:
        for erased_b, predictions_b, map_b in b:
            if all(glyph not in map_b or letter == map_b[glyph] for glyph, letter in map_a.items()):
                return {"erasures": (erased_a, erased_b), "predictions": (predictions_a, predictions_b),
                        "reading": {**map_a, **map_b}}
    return None


def screen(routes_by_formula, fields, audit=False):
    candidates = []
    near = []
    counts = [Counter() for _ in fields]
    for formula, ((head, name), routes) in enumerate(zip(fields, routes_by_formula)):
        text = head + name
        for route in routes:
            result = options(text, route.repeats)
            if result is None:
                continue
            minimum, patterns = result
            predicted = [(len(predictions(route.glyphs, len(head), pattern)), pattern) for pattern in patterns]
            maximum, example = max(predicted)
            counts[formula]["near"] += 1
            if maximum >= MIN_PREDICTED:
                candidates.append((route.placement, list(supported_readings(route, text, len(head), patterns))))
                counts[formula]["local"] += 1
            if audit:
                verify(route, text, len(head), minimum, maximum, patterns)
                near.append({"placement": route.placement, "minimum_erasures": minimum, "max_predictions": maximum,
                             "best_erasures": example, "prediction_indices": predictions(route.glyphs, len(head), example),
                             "aligned_glyphs": route.glyphs})
    pairs = []
    same = mixed = 0
    for (pos_a, readings_a), (pos_b, readings_b) in combinations(candidates, 2):
        if pos_a[1] == pos_b[1]:
            continue
        witness = common_reading(readings_a, readings_b)
        if witness is None:
            continue
        same += pos_a[0] == pos_b[0]
        mixed += pos_a[0] != pos_b[0]
        if audit:
            pairs.append({"placements": (pos_a, pos_b), **witness})
    return {"counts": [{"near": row["near"], "local": row["local"]} for row in counts],
            "same_pairs": same, "mixed_pairs": mixed, "score": same + mixed, "near": near, "pairs": pairs}


def controls():
    receipts = []
    for case in range(4):
        seed = 1015300 + case
        rng = random.Random(seed)
        chart_glyphs = rng.sample(range(83), 52)
        bank_a = dict(zip(string.ascii_uppercase, chart_glyphs[:26]))
        bank_b = dict(zip(string.ascii_uppercase, chart_glyphs[26:]))
        fillers = sorted(set(range(83)) - set(chart_glyphs))
        expected = {glyph: letter for bank in (bank_a, bank_b) for letter, glyph in bank.items()}
        support = {variant: [] for variant in ("main", "corruption", "split")}
        sites = []
        for formula, parts in enumerate(LITERALS):
            words = " ".join(parts).upper().split()
            head, name = normalize(parts)
            start = (12, 22)[formula] + case
            mask = sum(1 << i for i in range(len(words) - 1) if (i + case) % 3 == 0)
            body = [rng.choice(fillers) for _ in range(98)]
            offsets = next(offsets for key, offsets in mask_routes(words, len(body)) if key == (start, mask))
            primary_name = [i for i, letter in enumerate(name) if letter in head][:MIN_PREDICTED]
            main_name = [bank_a[letter] if i in primary_name else bank_b[letter] for i, letter in enumerate(name)]
            corrupted_name = main_name.copy()
            changed = [i for i in range(len(name)) if i not in primary_name][:OMISSIONS]
            wrong_letters = sorted(set(head) - {name[i] for i in changed})[:OMISSIONS]
            for offset, wrong in zip(changed, wrong_letters):
                corrupted_name[offset] = bank_a[wrong]
            variants = {"main": main_name, "corruption": corrupted_name, "split": [bank_b[letter] for letter in name]}
            results = {}
            for variant, name_glyphs in variants.items():
                plane = body.copy()
                for position, glyph in zip(offsets, [bank_a[letter] for letter in head] + name_glyphs):
                    plane[position] = glyph
                glyphs = tuple(plane[position] for position in offsets)
                route = Route((formula, str(formula), start, mask), glyphs, repeated_positions(glyphs))
                minimum, patterns = options(head + name, route.repeats)
                maximum = max(len(predictions(glyphs, len(head), pattern)) for pattern in patterns)
                assert (minimum, maximum) == (OMISSIONS if variant == "corruption" else 0,
                                             0 if variant == "split" else MIN_PREDICTED)
                verify(route, head + name, len(head), minimum, maximum, patterns)
                readings = list(supported_readings(route, head + name, len(head), patterns))
                support[variant].append([row for row in readings if all(expected[g] == t for g, t in row[2].items())])
                results[variant] = {"min_erasures": minimum, "max_predictions": maximum}
            sites.append({"formula": formula, "start": start, "mask": mask, "results": results})
        observed = {variant: common_reading(*rows) for variant, rows in support.items()}
        assert observed["main"] and observed["corruption"] and not observed["split"]
        receipts.append({"seed": seed, "sites": sites, "pairs": observed})
    return receipts


def main():
    begin = time.perf_counter()
    qualification = controls()
    _, physical, hashes = read_eyes()
    routes = prepare_routes(physical)
    fields = tuple(normalize(parts) for parts in LITERALS)
    actual = screen(routes, fields, audit=True)
    seam_results = json.loads(SEAM_RECEIPT.read_text())["eye"]
    for formula, entry in enumerate(seam_results):
        for label, body in entry["body_stats"].items():
            observed_routes = {(row["placement"][2], row["placement"][3], row["minimum_erasures"])
                               for row in actual["near"] if row["placement"][:2] == (formula, label)}
            assert observed_routes == set(map(tuple, body["near_glyph_routes"]))
            observed = Counter((mask != 0, minimum) for _, mask, minimum in observed_routes)
            for separators, name in ((False, "all_contiguous"), (True, "all_separators")):
                for n in range(OMISSIONS + 1):
                    assert body["stats"][name].get(f"glyph_erasures_exactly_{n}", 0) == observed[separators, n]
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(NULL_DRAWS):
        words = shuffle_fields(rng)
        null_fields = tuple(normalize(parts) for parts in words)
        row = screen(routes, null_fields)
        nulls.append({"literals": words, **{k: row[k] for k in ("counts", "same_pairs", "mixed_pairs", "score")}})
    result = {"inputs_sha256": hashes, "menu": list(map(len, routes)), "controls": qualification, "eye": actual,
              "null_seed": NULL_SEED, "nulls": nulls,
              "inclusive_tail": [1 + sum(row["score"] >= actual["score"] for row in nulls), 1 + NULL_DRAWS],
              "seconds": time.perf_counter() - begin}
    RESULT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"actual": actual["counts"], "pairs": actual["score"], "inclusive_tail": result["inclusive_tail"],
                      "seconds": result["seconds"]}))


if __name__ == "__main__":
    main()
