"""Lane-conditioned nulls and alphabet-support bounds for the fixed W270 keys."""

import csv
import json
import random
import sys
import time
from collections import Counter
from itertools import chain, groupby, permutations, product

import replay
from screen import (
    ALPHABET, CSV, EAST, HEAD, MENU, NAMES, NULL_COUNT, PREFIX, RANK, RESULT,
    SEED, WEST, Panel, basic_count, read_packets, reference_pupils, run_packet, write_json,
)


LANE_SEED = SEED + 270
REPERTOIRES = {
    "uppercase": HEAD,
    "punctuated": HEAD + ".,!?'-:;\"()",
    "mixed_case": HEAD + ".,!?'-:;\"()" + "abcdefghijklmno",
    "with_digits": HEAD + ".,!?'-:;\"()" + "abcdefghijklmno0123456789",
}
SLICES = (0, 1, 24)


def weave(lanes):
    tail = [None] * sum(map(len, lanes))
    for lane, values in enumerate(lanes):
        tail[lane::3] = values
    return tuple(tail)


def valid_tail(prior, tail):
    return all(a != b for a, b in zip((prior, *tail), tail))


def draw_tail(lanes, prior, rng):
    for attempt in range(1, 10_001):
        shuffled = [list(values) for values in lanes]
        for values in shuffled:
            rng.shuffle(values)
        tail = weave(shuffled)
        if valid_tail(prior, tail):
            return tail, attempt
    raise RuntimeError("Lane-conditioned shuffle exceeded its per-panel cap")


def tiny_null_check():
    lanes = ((0, 1, 1), (2, 3), (2, 4))
    prior = 1
    available = {
        weave(ordered)
        for ordered in product(*(set(permutations(lane)) for lane in lanes))
        if valid_tail(prior, weave(ordered))
    }
    oracle = set()
    for tail in set(permutations(tuple(chain.from_iterable(lanes)))):
        if tail[0] == prior or any(len(list(group)) > 1 for _, group in groupby(tail)):
            continue
        if all(Counter(tail[i::3]) == Counter(lane) for i, lane in enumerate(lanes)):
            oracle.add(tail)
    assert 1 < len(oracle) == len(available) and available == oracle
    seen = {draw_tail(lanes, prior, random.Random(i))[0] for i in range(64)}
    assert seen == oracle
    assert valid_tail(0, (1, 0, 2)) and not valid_tail(1, (1, 0, 2))
    return len(oracle)


def shuffle_panels(panels, rng):
    shuffled_panels = []
    attempts, changed_cells = [], 0
    for panel in panels:
        lanes = [panel.body[PREFIX + lane::3] for lane in range(3)]
        tail, count = draw_tail(lanes, panel.body[PREFIX - 1], rng)
        body = panel.body[:PREFIX] + tail
        assert body[:PREFIX] == panel.body[:PREFIX]
        assert all(len(list(group)) == 1 for _, group in groupby(body))
        assert Counter((i % 3, glyph) for i, glyph in enumerate(body)) == Counter(
            (i % 3, glyph) for i, glyph in enumerate(panel.body)
        )
        pupils = reference_pupils((panel.frame, *body), panel.row_lengths, panel.reference_geometry)
        shuffled_panels.append(Panel(panel.name, panel.frame, body, panel.row_lengths,
                                     panel.reference_geometry, panel.geometry, pupils))
        attempts.append(count)
        changed_cells += sum(a != b for a, b in zip(panel.body, body))
    return tuple(shuffled_panels), attempts, changed_cells


def describe_comparison(eye_max, maxima):
    return {"min": min(maxima), "max": max(maxima), "at_least_eye": sum(n >= eye_max for n in maxima),
            "maxima": maxima}


def lane_nulls():
    start = time.monotonic()
    tiny_outcomes = tiny_null_check()
    panels = read_packets()
    pinned = json.loads((RESULT / "screen.json").read_text(encoding="utf-8"))
    chosen = json.loads((RESULT / "selected_outputs.json").read_text(encoding="utf-8"))
    eye_counts = {row["setting"]: basic_count(row["eye"].values()) for row in chosen}
    assert eye_counts == {row["id"]: row["eye_basic_count"] for row in pinned["settings"]}
    eye_max = max(eye_counts.values())
    first_maxima = list(map(max, zip(*(row["null_basic_counts"] for row in pinned["settings"]))))
    chart = tuple(pinned["chart"])
    rng = random.Random(LANE_SEED)
    winner, receipts = None, []
    for packet_id in range(1, NULL_COUNT + 1):
        packet, attempts, changes = shuffle_panels(panels, rng)
        outputs = run_packet(packet, chart)
        scores = {key: basic_count(texts) for key, texts in outputs.items()}
        setting = max(scores, key=scores.__getitem__)
        count = scores[setting]
        receipts.append({"packet": packet_id, "attempts": attempts, "changed_cells": changes, "scores": scores})
        if winner is None or count > winner["count"]:
            winner = {"packet": packet_id, "setting": setting, "count": count,
                      "texts": dict(zip(NAMES, outputs[setting]))}
    second_maxima = [max(row["scores"].values()) for row in receipts]
    result = {"seed": LANE_SEED, "prefix": PREFIX, "tiny_outcomes": tiny_outcomes,
              "eye_scores": eye_counts, "eye_max": eye_max,
              "prefix_only": describe_comparison(eye_max, first_maxima),
              "lane_conditioned": describe_comparison(eye_max, second_maxima),
              "selected_lane_null": winner, "null_draws": receipts,
              "replayed_bodies": len(MENU) * NULL_COUNT * len(panels),
              "wall_seconds": time.monotonic() - start}
    write_json(RESULT / "lane_nulls.json", result)
    print(eye_max, (min(first_maxima), max(first_maxima)), (min(second_maxima), max(second_maxima)))


def support(word, signs, source):
    key_ranks = {RANK[letter] for letter in word}
    source_ranks = {RANK[letter] for letter in source}
    forward = {(p + s * k) % 83 for p, k, s in product(source_ranks, key_ranks, signs)}
    independent = inverse_support(word, signs, source)
    assert forward == {i for i in range(83) if (independent >> i) & 1}
    return forward, independent


def inverse_support(word, signs, source):
    shifts = [s * replay.ALPHABET.index(letter) for s, letter in product(signs, word)]
    return sum(1 << c for c in range(83)
               if any(replay.ALPHABET[(c - shift) % 83] in source for shift in shifts))


def read_csv_ranks(chart):
    raw = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            body = raw[row["message"]]
            assert int(row["index"]) == len(body)
            body.append(int(row["digits_base5"], 5))
    return {name: tuple(chart.index(g) for g in values[1:]) for name, values in raw.items()}


def violation_indices(ranks, masks):
    return [t for t, c in enumerate(ranks) if c not in masks[t % len(masks)]]


def bound_control():
    chart = tuple(range(83))
    controls, faults = 0, 0
    for source, setting, name in product(REPERTOIRES.values(), MENU, ("east1", "west1")):
        plain = (source * 4)[:102]
        order = setting.order(name)
        words = ("".join(order),) if setting.concatenated else order
        body, _ = replay.forward(plain, order, setting.sign, setting.feedback, chart, setting.concatenated)
        masks = [support(word, (setting.sign,), source)[0] for word in words]
        assert not violation_indices(body, masks)
        assert not violation_indices(body, [support("".join(WEST), (1, -1), source)[0]])
        controls += 1
        for lane, mask in enumerate(masks):
            complement = sorted(set(range(83)) - mask)
            if not complement:
                continue
            altered = list(body)
            altered[lane] = complement[0]
            assert violation_indices(altered, masks) == [lane]
            faults += 1
    return {"supported_plants": controls, "single_cell_faults": faults}


def evaluate_slices(length, violations):
    stats = {}
    for start in SLICES:
        failures = [t for t in violations if t >= start]
        delimiters = [start - 1, *failures, length]
        longest = max(b - a - 1 for a, b in zip(delimiters, delimiters[1:]))
        stats[start] = {"violations": len(failures), "longest_compatible_interval": longest}
    return stats


def support_bounds():
    start = time.monotonic()
    qualification = bound_control()
    panels = read_packets()
    chart = tuple(sorted({glyph for panel in panels for glyph in panel.body}))
    glyph_rank = {g: i for i, g in enumerate(chart)}
    csv_ranks = read_csv_ranks(chart)
    configs = (("lore", WEST, EAST), ("exchanged", EAST, WEST),
               ("shared-WY", WEST, WEST), ("shared-YW", EAST, EAST))
    cases = [("lane", label, (sign,), west, east)
             for (label, west, east), sign in product(configs, (1, -1))]
    union = ("".join(WEST),)
    cases += [("route-free", "all-letters", signs, union, union) for signs in ((1,), (-1,), (1, -1))]
    results = []
    for (name, source), (route, label, signs, west, east) in product(REPERTOIRES.items(), cases):
        by_panel = {}
        for panel in panels:
            words = west if panel.name.startswith("west") else east
            forward, inverse = zip(*(support(word, signs, source) for word in words))
            ranks = tuple(glyph_rank[g] for g in panel.body)
            assert ranks == csv_ranks[panel.name]
            violations = violation_indices(ranks, forward)
            assert violations == [t for t, c in enumerate(csv_ranks[panel.name])
                                  if not (inverse[t % len(words)] >> c) & 1]
            slices = evaluate_slices(len(ranks), violations)
            row = {"slices": slices}
            if route == "lane" or signs == (1, -1):
                row["violations"] = violations
            by_panel[panel.name] = row
        results.append({"repertoire": name, "route": route, "assignment": label,
                        "signs": signs, "panels": by_panel})
    write_json(RESULT / "support_bounds.json", {"repertoires": REPERTOIRES, "qualification": qualification,
                                               "wall_seconds": time.monotonic() - start, "cells": results})
    for name in REPERTOIRES:
        rows = [r for r in results if r["repertoire"] == name and r["route"] == "route-free"]
        print(name, [(r["signs"], sum(p["slices"][0]["violations"] for p in r["panels"].values())) for r in rows])


if __name__ == "__main__":
    {"lane-nulls": lane_nulls, "support-bounds": support_bounds}[sys.argv[1]]()
