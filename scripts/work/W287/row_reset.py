"""Replay the literal ring recipe with one reset per physical row pair."""

import csv
import random
import time
from collections import Counter
from itertools import groupby

import replay
from passages import PASSAGES
from trial import (ALPHABET, ASSIGNMENTS, BULK, CSV_INPUT, MENU, NAMES, NULL_COUNT, NULL_SEED,
                   PREFIX, RESULTS, apply, constrained_shuffle, density, no_doubles,
                   protocol_digest, read_eye, shifted, write_json)

SIZE = len(ALPHABET)


def clocks_from_pairs(pair_ids):
    return tuple(index for _, group in groupby(pair_ids) for index, _ in enumerate(group))


def csv_clocks():
    panels = {name: [] for name in NAMES}
    with CSV_INPUT.open(encoding="utf-8", newline="") as stream:
        for item in csv.DictReader(stream):
            if int(item["index"]):
                panels[item["message"]].append(int(item["row_pair"]))
    return tuple(clocks_from_pairs(pairs) for pairs in panels.values())


def physical_clocks(panel):
    counts = Counter()
    clocks = []
    for triangle in panel.triangles[1:]:
        r, _ = triangle[0]
        pair = r // 2
        clocks.append(counts[pair])
        counts[pair] += 1
    return tuple(clocks)


def decode(body, clocks, frame, setting, chart_rank):
    sector, phase = setting.driver(frame)
    return "".join(ALPHABET[apply(chart_rank[glyph], tick + phase, sector, setting.order, inverse=True)]
                   for glyph, tick in zip(body, clocks))


def encode(text, panel, driver, setting, chart):
    phase, sector = divmod(driver, 8)
    if not setting.phased:
        phase = 0
    if setting.complement:
        sector = 7 - sector
    return tuple(chart[replay.permutation((clock + phase) % SIZE, sector, setting.reverse)[
        replay.LABELS.index(label)
    ]] for label, clock in zip(text, physical_clocks(panel)))


def blank_panel(frame_and_body, ticket, panel_index):
    remaining = frame_and_body
    pair_ids = []
    row_pairs = []
    while remaining:
        row_pair = len(row_pairs)
        capacity = 2 * (7 + (ticket + panel_index + row_pair) % 7)
        glyphs = min(remaining, capacity)
        columns, tail = divmod(glyphs, 2)
        row_pairs.append(([0] * (3 * columns + 2 * tail), [0] * (3 * columns + tail)))
        pair_ids.extend([row_pair] * glyphs)
        remaining -= glyphs
    return (replay.PhysicalPanel.from_rows([row for pair in row_pairs for row in pair]),
            clocks_from_pairs(pair_ids[1:]))


def controls():
    chart = tuple(g for g in range(125) if g % 3 != 1)[:SIZE]
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    checked = 0
    for setting in MENU:
        for ticket in range(16):
            for j in range(len(NAMES)):
                frame = (ticket + j) % 8 + 8 * ((3 * ticket + 7 * j) % 10)
                language = (ticket // 8 + j) % 2
                passage = PASSAGES[language][(ticket + j // 2) % 8]
                template, clocks = blank_panel(len(passage) + 1, ticket, j)
                intended = (frame,) + encode(passage, template, frame, setting, chart)
                geometry = replay.PhysicalPanel.from_rows(template.paint(intended))
                assert geometry.glyphs == intended and physical_clocks(geometry) == clocks
                text = decode(geometry.glyphs[1:], clocks, frame, setting, chart_rank)
                assert text == passage
                assert geometry.paint((frame,) + encode(text, geometry, frame, setting, chart)) == geometry.rows
                checked += 1
    return {"packets_per_recipe": 16, "recipes": len(MENU), "physical_bodies_exact": checked}


def segments(clocks):
    intervals = []
    for panel_index, row in enumerate(clocks):
        boundaries = [t for t, clock in enumerate(row) if not clock] + [len(row)]
        for a, b in zip(boundaries, boundaries[1:]):
            start = max(a, PREFIX)
            if start < b:
                # Translate body offsets to the raw panel indexing.
                intervals.append((panel_index, start + 1, b + 1))
    return tuple(intervals)


def null_packet(raw, intervals, rng):
    attempts = []
    original = [row[a:b] for i, a, b in intervals for row in (raw[i],)]
    for _ in range(100):
        seed = rng.getrandbits(64)
        suffix, shuffles = constrained_shuffle(original, seed)
        candidate = [list(row) for row in raw]
        for (i, a, b), before, shuffled in zip(intervals, original, suffix):
            assert Counter(before) == Counter(shuffled)
            candidate[i][a:b] = shuffled
        attempts.append({"seed": seed, "segment_attempts": shuffles})
        if not all(no_doubles(row[1:]) for row in candidate):
            continue
        assert all(tuple(a[:PREFIX + 1]) == b[:PREFIX + 1] for a, b in zip(candidate, raw))
        changed = sum(a != b for old, new in zip(raw, candidate) for a, b in zip(old, new))
        return tuple(map(tuple, candidate)), {"attempts": attempts, "changed_cells": changed}
    raise RuntimeError("row-pair shuffle cap reached")


def run(packet, physical, clocks, chart, eye=False):
    frames = tuple(row[0] for row in packet)
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    targets = [p.rows if eye else p.paint(row) for p, row in zip(physical, packet)]
    outputs = {}
    for setting in MENU:
        for assignment, drivers in zip(ASSIGNMENTS, (frames, shifted(frames))):
            decoded = {}
            for name, row, panel, clock, driver, target in zip(
                NAMES, packet, physical, clocks, drivers, targets
            ):
                text = decode(row[1:], clock, driver, setting, chart_rank)
                encoded = encode(text, panel, driver, setting, chart)
                assert encoded == row[1:] and panel.paint((row[0],) + encoded) == target
                decoded[name] = text
            outputs["/".join((*setting.rule, assignment))] = decoded
    return outputs


def main():
    begin = time.perf_counter()
    protocol = protocol_digest("## Follow-up 7 as fixed before running")
    positive = controls()
    raw, physical, pins = read_eye()
    clocks = csv_clocks()
    assert clocks == tuple(physical_clocks(panel) for panel in physical)
    chart = tuple(sorted({glyph for row in raw for glyph in row[1:]}))
    assert len(chart) == SIZE
    row_intervals = segments(clocks)
    eyes = run(raw, physical, clocks, chart, eye=True)
    rng = random.Random(NULL_SEED + 7)
    nulls, metadata = [], []
    for _ in range(NULL_COUNT):
        packet, draws = null_packet(raw, row_intervals, rng)
        nulls.append(run(packet, physical, clocks, chart))
        metadata.append(draws)
    selected, selection = {}, {}
    for setting, text in eyes.items():
        densities = [density(packet[setting]) for packet in nulls]
        choice = max(range(NULL_COUNT), key=densities.__getitem__)
        selected[setting] = nulls[choice][setting]
        selection[setting] = {"eye_palette": density(text), "null_palette": densities,
                              "selected_draw": choice + 1}
    pins.append(write_json(BULK / "row_reset_inspection.json", {"eyes": eyes, "selected_null": selected}))
    pins.append(write_json(BULK / "row_reset_outputs.json", {"eyes": eyes, "nulls": nulls}))
    write_json(RESULTS / "row_reset.json", {
        "command": "python3 -B scripts/work/W287/row_reset.py", "protocol_sha256": protocol,
        "pins": pins, "supplied_controls": positive,
        "restarts_by_panel": [sum(not tick for tick in row) for row in clocks],
        "shuffled_segments": row_intervals, "null_seed": NULL_SEED + 7, "null_draws": metadata,
        "eye_replayed_bodies": len(eyes) * len(raw), "null_replayed_bodies": len(nulls) * len(eyes) * len(raw),
        "selection": selection, "seconds": time.perf_counter() - begin,
    })
    print("Replayed row resets for", len(eyes), "settings/comparisons and", len(nulls), "matched packets.")


if __name__ == "__main__":
    main()
