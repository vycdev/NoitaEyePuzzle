#!/usr/bin/env python3
"""Use separate shared injective charts for upward and downward trigrams."""

import json
import random
import time
from collections import Counter
from itertools import groupby, product
from pathlib import Path

from clauses import (
    ALPHABET, CUTOFF, FORECAST_FLOOR, JSON, LITERALS, MODES, NAMES, NOTE,
    NULL_DRAWS, RAW_LENGTHS, ROOT, Packet, Window, extend, glyphpart,
    make_clause, patch_window, physical_plant, read_eyes, relations_match,
    sha256, spell, window_dict,
)
from suffixes import SEAM_SEED, seam_preserving_shuffle

CONTROL_SEED = 288226760
SLACK = 3
RESULT = ROOT / "results/work/W288/direction_charts.json"


def directions(packet):
    return tuple(
        tuple(index % 2 for _, group in groupby(rows) for index, _ in enumerate(group))
        for rows in packet.row_pairs
    )


def windows(packet, length, independent=False):
    result = []
    for panel, rows in enumerate(packet.row_pairs):
        if independent:
            for start in range(1, len(rows) - length + 1):
                last = start + length - 1
                if last <= CUTOFF or not all(row == rows[start] for row in rows[start:last + 1]):
                    continue
                if last + SLACK + 1 < len(rows) and rows[last + SLACK + 1] == rows[start]:
                    continue
                result.append(Window(panel, rows[start], start, last))
        else:
            for row, indices in groupby(range(len(rows)), key=rows.__getitem__):
                span = tuple(indices)
                for last in range(span[-1] - SLACK, span[-1] + 1):
                    start = last - length + 1
                    if last > CUTOFF and start >= max(1, span[0]):
                        result.append(Window(panel, row, start, last))
    return result


def geometry(packet):
    return {
        length: windows(packet, length)
        for (heads, tail), spaces in product(LITERALS.values(), (False, True))
        for head in heads
        for length in (len(make_clause(head, tail, spaces, False).tokens),)
    }


def typed_tokens(track, window, text, offset=0):
    start = window.start + offset
    return tuple(zip(track[window.panel][start:start + len(text)], text))


def typed_cells(packet, track, window, text, offset=0):
    start = window.start + offset
    raw = glyphpart(packet, window, offset, offset + len(text))
    return tuple(
        (window.panel, start + i, (direction, token), (direction, glyph))
        for i, ((direction, token), glyph) in enumerate(zip(typed_tokens(track, window, text, offset), raw))
    )


def replay(packet, track, pair, clauses, assignments, forecasts, suffix):
    chart = {token: cell[3] for token, cell in assignments.items()}
    inverse = {glyph: token for token, glyph in chart.items()}
    assert len(chart) == len(inverse)
    witness = []
    for window, clause in zip(pair, clauses):
        glyphs = glyphpart(packet, window)
        typed = typed_tokens(track, window, clause.tokens)
        assert tuple(chart[cell][1] for cell in typed) == glyphs
        assert spell(inverse[direction, glyph][1] for (direction, _), glyph in zip(typed, glyphs)) == clause.plain
        witness.append({**window_dict(window, packet), "glyphs": glyphs, "text": clause.plain})
    return {
        "witness": witness,
        "charts": [{t: g for (d, t), (_, g) in chart.items() if d == direction} for direction in (0, 1)],
        "forecasts": forecasts,
        "withheld_suffix_cells": len(suffix),
    }


def scan(packet, track, first, second, lefts, rights):
    stages, hits, below_floor = Counter(), {}, []
    right_panel_counts = Counter(window.panel for window in rights)
    prefix_len = len(second.head)
    for left in lefts:
        training = typed_cells(packet, track, left, first.tokens)
        forward, inverse = {}, {}
        if extend(training, forward, inverse):
            stages["training_conflict"] += len(rights) - right_panel_counts[left.panel]
            continue
        for right in rights:
            if left.panel == right.panel:
                continue
            head = typed_cells(packet, track, right, second.tokens[:prefix_len])
            forecasts = tuple(
                (forward[cell[2]], cell)
                for plain, cell in zip(second.head, head)
                if plain != " " and cell[2] in forward
            )
            if any(source[3] != target[3] for source, target in forecasts):
                stages["forecast_miss"] += 1
                continue
            extended, inverse_extended = forward.copy(), inverse.copy()
            if extend(head, extended, inverse_extended):
                stages["head_conflict"] += 1
                continue
            suffix = typed_cells(packet, track, right, second.tokens[prefix_len:], prefix_len)
            if extend(suffix, extended, inverse_extended):
                stages["suffix_conflict"] += 1
                continue
            if len(forecasts) < FORECAST_FLOOR:
                stages["exact_below_floor"] += 1
                below_floor.append((left, right))
                continue
            stages["qualified"] += 1
            hits[left, right] = replay(
                packet, track, (left, right), (first, second), extended, forecasts, suffix
            )
    return stages, hits, below_floor


def independent_scan(packet, track, first, second, lefts, rights):
    stages, hits, below_floor = Counter(), {}, []
    train_shapes = {}
    for left in lefts:
        glyphs = glyphpart(packet, left)
        train_types = track[left.panel][left.start:left.last + 1]
        tokens = tuple(zip(train_types, first.tokens))
        typed_glyphs = tuple(zip(train_types, glyphs))
        if relations_match(tokens, typed_glyphs):
            train_shapes[left] = tokens, typed_glyphs
    rights_per_panel = Counter(right.panel for right in rights)
    stages["training_conflict"] = sum(
        len(rights) - rights_per_panel[left.panel] for left in lefts if left not in train_shapes
    )
    for left, (trained, training) in train_shapes.items():
        for right in rights:
            if left.panel == right.panel:
                continue
            width = len(second.head)
            directions_head = track[right.panel][right.start:right.start + width]
            target = tuple(zip(directions_head, second.tokens[:width]))
            observed = tuple(zip(directions_head, glyphpart(packet, right, stop=width)))
            predictions = [
                (trained.index(token), idx)
                for idx, token in enumerate(target)
                if second.head[idx] != " " and token in trained
            ]
            if any(training[a] != observed[b] for a, b in predictions):
                stages["forecast_miss"] += 1
                continue
            if not relations_match(trained + target, training + observed):
                stages["head_conflict"] += 1
                continue
            target_types = track[right.panel][right.start:right.last + 1]
            complete = tuple(zip(target_types, glyphpart(packet, right)))
            if not relations_match(trained + tuple(zip(target_types, second.tokens)), training + complete):
                stages["suffix_conflict"] += 1
                continue
            if len(predictions) < FORECAST_FLOOR:
                stages["exact_below_floor"] += 1
                below_floor.append((left, right))
                continue
            stages["qualified"] += 1
            hits[left, right] = tuple(
                (
                    (left.panel, left.start + a, trained[a], training[a]),
                    (right.panel, right.start + b, target[b], observed[b]),
                )
                for a, b in predictions
            )
    return +stages, hits, below_floor


def check_mode(packet, physical, track, independent_track, menus, audit_menus, source, mode):
    heads, abbreviation = source
    spaces, tagged, reverse = mode
    order = heads[::-1] if reverse else heads
    first, second = [make_clause(head, abbreviation, spaces, tagged) for head in order]
    sizes = [len(first.tokens), len(second.tokens)]
    lefts, rights = [menus[length] for length in sizes]
    direct_lefts, direct_rights = [audit_menus[length] for length in sizes]
    assert lefts == direct_lefts and rights == direct_rights
    stages, hits, below = scan(packet, track, first, second, lefts, rights)
    direct, direct_hits, direct_below = independent_scan(
        physical, independent_track, first, second, direct_lefts, direct_rights
    )
    assert stages == direct and below == direct_below
    assert {key: hit["forecasts"] for key, hit in hits.items()} == direct_hits
    return {
        "mode": mode,
        "windows": [len(lefts), len(rights)],
        "stages": dict(stages),
    }, hits


def setup(packet):
    menus = geometry(packet)
    reference = {length: windows(packet, length, independent=True) for length in menus}
    assert menus == reference
    return directions(packet), menus, reference


def flush(packet, window):
    rows = packet.row_pairs[window.panel]
    return window.last + 1 == len(rows) or rows[window.last + 1] != window.row_pair


def screen(packet, physical, track, independent_track, menus, reference, sources, detail=False):
    output = {}
    for arm, source in sources.items():
        rows, pairs, flush_pairs = [], set(), set()
        for mode in MODES:
            row, hits = check_mode(packet, physical, track, independent_track, menus, reference, source, mode)
            for left, right in hits:
                pair = (right, left) if mode[2] else (left, right)
                pairs.add(pair)
                if flush(packet, left) and flush(packet, right):
                    flush_pairs.add(pair)
            if detail:
                row["hits"] = list(hits.values())
            rows.append(row)
        output[arm] = {
            "pairs": len(pairs),
            "flush_pairs": len(flush_pairs),
            "comparisons": sum(sum(row["stages"].values()) for row in rows),
            "modes": rows,
        }
    return output


def choose_control(track, menus, first, second):
    for left in menus[len(first.tokens)]:
        training = set(typed_tokens(track, left, first.tokens))
        for right in menus[len(second.tokens)]:
            if left.panel == right.panel:
                continue
            target = typed_tokens(track, right, second.tokens)
            private = target[:len(second.head)]
            suffix = set(target[len(second.head):])
            trained = [token for token, plain in zip(private, second.head) if plain != " " and token in training]
            fault = next((token for token in trained if token not in suffix), None)
            if len(trained) >= FORECAST_FLOOR and fault is not None:
                return (left, right), fault
    raise AssertionError("no control window pair meets the forecast rule")


def qualify_controls():
    controls = []
    geometry_rows = tuple(tuple(min(i // 27, 3) for i in range(length)) for length in RAW_LENGTHS)
    for case, (arm, mode) in enumerate(product(LITERALS, MODES)):
        rng = random.Random(CONTROL_SEED + case)
        chart = {
            (direction, token): glyph
            for direction in (0, 1)
            for token, glyph in zip(ALPHABET, rng.sample(range(83), len(ALPHABET)))
        }
        pool = sorted(set(range(83)) - set(chart.values()))
        noise = []
        for length in RAW_LENGTHS:
            panel = []
            for _ in range(length):
                panel.append(rng.choice([glyph for glyph in pool if glyph not in panel[-1:]]))
            noise.append(tuple(panel))
        packet = Packet(tuple(noise), geometry_rows)
        track, menus, reference = setup(packet)
        spaces, tagged, reverse = mode
        heads, abbreviation = LITERALS[arm]
        first, second = [
            make_clause(head, abbreviation, spaces, tagged) for head in (heads[::-1] if reverse else heads)
        ]
        intended, fault = choose_control(track, menus, first, second)
        for window, clause in zip(intended, (first, second)):
            packet = patch_window(packet, window, [chart[token] for token in typed_tokens(track, window, clause.tokens)])
        physical = physical_plant(packet)
        positive, hits = check_mode(packet, physical, track, directions(physical), menus, reference, LITERALS[arm], mode)
        actual = hits[intended]
        assert all(chart[direction, token] == glyph for direction, bank in enumerate(actual["charts"]) for token, glyph in bank.items())

        used = {glyph for (direction, _), glyph in chart.items() if direction == fault[0]}
        replacement = min(set(range(83)) - used)
        right = intended[1]
        typed = typed_tokens(track, right, second.tokens)
        glyphs = [replacement if token == fault else chart[token] for token in typed]
        wrong = patch_window(packet, right, glyphs)
        prefix_len = len(second.head)
        assert glyphpart(wrong, right, start=prefix_len) == glyphpart(packet, right, start=prefix_len)
        assert relations_match(typed, tuple((direction, glyph) for (direction, _), glyph in zip(typed, glyphs)))
        training = dict(zip(typed_tokens(track, intended[0], first.tokens), glyphpart(packet, intended[0])))
        assert training[fault] != replacement
        wrong_physical = physical_plant(wrong)
        negative, wrong_hits = check_mode(
            wrong, wrong_physical, track, directions(wrong_physical), menus, reference, LITERALS[arm], mode
        )
        assert intended not in wrong_hits
        controls.append({
            "case": case,
            "seed": CONTROL_SEED + case,
            "arm": arm,
            "positive": positive,
            "negative": negative,
            "replay": actual,
            "wrong_head_token": fault,
            "replacement": replacement,
        })
    return controls


def main():
    start = time.perf_counter()
    controls = qualify_controls()
    packet, physical, hashes = read_eyes()
    track, menus, reference = setup(packet)
    published = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    independent_track = tuple(
        tuple(int(cell["type"] == "down") for cell in published[name]["trigrams"])
        for name in NAMES
    )
    assert all(
        cell["type"] in ("up", "down") for name in NAMES for cell in published[name]["trigrams"]
    )
    assert track == independent_track == directions(physical)
    eyes = screen(packet, physical, track, independent_track, menus, reference, LITERALS, detail=True)
    rng = random.Random(SEAM_SEED)
    nulls = []
    for _ in range(NULL_DRAWS):
        sources = seam_preserving_shuffle(rng)
        rows = screen(packet, physical, track, independent_track, menus, reference, sources)
        assert all(row["comparisons"] == eyes[arm]["comparisons"] for arm, row in rows.items())
        nulls.append({
            arm: {"heads": sources[arm][0], "pairs": row["pairs"], "flush_pairs": row["flush_pairs"]}
            for arm, row in rows.items()
        })
    tails = {
        arm: 1 + sum(draw[arm]["pairs"] >= value["pairs"] for draw in nulls)
        for arm, value in eyes.items()
    }
    result = {
        "input_sha256": hashes,
        "script_sha256": sha256(Path(__file__).read_bytes()),
        "run_note_sha256": sha256(NOTE.read_bytes()),
        "null_seed": SEAM_SEED,
        "controls": controls,
        "eyes": eyes,
        "nulls": nulls,
        "inclusive_tails": tails,
        "tail_denominator": NULL_DRAWS + 1,
        "seconds": time.perf_counter() - start,
    }
    RESULT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({
        "eyes": {arm: {k: v for k, v in row.items() if k != "modes"} for arm, row in eyes.items()},
        "tails": tails, "seconds": result["seconds"],
    }))


if __name__ == "__main__":
    main()
