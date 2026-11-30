"""Replay published certificates with one more clock cell, without parsing the Eye sheet."""

from time import process_time
from unittest.mock import patch

from ortools.sat.python import cp_model

import fa2101_glyphs as glyphs
import fa2101_pure as pure
import fa2101_stateless as stateless
import fa2101_word_reset as reset

from ft2105_model import (LANE3_FIXTURE, N, SPACE, check_geometry, draw_key,
                          encrypt_checked, enumerate_support, layout)
from ft2105_runtime import (FOUNDATION, HEADER, OUT, ROOT, begin, checkpoint,
                            pin, read, remaining)


class EndControls(Exception):
    """Stop the archived main functions exactly at their puzzle-input boundary."""


def archived_controls():
    timings = {}
    for module in (glyphs, pure, stateless):
        start = process_time()
        with patch.object(module, "published_sheet", side_effect=EndControls) as stop:
            try:
                module.main()
            except EndControls:
                assert stop.call_count == 1
            else:
                raise AssertionError(f"{module.__name__} did not reach the input boundary")
        timings[module.__name__] = {"satisfying": "PASS", "violating": "PASS",
                                    "cpu_s": process_time() - start}
    start = process_time()
    timings[reset.__name__] = reset.synthetic_checks() | {"cpu_s": process_time() - start}
    return timings


def opening_witness(source, headers, next_glyph):
    """Check the added first-two-clock constraints together with every published fork."""
    key = source["known_key"]
    assert enumerate_support(key) == 16
    expected = source["ciphertext"]
    assert expected == encrypt_checked(source["plaintext"], key)
    # The first glyph is always a letter. Use the inverse advance as the true
    # clock-zero reset so that the entire original synthetic suffix is preserved.
    inside_key = key | {"q": key["q"][-1:] + key["q"][:-1]}
    first = list(range(9))
    text = [[a, *row] for a, row in zip(first, source["plaintext"], strict=True)]
    rows = encrypt_checked(text, inside_key)
    assert [row[1:] for row in rows] == expected
    chart = dict(zip([row[0] for row in rows] + [rows[0][1]], [*headers, next_glyph], strict=True))
    assert len(chart) == len(set(chart.values())) == 10
    chart.update(zip(sorted(set(range(N)) - chart.keys()), sorted(set(range(N)) - set(chart.values())),
                     strict=True))
    key_relabelled = inside_key | {"q": [chart[g] for g in inside_key["q"]]}
    relabelled = encrypt_checked(text, key_relabelled)
    assert [row[0] for row in relabelled] == headers
    assert {row[1] for row in relabelled} == {next_glyph}
    check_geometry(relabelled, layout())
    assert [key_relabelled["q"][site] for site in key_relabelled["readers"][:9]] == headers
    assert [row[0] for row in text] == first and all(a != SPACE for a in first)
    return {"status": "SAT_WITNESS", "roundtrip": True, "space_support": 16,
            "first_letters_all_nonspace": True, "first_36_fork_lengths_match": True,
            "synthetic_cells": sum(map(len, rows))}


def fallback_source():
    from ft2105_model import book, synthetic_body, use_book_inputs
    key = draw_key(16, "intake")
    text = synthetic_body(book(use_book_inputs()["en1"]), "intake", "intake")
    return {"known_key": key, "plaintext": text, "ciphertext": encrypt_checked(text, key)}


def stage0():
    begin("STAGE0")
    start = process_time()
    original = read(FOUNDATION / "GLYPHS.json")
    # The hash check is the explicit intake requirement. Do not decode the bytes.
    pins = [pin(ROOT / path) for path in original["inputs"]]
    assert all(item["sha256"] == original["inputs"][item["path"]] for item in pins)
    controls = archived_controls()
    header = read(HEADER)
    order = glyphs.ORDER
    first = [original["published"]["frames"][name] for name in order]
    assert first == [header["first_glyphs"][name] for name in order] == [50, 80, 36, 76, 63, 34, 27, 77, 33]
    next_glyph = header["common_next"]
    fixture_pin = pin(LANE3_FIXTURE) if LANE3_FIXTURE.is_file() else None
    source = read(LANE3_FIXTURE) if fixture_pin else fallback_source()
    witness = opening_witness(source, first, next_glyph)
    checkpoint("STAGE0", status="PASS", puzzle_hash_only=pins, archived_synthetic_controls=controls,
               separator_fixture=fixture_pin, separator_clock_zero=witness,
               cpu_s=process_time() - start)


def timed(function, *args):
    start = process_time()
    return function(*args) | {"cpu_s": process_time() - start}


def replay_glyphs(summary, headers, common):
    first_pairs = sum(frame == common for frame in headers)
    assert len(set(headers)) == 9 and first_pairs == 0
    assert sum(summary["raw_lengths"].values()) == summary["body_cells"] + 9
    assert summary["distinct_raw_labels"] == summary["distinct_body_labels"]
    return {"status": "HOLDS", "lengths": [summary["raw_lengths"][name] for name in glyphs.ORDER],
            "cells": summary["body_cells"] + 9, "labels": summary["distinct_raw_labels"],
            "adjacent_pairs": summary["body_pair_count"] + 9,
            "doubles": summary["body_repeat_count"] + first_pairs,
            "added_boundary_doubles": first_pairs}


def replay_pure(summary):
    cert = summary["widened_certificate"]
    phases = {g: sorted((clock + 1) % N for clock in clocks)
              for g, clocks in cert["phases_by_label"].items()}
    left, right = (set(clocks) for clocks in phases.values())
    required = {delta: len({(-t) % N for t in left} | {(delta - t) % N for t in right})
                for delta in range(1, N)}
    same = summary["one_based_within_body"][0]  # old 1-based positions = new 0-based
    cross = next(row for row in summary["one_based_cross_body"] if row[:2] == ["east1", 66])
    assert same == ["east3", 20, "east3", 102, 47]
    assert cross == ["east1", 66, "west1", 67, 25]
    assert all((b - a) % N in {1, N - 1} for _, a, _, b, _ in (same, cross))
    assert min(required.values()) == 28 > cert["bank_size"]
    return {"status": "HOLDS", "zero_based_within_body": same, "zero_based_cross_body": cross,
            "shifted_phases_by_label": phases, "relative_placements": len(required),
            "minimum_required_readers": min(required.values()), "readers_per_placement": required}


def replay_stateless(archived, headers, common):
    overlap_at_new_boundary = len(set(headers) & {common})
    result = {}
    for field in ("published", "omit_east1_west1"):
        values = archived[field]
        witnesses = [[name, i + 1, j + 1, g]
                     for name, i, j, g in values["zero_based_periodic_witnesses"]]
        assert all((j - i) % N in {1, N - 1} for _, i, j, _ in witnesses)
        result[field] = {
            "overlapping_clocks": values["overlapping_clocks"] + bool(overlap_at_new_boundary),
            "glyph_overlaps": values["distinct_clock_glyph_overlaps"] + overlap_at_new_boundary,
            "shifted_periodic_witnesses": witnesses,
            "example": [values["example"][0] + 1, values["example"][1]],
        }
    return {"status": "HOLDS", "added_boundary_overlaps": overlap_at_new_boundary, **result}


def sparse_points(archived_pure, headers, common):
    # Include only the cells already named individually in published proof witnesses.
    points = [{0: frame, 1: common} for frame in headers]
    for category in ("one_based_within_body", "one_based_cross_body"):
        for a, i, b, j, glyph in archived_pure[category]:
            for name, clock in ((a, i), (b, j)):
                row = points[glyphs.ORDER.index(name)]
                assert row.setdefault(clock, glyph) == glyph
    return points


def sparse_reset(points, lengths, opening_pairs, shifted_windows, size, readers, max_word, cap):
    """Necessary-condition model. An unreported cell may use any glyph."""
    model = cp_model.CpModel()
    bank = [model.new_bool_var(f"reader_{site}") for site in range(size)]
    model.add(bank[0] == 1)
    model.add(sum(bank) == readers)
    for site in range(size):
        model.add_at_most_one(bank[site], bank[(site + 1) % size])
    labels = sorted({g for line in points for g in line.values()})
    locations = {g: model.new_int_var(0, size - 1, f"offset_{g}") for g in labels}
    model.add_all_different(locations.values())
    age = [[model.new_int_var(0, max_word, f"age_{i}_{t}") for t in range(n)]
           for i, n in enumerate(lengths)]
    space = [[model.new_bool_var(f"space_{i}_{t}") for t in range(n)] for i, n in enumerate(lengths)]
    for i, (ages, spaces, point) in enumerate(zip(age, space, points, strict=True)):
        model.add(ages[0] == 0)
        for t, (current, is_space) in enumerate(zip(ages, spaces, strict=True)):
            model.add(current >= 1).only_enforce_if(is_space)
            model.add(current < max_word).only_enforce_if(~is_space)
            if t + 1 < len(ages):
                model.add(ages[t + 1] == 0).only_enforce_if(is_space)
                model.add(ages[t + 1] == current + 1).only_enforce_if(~is_space)
            if t in point:
                q = locations[point[t]]
                model.add(q == current).only_enforce_if(is_space)
                model.add(q != current).only_enforce_if(~is_space)
                site = model.new_int_var(0, size - 1, f"seen_site_{i}_{t}_{point[t]}")
                shifted = model.new_int_var(size - max_word, 2 * size - 1, f"shift_{i}_{t}_{point[t]}")
                model.add(shifted == q - current + size)
                model.add_modulo_equality(site, shifted, size)
                model.add_element(site, bank, 1)
    # With no leading space the clock-one reset age is the same everywhere.
    # Each known equal prefix carries equal space decisions. At a fork, both
    # cells cannot read space from that common age.
    for i, j, depth in opening_pairs:
        for t in range(1, depth + 1):
            model.add(space[i][t] == space[j][t])
        model.add_at_most_one(space[i][depth + 1], space[j][depth + 1])
    for i, s, j, t, width in shifted_windows:
        for d in range(width):
            same_age = model.new_bool_var(f"equal_age_{i}_{s+d}_{j}_{t+d}")
            model.add(age[i][s+d] == age[j][t+d]).only_enforce_if(same_age)
            model.add(age[i][s+d] != age[j][t+d]).only_enforce_if(~same_age)
            model.add_bool_or([~same_age, ~space[i][s+d], ~space[j][t+d]])
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_time_in_seconds = cap
    result = solver.solve(model)
    return {"solver_status": solver.status_name(result), "known_cells": sum(map(len, points)),
            "branches": solver.num_branches, "conflicts": solver.num_conflicts,
            "cap_wall_s": cap}


def replay_word_reset(points):
    historical = read(ROOT / "results/spacereset_1964_20261128/WINDOWS.json")
    windows = []
    for row in historical["windows"]:
        if not row["equal_offsets"]:
            i, s, j, t, width = row["coordinates"]
            windows.append((i, s + 1, j, t + 1, width))
    start = process_time()
    fixtures = reset.synthetic_checks()
    for kind, expected in (("satisfying", {"OPTIMAL", "FEASIBLE"}), ("violating", {"INFEASIBLE"})):
        body = list(fixtures[kind]["bodies"].values())
        result = sparse_reset([dict(enumerate(row)) for row in body], list(map(len, body)),
                              [], [], 9, 3, 2, 10)
        assert result["solver_status"] in expected
    result = sparse_reset(points, [n + 1 for n in layout()["lengths"]], layout()["opening_pairs"],
                          windows, N, 27, 12, min(180, remaining() - 90))
    status = "HOLDS" if result["solver_status"] == "INFEASIBLE" else "UNRESOLVED"
    return {"status": status, **result, "wholly_unequal_windows": len(windows),
            "positive_and_negative_controls": "PASS", "cpu_s": process_time() - start}


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1")
    start = process_time()
    inventory = read(FOUNDATION / "GLYPHS.json")["published"]
    headers = [inventory["frames"][name] for name in glyphs.ORDER]
    common = read(HEADER)["common_next"]
    archived = read(FOUNDATION / "PURE.json")["published"]
    results = {
        "inventory": timed(replay_glyphs, inventory, headers, common),
        "pure_advance": timed(replay_pure, archived),
        "position_only": timed(replay_stateless, read(FOUNDATION / "STATELESS.json"), headers, common),
        "space_reset": replay_word_reset(sparse_points(archived, headers, common)),
    }
    checkpoint("STAGE1", status="COMPLETED", **results,
               separator_opening=read(OUT / "STAGE0.json")["separator_clock_zero"],
               direct_puzzle_parse=False, cpu_s=process_time() - start)
