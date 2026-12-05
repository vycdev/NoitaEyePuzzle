"""Verify physical rank changes, seam effects and operation-order aliases."""

import json
import time
from collections import Counter
from dataclasses import replace
from pathlib import Path

from order_and_nulls import EMIT, PRIMARY, emit_decode, emit_encode, local_draws, original_draws, run_emit
import replay
from trial import (
    ALPHABET, GENERATED, MENU, PLANT_CHART, RANK, RESULTS, Panel, decode, no_doubles,
    pin, pupil_sites, read_eyes, read_pupils, render_pupils, run_menu, synthetic_panel, write_json,
)
from W222.replay import reconstruct

SETTINGS = (*MENU, *EMIT)


def reference_route(setting, widths):
    if setting.mode != "emit_clock":
        return replay.slots(setting, widths)
    zeros = replay.slots(replace(setting, mode="zero"), widths)
    ends = [len(zeros)]
    if setting.reset == "row_pair":
        ends = []
        total = 0
        for width in widths:
            total += width
            if total > 2:
                ends.append(total - 2)
    start = 0
    result = []
    for stop in ends:
        for offset, (source, _) in enumerate(zeros[start:stop]):
            shift = replay.LETTER_RANK[setting.add_key[offset % len(setting.add_key)]]
            result.append((source, shift))
        start = stop
    return tuple(result)


def reference_text(raw, setting, chart_rank, widths):
    letters = [None] * (len(raw) - 2)
    for glyph, (source, shift) in zip(raw[2:], reference_route(setting, widths)):
        letters[source] = ALPHABET[(chart_rank[glyph] - shift) % 83]
    return "".join(letters)


def decode_and_replay(panel, setting, chart, chart_rank, expected=None, sites=None):
    widths = panel.raw_widths
    if setting.mode == "emit_clock":
        plain = emit_decode(panel, setting, chart_rank)
        encoded = emit_encode(plain, setting, chart, widths, panel.raw[0])
    else:
        plain = decode(panel.raw, panel.pairs, setting, chart_rank)
        encoded = replay.encode(plain, setting, chart, widths, panel.raw[0])
    assert encoded == panel.raw
    if expected is not None:
        assert plain == expected
    coordinates = pupil_sites(panel.rows) if sites is None else sites
    assert render_pupils(encoded, list(map(len, panel.rows)), coordinates) == panel.rows
    return plain


def pupil_changes(panel, chart_rank, counts):
    sites = pupil_sites(panel.rows)
    for raw_index, triangle in enumerate(sites):
        for place, (row, column) in enumerate(triangle):
            old_digit = panel.rows[row][column]
            for new_digit in range(5):
                if new_digit == old_digit:
                    continue
                revised = panel.rows.copy()
                revised[row] = panel.rows[row].copy()
                revised[row][column] = new_digit
                new_glyph, = read_pupils(revised, [triangle])
                old_glyph = panel.raw[raw_index]
                assert new_glyph == old_glyph + (new_digit - old_digit) * 5 ** (2 - place)
                out_of_domain = None
                if raw_index == 1:
                    out_of_domain = "fixed_marker"
                elif raw_index != 0:
                    if new_glyph not in chart_rank:
                        out_of_domain = "outside_chart"
                    elif counts[old_glyph] == 1:
                        out_of_domain = "lost_label"
                    elif new_glyph in (panel.raw[raw_index - 1:raw_index]
                                       + panel.raw[raw_index + 1:raw_index + 2]):
                        out_of_domain = "doubled_neighbor"
                witness = {"panel": panel.name, "raw_index": raw_index,
                           "coordinate": (row, column), "place": place,
                           "orientation": "up" if triangle[0][0] % 2 == 0 else "down",
                           "pupil_values": (old_digit, new_digit), "glyphs": (old_glyph, new_glyph)}
                if out_of_domain is not None:
                    yield out_of_domain, witness, None
                    continue
                amended = (*panel.raw[:raw_index], new_glyph, *panel.raw[raw_index + 1:])
                kind = "frame" if raw_index == 0 else "payload"
                assert no_doubles(amended[1:])
                yield kind, witness, Panel(panel.name, amended, panel.pairs, revised)


def test_pupils(panels, chart):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    hist = Counter(glyph for panel in panels for glyph in panel.raw[1:])
    totals = Counter()
    coverage = Counter()
    witnesses = {}
    for panel in panels:
        sites = pupil_sites(panel.rows)
        widths = panel.raw_widths
        baseline = {setting: decode_and_replay(panel, setting, chart, chart_rank, sites=sites)
                    for setting in SETTINGS}
        routes = {setting: reference_route(setting, widths) for setting in SETTINGS}
        for kind, witness, amended in pupil_changes(panel, chart_rank, hist):
            totals[kind] += 1
            coverage[(kind, witness["orientation"], witness["place"])] += 1
            witnesses.setdefault(kind, witness)
            if amended is None:
                continue
            index = witness["raw_index"]
            for setting in SETTINGS:
                expected = baseline[setting]
                if kind == "payload":
                    source, _ = routes[setting][index - 2]
                    old, new = witness["glyphs"]
                    letter = ALPHABET[(RANK[expected[source]] + chart_rank[new] - chart_rank[old]) % 83]
                    expected = expected[:source] + letter + expected[source + 1:]
                    assert expected != baseline[setting]
                    if source != index - 2:
                        totals["relocated_replays"] += 1
                        witnesses.setdefault("relocated", {**witness, "setting": setting.label,
                                                           "plaintext_site": source})
                decode_and_replay(amended, setting, chart, chart_rank, expected, sites)
                totals["setting_replays"] += 1
    assert sum(totals[kind] for kind in ("payload", "frame", "fixed_marker", "outside_chart",
                                         "lost_label", "doubled_neighbor")) == sum(
                                             len(panel.raw) * 12 for panel in panels
                                         )
    assert all(coverage["payload", kind, place] for kind in ("up", "down") for place in range(3))
    return {"counts": dict(totals),
            "by_role_and_place": {f"{a}/{b}/{c}": count for (a, b, c), count in coverage.items()},
            "first_witnesses": witnesses}


def test_seams():
    chart = PLANT_CHART
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    raw = (124, 66, *chart, *chart)
    base = (1, 2, 3, 7, 9, 11, 17, 26, 34, 58)
    p = synthetic_panel("initial_shape", raw, base)
    assert no_doubles(raw[1:]) and set(raw[2:]) == set(chart)
    assert read_pupils(p.rows, pupil_sites(p.rows)) == list(raw)
    assert tuple(entry.value for entry in reconstruct(p.rows)) == raw
    before = {setting: decode_and_replay(p, setting, chart, chart_rank) for setting in SETTINGS}
    records = []
    changed_by_setting = Counter()
    for seam in range(len(base) - 1):
        widths = list(base)
        widths[seam] += 1
        widths[seam + 1] -= 1
        q = synthetic_panel(f"seam_{seam}", raw, tuple(widths))
        assert all(width > 0 for width in widths) and p.rows != q.rows
        assert read_pupils(q.rows, pupil_sites(q.rows)) == list(raw)
        assert tuple(entry.value for entry in reconstruct(q.rows)) == raw
        distances = {}
        for setting in SETTINGS:
            expected = reference_text(raw, setting, chart_rank, tuple(widths))
            changed = decode_and_replay(q, setting, chart, chart_rank, expected)
            distance = sum(a != b for a, b in zip(before[setting], changed))
            distances[setting.label] = distance
            if setting.reset == "body":
                assert distance == 0
            changed_by_setting[setting.label] += distance > 0
        records.append({"between_row_pairs": (seam, seam + 1), "changed_widths": widths,
                        "changed_plaintext_cells": distances})
    assert all(changed_by_setting[s.label] > 0 for s in SETTINGS if s.reset == "row_pair")
    return {"original_raw_widths": base, "transfers": records,
            "nonzero_transfers_by_setting": dict(changed_by_setting)}


def finite_clock():
    checks = Counter()
    equality_pattern = {}
    for primary, emitted in zip(PRIMARY[::2], EMIT[::2]):
        assert primary.reset == emitted.reset == "body"
        for start in range(0, 342, 9):
            for width in range(1, 10):
                raw_widths = (2 + start + width,)
                source_route = replay.slots(primary, raw_widths)[start:]
                emit_route = reference_route(emitted, raw_widths)[start:]
                predicted = tuple(src_shift != emit_shift for (_, src_shift), (_, emit_shift)
                                  in zip(source_route, emit_route))
                assert [src for src, _ in source_route] == [src for src, _ in emit_route]
                for letter in ALPHABET:
                    probe = letter * (start + width)
                    a = replay.encode(probe, primary, PLANT_CHART, raw_widths, 124)
                    b = emit_encode(probe, emitted, PLANT_CHART, raw_widths, 124)
                    assert tuple(x != y for x, y in zip(a[2 + start:], b[2 + start:])) == predicted
                    checks["rank_slot_comparisons"] += width
                checks["block_maps"] += 1
                checks["aliased_blocks"] += not any(predicted)
                equality_pattern[f"{primary.assignment}/{start}/{width}"] = sum(predicted)
    return {"counts": dict(checks), "different_slots_per_reachable_block": equality_pattern}


def check_clock_distances(panels, source_texts, emit_texts):
    result = {}
    for primary, emitted, first, second in zip(PRIMARY, EMIT, source_texts, emit_texts):
        assert first["setting"] == primary.label and second["setting"] == emitted.label
        table = {}
        for panel in panels:
            a = reference_route(primary, panel.raw_widths)
            b = reference_route(emitted, panel.raw_widths)
            predicted_changes = {i for (i, plus_a), (j, plus_b) in zip(a, b) if plus_a != plus_b}
            actual_changes = {i for i, (p, q) in enumerate(zip(first["plaintexts"][panel.name],
                                                             second["plaintexts"][panel.name])) if p != q}
            assert all(i == j for (i, _), (j, _) in zip(a, b))
            assert actual_changes == predicted_changes
            table[panel.name] = len(actual_changes)
        result[primary.label] = table
    return result


def main():
    start = time.perf_counter()
    finite = finite_clock()
    seams = test_seams()
    before_eye = time.perf_counter()
    panels, chart = read_eyes()
    pupils = test_pupils(panels, chart)
    before_nulls = time.perf_counter()
    source = json.loads((GENERATED / "primary_outputs.json").read_text(encoding="utf-8"))
    emit = json.loads((GENERATED / "order_and_nulls_outputs.json").read_text(encoding="utf-8"))["eye"]
    eye = check_clock_distances(panels, [row for row in source["eye"] if row["setting"].endswith("/primary")],
                                emit)
    nulls = {}
    for name, draws in (("original", original_draws), ("block_preserving", local_draws)):
        checks = []
        for draw, _, control, _ in draws(panels):
            if control is None:
                continue
            distances = check_clock_distances(
                control, run_menu(control, chart, PRIMARY), run_emit(control, chart)
            )
            assert distances == eye
            checks.append(draw)
        nulls[name] = checks
    receipt = {"command": "python3 -B scripts/work/W356/physical_audit.py",
               "source": pin(Path(__file__)), "pupils": pupils, "seams": seams, "finite_clock": finite,
               "eye_clock_distances": eye, "null_draws_matching_the_mask": nulls,
               "seconds": {"finite_clock_and_seams": before_eye - start,
                           "physical_pulses": before_nulls - before_eye,
                           "eye_and_null_clock_masks": time.perf_counter() - before_nulls}}
    write_json(RESULTS / "physical_audit.json", receipt)
    print(json.dumps({"pupils": pupils["counts"], "finite_clock": finite["counts"],
                      "seconds": receipt["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
