"""Replay the original null masks and deliberately straddle their prefix boundary."""

import random
import time
from collections import Counter

from adapters import ADAPTERS, decode, encode, menu, panel
from audit import (
    NAMES, OUTPUT, admissible, check_offered, fixture_raw, fixtures, registers, write_json,
)
from ranking_audit import select
from reference import Trace, blocks, changed_positions, geometry_from_widths, physical_check


SEED = 20261204329
PREFIX = 24


def seam_panels(arm):
    chart, panels = next(fixtures(arm))
    shaped = []
    for panel_index, (geom, frame, text, cover) in enumerate(panels):
        # Remove frame: the canonical first row pair is five cells long.
        widths = [6, 128 + panel_index, 1, 7, 2, 5]
        remaining = sum(geom.widths) - sum(widths)
        while remaining:
            widths.append(min(9, remaining))
            remaining -= widths[-1]
        geometry = geometry_from_widths(widths)
        assert geometry.spans[0] == (0, 5)
        shaped.append((geometry, frame, text, cover))
    return chart, shaped


def shuffle(arm, raws, geoms, rng):
    bodies = [raw[1:] for raw in raws]
    source = ADAPTERS[arm]
    if arm in ("W004", "W170"):
        changes, *_ = source.trial.matched_null(dict(zip(NAMES, bodies)), rng)
        updated = list(changes.values())
    elif arm == "W222":
        updated, _ = source.trial.matched_null(bodies, rng)
    else:
        updated = [source.trial.shuffled_panel(panel(raw, g), rng)[0].raw[1:]
                   for raw, g in zip(raws, geoms)]
    assert len(updated) == len(raws)
    result = []
    for orig, after in zip(raws, updated):
        assert Counter(orig[1:]) == Counter(after)
        result.append([orig[0], *after])
    return result


def scalar_or_block_loss(trace, raw_before, raw_after, geom, setting, arm):
    raw_moved = changed_positions(raw_before[trace.offset:], raw_after[trace.offset:])
    if arm == "W279":
        return {block for i in raw_moved for block in (trace.block_at[i],)}
    return {trace.scalars[i][0] for i in raw_moved}


def balanced_suffix(arm, panels, chart, raws, rng):
    result = []
    setting = menu(arm)[0]
    for p, original in zip(panels, raws):
        n = len(original)
        value = original[:PREFIX + 1]
        while len(value) < n:
            block = rng.sample(chart, len(chart))
            if value[-1] == block[0]:
                block = block[1:] + block[:1]
            value.extend(block[:n - len(value)])
        assert admissible(value, chart, arm)
        text = Trace(arm, p[0], setting, chart, value[0]).decode(value)
        assert encode(arm, p[0], setting, chart, text, value[0]) == value
        physical_check(value, p[0])
        result.append(value)
    return result


def report_nulls(arm, rng, balanced=False):
    chart, panels = seam_panels(arm)
    settings = menu(arm)
    raw = [fixture_raw(arm, p[0], settings[0], chart, *p[1:])[0] for p in panels]
    if balanced:
        raw = balanced_suffix(arm, panels, chart, raw, rng)
    reg = registers(raw) if arm == "W170" else {}
    baseline = check_offered(arm, panels, chart, raw, reg)
    records = [{"setting": setting, "counts": Counter()} for setting in settings]
    reports = []
    planned = 3 if arm == "W004" else 39
    cap = None
    for draw in range(planned):
        try:
            revised = shuffle(arm, raw, [p[0] for p in panels], rng)
        except RuntimeError as exc:
            if "budget exceeded" not in str(exc):
                raise
            cap = {"draw_one_based": draw + 1, "reason": str(exc)}
            break
        assert all(admissible(candidate, chart, arm) for candidate in revised)
        if arm != "W004":
            assert all(a[1:PREFIX + 1] == b[1:PREFIX + 1] for a, b in zip(raw, revised))
        offered = check_offered(arm, panels, chart, revised, reg)
        reports.append(offered)
        for setting, first, second, result in zip(settings, baseline, offered, records):
            for leg, (p, before, after, plain, novel) in enumerate(
                zip(panels, raw, revised, first[0], second[0]), 1
            ):
                g = p[0]
                trace = Trace(arm, g, setting, chart, before[0])
                assert trace.decode(before) == plain and trace.decode(after) == novel
                expected = scalar_or_block_loss(trace, before, after, g, setting, arm)
                actual_positions = changed_positions(plain, novel)
                if arm == "W279":
                    actual = {(left, right) for left, right in blocks(arm, g, setting[0])
                              if plain[left:right] != novel[left:right]}
                    assert plain[:PREFIX] == novel[:PREFIX]
                else:
                    actual = set(actual_positions)
                assert actual == expected
                result["counts"]["panel_replays"] += 1
                result["counts"]["changed_text"] += int(bool(actual_positions))
                if arm == "W222":
                    protected = {trace.scalars[i][0] for i in range(PREFIX)}
                    assert not (actual & protected)
                    if plain[:PREFIX] != novel[:PREFIX]:
                        assert protected == set(range(23)) | {24}
                        assert 23 in actual and 24 not in actual
                        result["counts"]["carried_placement_across_prefix"] += 1
                        result.setdefault("prefix_crossing_witness", {
                            "draw": draw + 1, "panel": leg, "raw_body_pos_24": [before[25], after[25]],
                            "logical_pos_23": [plain[23], novel[23]],
                        })
    if arm == "W222":
        assert any(item["counts"]["carried_placement_across_prefix"] for item in records)
        for item in records:
            assert (item["setting"][0] != "zero") or item["counts"]["carried_placement_across_prefix"] == 0
    winners = select(arm, reports) if reports and arm != "W004" else None
    return {"planned_draws": planned, "completed_draws": len(reports), "capped": cap,
            "settings": records, "selector_winners_over_completed_draws": winners}


def packed_boundary():
    arm = "W279-row"
    chart, panels = seam_panels(arm)
    source = ADAPTERS["W279"].row
    p = panels[0]
    g = p[0]
    result = []
    for setting in menu(arm):
        raw, _, trace = fixture_raw(arm, g, setting, chart, *p[1:])
        start, stop = next((a, b) for a, b in trace.blocks if a < PREFIX < b)
        width, endian, mode = setting
        assert mode == "subtract" and stop - start == width
        baseline = raw.copy()
        changed = raw.copy()
        low = [27, 1, 7, 8][:width]
        if endian == "big":
            old, new = low, [28] + low[1:]
            old, new = old[::-1], new[::-1]
        else:
            old, new = low.copy(), low.copy()
            new[PREFIX - start] = 4
        baseline[start + 1:stop + 1] = [chart[r] for r in old]
        changed[start + 1:stop + 1] = [chart[r] for r in new]
        for x in (baseline, changed):
            for neighbor in (start, stop + 1):
                if x[neighbor] in (x[neighbor - 1], x[neighbor + 1]):
                    repl = next(glyph for glyph in chart if glyph not in
                                {baseline[neighbor - 1], baseline[neighbor + 1],
                                 changed[neighbor - 1], changed[neighbor + 1]})
                    baseline[neighbor] = changed[neighbor] = repl
        assert all(admissible(value, chart, arm) for value in (baseline, changed))
        raw_diff = changed_positions(baseline[1:], changed[1:])
        assert len(raw_diff) == 1 and raw_diff[0] >= PREFIX
        texts = []
        for candidate in (baseline, changed):
            text = trace.decode(candidate)
            assert encode(arm, g, setting, chart, text, candidate[0]) == candidate
            assert decode(arm, g, setting, chart, candidate) == text
            assert source.decode_and_verify(panel(candidate, g), list(g.spans), setting, chart) == text
            physical_check(candidate, g)
            texts.append(text)
        diff = changed_positions(*texts)
        assert all(start <= pos < stop for pos in diff)
        inside_prefix = [pos for pos in diff if pos < PREFIX]
        assert bool(inside_prefix) == (endian == "big")
        result.append({"setting": setting, "block": (start, stop), "raw_changed_body_positions": raw_diff,
                       "all_changed_text_positions": diff, "changed_text_in_raw_frozen_prefix": inside_prefix})
    return result


def main():
    start = time.monotonic()
    rng = random.Random(SEED)
    result = {arm: report_nulls(arm, rng) for arm in ("W004", "W170", "W222", "W279")}
    result["W279-balanced"] = report_nulls("W279", random.Random(20261204330), balanced=True)
    assert result["W279-balanced"]["completed_draws"] == 39
    assert all(result[arm]["completed_draws"] == result[arm]["planned_draws"] for arm in ("W004", "W170", "W222"))
    result["W279-row-single-position_sensitivity"] = packed_boundary()
    result["seed"] = SEED
    result["runtime_seconds"] = time.monotonic() - start
    print(write_json(OUTPUT / "masked_controls.json", result), flush=True)
    for arm in ("W004", "W170", "W222", "W279", "W279-balanced"):
        stage = result[arm]
        counts = sum((record["counts"] for record in stage["settings"]), Counter())
        print(arm, stage["completed_draws"], stage["capped"], counts, flush=True)


if __name__ == "__main__":
    main()
