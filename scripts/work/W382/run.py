"""Reproduce the registered W382 crib, local controls and whole-menu nulls."""

import argparse
import json
import random
import sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from string import ascii_uppercase
from time import perf_counter

from replay import audit_menu, first_occurrences, replay
from screen import (EMPTY_SCORE, FIRST, GAPS, SECOND, evaluate, first_windows,
                    register, rename_clauses, shuffle_clauses, windows)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W134"))
from framing import CSV, JSON, NAMES, ORDER, ROOT, atlas_windows, from_csv, from_physical, load_text, passages

RESULTS = ROOT / "results/work/W382"
PLANT_SEED = 382221327
IDENTITY_SEED = 382221343
POSITION_SEED = 382226612
REPLICATES = 999


def load_inputs(hashes):
    rows = passages(hashes)
    csv = from_csv(load_text(CSV, hashes))
    payload = json.loads(load_text(JSON, hashes))["messages"]
    assert set(payload) == {NAMES[panel] for panel in ORDER}
    physical, csv_bodies = {}, {}
    for engine_id, panel in enumerate(ORDER):
        source = payload[NAMES[panel]]
        assert source["engine_id"] == engine_id
        physical_records = from_physical(source)
        assert physical_records == csv[panel]
        physical[panel] = tuple(record[-1] for record in physical_records[1:])
        csv_bodies[panel] = tuple(record[-1] for record in csv[panel][1:])
        assert len(physical[panel]) == len(source["values"]) - 1
        assert physical[panel][0] == csv_bodies[panel][0] == 66
        assert all(a != b for a, b in zip(physical[panel], physical[panel][1:]))
    assert sum(map(len, physical.values())) == 1027
    assert {glyph for body in physical.values() for glyph in body} == set(range(83))
    atlas_windows(physical, rows)
    return rows, physical, csv_bodies, payload


def setup(bodies, sites, first, second, csv_bodies=None):
    heads = first_windows(bodies, sites, len(first))
    active, omitted = windows(bodies, sites, (len(first), len(second)))
    audit_menu(sites, active, omitted, csv_bodies or bodies, (len(first), len(second)), GAPS)
    return heads, active, omitted


def run_menu(first, second, active, heads, csv_bodies, keep=False):
    counts = Counter()
    best = EMPTY_SCORE
    rows = []
    for window in active:
        primary = evaluate(first, second, window, heads)
        independent = replay(first, second, window, csv_bodies, heads)
        assert primary == independent, (window, primary, independent)
        counts[primary.score[0]] += 1
        best = max(best, primary.score)
        if keep:
            rows.append((window, primary))
    return {
        "score": best,
        "stage_counts": [counts[stage] for stage in range(4)],
        "local_exact": counts[2] + counts[3],
        "qualified": counts[3],
    }, rows


def run_null(transform, seed, active, heads, csv_bodies, observed):
    rng = random.Random(seed)
    hist = Counter()
    counts = Counter()
    equal_or_higher = 0
    for _ in range(REPLICATES):
        a, b = transform(rng, FIRST, SECOND)
        for original, new in zip((FIRST, SECOND), (a, b)):
            if transform is rename_clauses:
                assert first_occurrences(original) == first_occurrences(new)
            else:
                assert Counter(original) == Counter(new)
        stats, _ = run_menu(a, b, active, heads, csv_bodies)
        counts.update({i: count for i, count in enumerate(stats["stage_counts"])})
        hist[stats["score"]] += 1
        equal_or_higher += stats["score"] >= observed
    return {
        "seed": seed,
        "draws": REPLICATES,
        "stage_totals": [counts[stage] for stage in range(4)],
        "whole_menu_maxima": sorted(hist.items()),
        "tail": [1 + equal_or_higher, 1 + REPLICATES],
    }


def plant_plans(sites, rows):
    site_by_coordinates = {(site.panel, site.start): site for site in sites}
    for i in range(32):
        group = i // 3
        gap = GAPS[group % len(GAPS)]
        if i % 3 == 2:
            legs = rows[group % len(rows)].legs
            site, copy = (site_by_coordinates[leg] for leg in legs[::(-1 if group % 2 else 1)])
        else:
            first_panel = ORDER[(group + i) % len(ORDER)]
            other_panel = ORDER[(ORDER.index(first_panel) + 1) % len(ORDER)]
            site, copy = (site_by_coordinates[panel, i % 3] for panel in (first_panel, other_panel))
        yield site, copy, gap


def insert(bodies, panel, start, replacement):
    result = bodies.copy()
    original = result[panel]
    symbols = tuple(replacement)
    result[panel] = original[:start] + symbols + original[start + len(symbols):]
    return result


def plants(sites, rows):
    rng = random.Random(PLANT_SEED)
    counts = Counter()
    tests = []
    for site, copy, gap in plant_plans(sites, rows):
        chart = dict(zip(ascii_uppercase, rng.sample([g for g in range(83) if g != 66], 26)))
        inverse = {glyph: letter for letter, glyph in chart.items()}
        available = sorted(set(range(83)) - set(inverse) - {66})
        background = {panel: (66,) + tuple(rng.choices(available, k=139)) for panel in ORDER}
        a, b = (tuple(chart[letter] for letter in text) for text in (FIRST, SECOND))
        assert "".join(inverse[glyph] for glyph in a + b) == FIRST + SECOND
        continuation_start = site.start + len(a) + gap
        carrier = insert(background, site.panel, site.start, a)
        carrier = insert(carrier, copy.panel, copy.start, a)
        positive = insert(carrier, site.panel, continuation_start, b)

        fresh = available[0]
        held_i = next(i for i, letter in enumerate(SECOND) if letter in FIRST)
        novel_i = SECOND.index("F", 1)
        other_chart = dict(zip(sorted(set(FIRST)), rng.sample(available, len(set(FIRST)))))
        mutants = {
            "first_only": (carrier, 1, 0),
            "held_mutation": (insert(positive, site.panel, continuation_start + held_i, (fresh,)), 1, 16),
            "novel_letter_mutation": (insert(positive, site.panel, continuation_start + novel_i, (fresh,)), 1, 17),
            "wrong_copy": (insert(positive, copy.panel, copy.start, (other_chart[c] for c in FIRST)), 2, 17),
        }
        cases = {"positive": (positive, 3, 17), **mutants}
        detail = {"site": asdict(site), "copy": asdict(copy), "gap": gap, "cases": {}}
        for case, (packet, stage, correct) in cases.items():
            heads, active, _ = setup(packet, sites, FIRST, SECOND)
            stats, evaluated = run_menu(FIRST, SECOND, active, heads, packet, keep=True)
            window, result = next((w, r) for w, r in evaluated if w.site == site and w.gap == gap)
            assert result.score[:2] == (stage, correct), (site, copy, gap, case, result)
            assert window.skipped == background[site.panel][site.start + len(a):continuation_start]
            assert window.first == a
            assert tuple(forecast[:3] for forecast in result.forecasts) == tuple(
                (i, c, chart[c]) for i, c in enumerate(SECOND) if c in FIRST)
            checked_copy = dict(result.confirmations).get(copy)
            if case == "positive":
                assert checked_copy == () and window.second == b
                assert all(expected == actual for _, _, expected, actual in result.forecasts)
            if case == "wrong_copy":
                assert checked_copy == (0, chart[FIRST[0]], other_chart[FIRST[0]])
            if stage == 1:
                assert result.clash[1] >= len(FIRST)
            other_hits = stats["qualified"] - (stage == 3)
            counts[case] += 1
            counts["unrelated_qualified"] += other_hits
            detail["cases"][case] = {"score": result.score, "clash": result.clash,
                                    "other_qualified": other_hits}
        tests.append(detail)
    return {"seed": PLANT_SEED, "counts": dict(counts), "packets": tests}


def triangle(payload, site, position):
    body_index = site.start + position
    triangle = payload[NAMES[site.panel]]["trigrams"][body_index + 1]
    return {"body": body_index, "raw": triangle["index"], "glyph": triangle["value"],
            "pupils": triangle["coordinates"], "digits": triangle["digits"]}


def eye_row(window, result, payload):
    row = {
        "site": asdict(window.site), "gap": window.gap, "gap_glyphs": window.skipped,
        "score": result.score, "bindings": result.bindings, "forecasts": result.forecasts,
        "confirmations": [{"site": asdict(site), "first_difference": diff}
                          for site, diff in result.confirmations],
    }
    if result.clash:
        i, j, direction = result.clash
        physical = [triangle(payload, window.site, x + window.gap * (x >= len(FIRST))) for x in (i, j)]
        row["first_clash"] = {"direction": direction, "letters": [(FIRST + SECOND)[x] for x in (i, j)],
                              "text_indices": [i, j], "physical": physical}
    return row


def write_receipt(filename, result):
    raw = json.dumps(result, indent=2, sort_keys=True) + "\n"
    assert len(raw.encode("utf-8")) < 1024 ** 2
    (RESULTS / filename).write_text(raw, encoding="utf-8")


def main(started_utc):
    start = perf_counter()
    hashes = {}
    # Register and qualify before loading the Eye carriers.
    atlas = passages(hashes)
    sites = register(ORDER, atlas)
    plant_receipt = plants(sites, atlas)
    control_done = perf_counter()
    rows, physical, csv_bodies, payload = load_inputs(hashes)
    assert atlas == rows
    heads, active, omitted = setup(physical, sites, FIRST, SECOND, csv_bodies)
    main_stats, evaluations = run_menu(FIRST, SECOND, active, heads, csv_bodies, keep=True)
    decorated = [eye_row(window, result, payload) for window, result in evaluations]
    main_done = perf_counter()
    identity = run_null(rename_clauses, IDENTITY_SEED, active, heads, csv_bodies, main_stats["score"])
    position = run_null(shuffle_clauses, POSITION_SEED, active, heads, csv_bodies, main_stats["score"])
    end = perf_counter()
    receipt = {
        "started_utc": started_utc, "sha256": hashes, "literals": [FIRST, SECOND],
        "body_lengths": {panel: len(physical[panel]) for panel in ORDER},
        "audit": {"raw_cells": 1027 + len(ORDER), "body_cells": 1027,
                  "atlas_rows": len(rows), "body_adjacent_equalities": 0},
        "eye": main_stats,
        "declared": len(active) + len(omitted),
        "off_body": [{"site": asdict(site), "gap": gap} for site, gap in omitted],
        "rows": decorated,
        "nulls": {"independent_letter_names": identity, "independent_positions": position},
        "seconds": {"controls": control_done - start, "eye": main_done - control_done,
                    "nulls": end - main_done, "total": end - start},
    }
    write_receipt("primary.json", receipt)
    write_receipt("plants.json", plant_receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"rows", "off_body"}}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="Record of date -u at launch")
    main(parser.parse_args().started_utc)
