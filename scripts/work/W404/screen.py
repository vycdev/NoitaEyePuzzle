"""Frozen W404 two-field literal diagnostic. Run from the repository root."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from string import ascii_uppercase
from time import perf_counter
import unicodedata

import replay


ROOT = Path(__file__).resolve().parents[3]
CSV = ROOT / "data/derived/trigrams.csv"
RESULT = ROOT / "results/work/W404/primary.json"
PLANT_WITNESSES = ROOT / "results/work/W404/plant_witnesses.json"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CARRIER_NAMES = tuple(("east" if n[0] == "E" else "west") + n[1] for n in NAMES)


def letters_only(text):
    return "".join(c for c in unicodedata.normalize("NFC", text).upper() if c in ascii_uppercase)


HEAD = letters_only("Presents its compliments to the Ministry")
TAILS = {
    "linked": letters_only("Assuring the Ministry of its highest consideration"),
    "crossed": letters_only("To our great and good friend"),
}
TERMINAL_WIDTH = len("CONSIDERATION")
ANCHORS = ("after_frame_flush", "after_frame_before_last", "second_pair_flush", "second_pair_before_last")


@dataclass(frozen=True)
class Panel:
    glyphs: tuple
    pair_starts: tuple


@dataclass(frozen=True)
class Placement:
    panel: int
    anchor: int
    arm: str
    head: int
    start: int
    end: int


@dataclass(frozen=True)
class Outcome:
    stage: str
    forecast: tuple
    terminal: tuple
    correct: tuple
    injective: bool


def load_csv():
    records = {name: [] for name in CARRIER_NAMES}
    with CSV.open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            name, index, pair, direction, digits, value = (
                row[key] for key in ("message", "index", "row_pair", "type", "digits_base5", "value")
            )
            assert 0 <= int(value) <= 124 and len(digits) == 3 and int(digits, 5) == int(value)
            assert int(index) == len(records[name])
            records[name].append((int(index), int(pair), direction, digits, int(value)))
    packet = []
    for rows in records.values():
        starts = tuple(i for i, pair, _, _, _ in rows if i == 0 or rows[i - 1][1] != pair)
        assert tuple(rows[i][1] for i in starts) == tuple(range(len(starts)))
        packet.append(Panel(tuple(row[-1] for row in rows), starts))
    return tuple(packet), records


def placements(packet):
    menu = []
    for i, panel in enumerate(packet):
        for anchor in range(len(ANCHORS)):
            start = (2, panel.pair_starts[1])[anchor // 2]
            end = (len(panel.glyphs), panel.pair_starts[-1])[anchor % 2]
            for arm, tail in TAILS.items():
                if end - len(tail) >= start + len(HEAD):
                    menu.append(Placement(i, anchor, arm, start, end - len(tail), end))
    return tuple(menu)


def bind(glyphs, text, chart):
    for glyph, letter in zip(glyphs, text):
        if chart.setdefault(glyph, letter) != letter:
            return False
    return True


def evaluate(head_glyphs, tail_glyphs, tail):
    assert len(head_glyphs) == len(HEAD) and len(tail_glyphs) == len(tail)
    head_seen = set(head_glyphs)
    forecast = tuple(i for i, glyph in enumerate(tail_glyphs) if glyph in head_seen)
    terminal = tuple(i for i in forecast if i >= len(tail) - TERMINAL_WIDTH)
    chart = {}
    if not bind(head_glyphs, HEAD, chart):
        return Outcome("head_conflict", forecast, terminal, (), False)

    correct = tuple(i for i in forecast if chart[tail_glyphs[i]] == tail[i])
    if len(forecast) < 10 or not terminal:
        return Outcome("too_few_forecasts", forecast, terminal, correct, False)
    if correct != forecast:
        return Outcome("wrong_forecast", forecast, terminal, correct, False)
    if not bind(tail_glyphs, tail, chart):
        return Outcome("new_glyph_conflict", forecast, terminal, correct, False)
    return Outcome("hit", forecast, terminal, correct, len(set(chart.values())) == len(chart))


def scan(packet, menu, certify=False):
    results = {}
    for row in menu:
        glyphs = packet[row.panel].glyphs
        head = glyphs[row.head : row.head + len(HEAD)]
        tail_glyphs = glyphs[row.start : row.end]
        outcome = evaluate(head, tail_glyphs, TAILS[row.arm])
        if certify:
            expected = replay.evaluate(head, tail_glyphs, row.arm)
            assert (
                outcome.stage, outcome.forecast, outcome.terminal, outcome.correct, outcome.injective
            ) == expected, (row, outcome, expected)
        results[row] = outcome
    return results


def tally(results):
    hit_panels = {arm: set() for arm in TAILS}
    for row, outcome in results.items():
        if outcome.stage == "hit":
            hit_panels[row.arm].add(row.panel)
    return {arm: len(panels) for arm, panels in hit_panels.items()}


def hits(packet, results):
    retained = []
    for row, outcome in results.items():
        if outcome.stage != "hit":
            continue
        glyphs = packet[row.panel].glyphs
        head = glyphs[row.head : row.head + len(HEAD)]
        tail = glyphs[row.start : row.end]
        chart = dict(zip(head + tail, HEAD + TAILS[row.arm]))
        replay.verify_witness(head, tail, row.arm, chart)
        retained.append({"panel": NAMES[row.panel], "anchor": ANCHORS[row.anchor], "arm": row.arm,
                         "raw_head": [row.head, row.head + len(HEAD)], "raw_tail": [row.start, row.end],
                         "forecast": len(outcome.forecast), "terminal": len(outcome.terminal),
                         "injective": outcome.injective, "chart": chart})
    return retained


def mutually_compatible(witnesses):
    return [
        (a["panel"], a["anchor"], b["panel"], b["anchor"])
        for a, b in combinations(witnesses, 2)
        if a["arm"] == b["arm"] == "linked" and a["panel"] != b["panel"]
        and all(a["chart"][g] == b["chart"][g] for g in a["chart"].keys() & b["chart"].keys())
    ]


def null_blocks(packet, menu):
    blocks = []
    for i, panel in enumerate(packet):
        rows = [row for row in menu if row.panel == i]
        intervals = [(row.start, row.end) for row in rows]
        protected = [(row.head, row.head + len(HEAD)) for row in rows]
        split = sorted({point for span in intervals + protected for point in span})
        blocks.append(tuple(
            (a, b) for a, b in zip(split, split[1:])
            if any(start <= a < end for start, end in intervals)
            and not any(start <= a < end for start, end in protected)
        ))
    return tuple(blocks)


def has_double(glyphs):
    return any(a == b for a, b in zip(glyphs, glyphs[1:]))


def shuffle_packet(packet, blocks, rng):
    output = []
    proposals = []
    for panel, spans in zip(packet, blocks):
        for attempt in range(1, 1025):
            sequence = list(panel.glyphs)
            for start, end in spans:
                block = sequence[start:end]
                rng.shuffle(block)
                sequence[start:end] = block
            if not has_double(sequence):
                output.append(Panel(tuple(sequence), panel.pair_starts))
                proposals.append(attempt)
                break
        else:
            raise RuntimeError("position-matched shuffle reached its proposal cap")
    return tuple(output), proposals


def chart_for(palette, rng):
    deck = list(palette)
    rng.shuffle(deck)
    sizes = [4] * 5 + [3] * 21
    chart = {}
    start = 0
    for letter, size in zip(ascii_uppercase, sizes):
        chart[letter] = tuple(deck[start : start + size])
        start += size
    return chart


def encode(text, chart, rng, *, previous=None, head=False):
    wire = []
    seen = set()
    for index, letter in enumerate(text):
        aliases = chart[letter]
        legal = tuple(glyph for glyph in aliases if glyph != previous)
        prefer = ((letter not in seen or rng.random() < 0.75) if head else index % 2 == 0)
        glyph = aliases[0] if prefer and aliases[0] in legal else rng.choice(legal)
        wire.append(glyph)
        seen.add(letter)
        previous = glyph
    return tuple(wire)


def generate_pair(geometry, menu, palette, case):
    rng = Random(404226600 + case)
    chart = chart_for(palette, rng)
    proposals = [[rng.sample(palette, 3) for _ in panel.glyphs] for panel in geometry]
    planted_rng = Random(404326600 + case)
    mate_rng = Random(404426600 + case)
    selected = []
    head_wires = {}
    for panel, anchor in ((case % 9, case % 4), ((case + 1 + case // 9) % 9, 3 - case % 4)):
        eligible = [row for row in menu if row.panel == panel and row.arm == "linked"]
        row = min(eligible, key=lambda row: (row.anchor - anchor) % 4)
        selected.append(row)
        head_wires[panel] = encode(HEAD, chart, planted_rng, previous=66 if row.head == 2 else None, head=True)

    def packet_for(arm, tail_chart, alias_rng):
        output = []
        keys = []
        declarations = []
        for i, panel in enumerate(geometry):
            sequence = [None] * len(panel.glyphs)
            sequence[:2] = panel.glyphs[:2]
            row_chart = [chart] * len(sequence)
            expected = [None] * len(sequence)
            if i in head_wires:
                anchor = next(row.anchor for row in selected if row.panel == i)
                row = next(row for row in menu if (row.panel, row.anchor, row.arm) == (i, anchor, arm))
                declarations.append(row)
                head_end = row.head + len(HEAD)
                sequence[row.head : head_end] = head_wires[i]
                expected[row.head : head_end] = HEAD
                tail_text = TAILS[arm]
                sequence[row.start : row.end] = encode(
                    tail_text, tail_chart, alias_rng, previous=sequence[row.start - 1]
                )
                expected[row.start : row.end] = tail_text
                row_chart[row.start : row.end] = [tail_chart] * len(tail_text)
            for j in range(2, len(sequence)):
                if sequence[j] is None:
                    following = sequence[j + 1] if j + 1 < len(sequence) else None
                    sequence[j] = next(g for g in proposals[i][j] if g not in (sequence[j - 1], following))
            inverse = {
                id(key): {glyph: (letter, ordinal) for letter, bank in key.items() for ordinal, glyph in enumerate(bank)}
                for key in (chart, tail_chart)
            }
            tokens = [inverse[id(key)][glyph] for key, glyph in zip(row_chart, sequence)]
            assert all(letter is None or letter == token[0] for letter, token in zip(expected, tokens))
            keys.append((tokens, row_chart))
            output.append(Panel(tuple(sequence), panel.pair_starts))
        return tuple(output), declarations, keys

    base = packet_for("linked", chart, planted_rng)
    mate_arm = "crossed" if case % 2 == 0 else "linked"
    mate_chart = chart if case % 2 == 0 else chart_for(palette, Random(404526600 + case))
    mate = packet_for(mate_arm, mate_chart, mate_rng)
    return base, mate


def pack_plant_witnesses(keys):
    banks = []
    panels = []
    for (tokens, row_chart) in keys:
        for chart in row_chart:
            if chart not in banks:
                banks.append(chart)
        panels.append({"text": "".join(token[0] for token in tokens),
                       "alias": "".join(str(token[1]) for token in tokens)})
    return {"banks": banks, "panels": panels}


def row_receipts(results):
    return [
        {"panel": NAMES[row.panel], "anchor": ANCHORS[row.anchor], "arm": row.arm,
         "head_start": row.head, "tail_start": row.start, "tail_end_exclusive": row.end,
         "first_failure": None if outcome.stage == "hit" else outcome.stage,
         "forecast_positions": outcome.forecast, "terminal_positions": outcome.terminal,
         "correct_positions": None if outcome.stage == "head_conflict" else outcome.correct,
         "injective_hit": outcome.injective}
        for row, outcome in results.items()
    ]


def main(utc):
    begin = perf_counter()
    packet, csv_records = load_csv()
    physical = replay.audit_carriers(csv_records, packet)
    menu = placements(packet)
    assert replay.audit_menu(packet, menu) == len(menu)
    palette = sorted({glyph for panel in packet for glyph in panel.glyphs})
    assert len(palette) == 83 and all(panel.glyphs[1] == 66 and not has_double(panel.glyphs) for panel in packet)
    assert sum(len(panel.glyphs) for panel in packet) == 1036
    assert HEAD == replay.LITERAL_HEAD and TAILS == replay.LITERAL_TAILS
    assert tuple(map(len, (HEAD, *TAILS.values()))) == (35, 44, 23)
    replay.audit_injective(evaluate)
    blocks = null_blocks(packet, menu)

    plants = []
    witnesses = []
    failed_controls = []
    plant_seconds = perf_counter()
    for case in range(24):
        items = generate_pair(packet, menu, palette, case)
        case_info = {"case": case, "mate_type": "switch" if case % 2 == 0 else "split"}
        case_witnesses = {"case": case}
        for index, (plant, declared, keys) in enumerate(items):
            role = "base" if index == 0 else "mate"
            want_arm = "linked" if index == 0 else ("crossed" if case % 2 == 0 else None)
            assert sorted({glyph for panel in plant for glyph in panel.glyphs}) == palette
            replay.verify_plant(plant, declared, keys, physical)
            case_witnesses[role] = pack_plant_witnesses(keys)
            outcomes = scan(plant, menu, certify=True)
            selected = {row for row, outcome in outcomes.items() if outcome.stage == "hit"}
            expected = set(declared) if want_arm is not None else set()
            if selected != expected:
                failed_controls.append([case, role])
            case_info[role] = {
                "declared": [[NAMES[row.panel], ANCHORS[row.anchor], row.arm] for row in declared],
                "declared_outcomes": [outcomes[row].stage for row in declared],
                "forecast_counts": [len(outcomes[row].forecast) for row in declared],
                "terminal_counts": [len(outcomes[row].terminal) for row in declared],
                "hit_counts": tally(outcomes),
                "hit_placements": [[NAMES[row.panel], ANCHORS[row.anchor], row.arm]
                                   for row in sorted(selected, key=lambda row: (row.panel, row.anchor, row.arm))],
            }
        plants.append(case_info)
        witnesses.append(case_witnesses)
    plant_seconds = perf_counter() - plant_seconds

    eye_results = scan(packet, menu, certify=True)
    eye_hits = hits(packet, eye_results)
    observed = tally(eye_results)
    draws = []
    max_proposals = [0] * len(NAMES)
    total_proposals = [0] * len(NAMES)
    rng = Random(4042266399)
    null_seconds = perf_counter()
    for _ in range(399):
        shuffled, proposals = shuffle_packet(packet, blocks, rng)
        replay.verify_shuffle(packet, shuffled, menu, blocks)
        draws.append(tally(scan(shuffled, menu, certify=True)))
        max_proposals = list(map(max, zip(max_proposals, proposals)))
        total_proposals = [a + b for a, b in zip(total_proposals, proposals)]
    null_seconds = perf_counter() - null_seconds
    exceed = sum(max(counts.values()) >= observed["linked"] for counts in draws)
    receipt = {
        "utc": utc,
        "inputs": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest()
                   for path in (CSV, replay.JSON_PATH)},
        "phrases": {"head": HEAD, **TAILS},
        "geometry": {name: {"length": len(panel.glyphs), "row_pair_starts": panel.pair_starts}
                     for name, panel in zip(NAMES, packet)},
        "menu_size": len(menu),
        "eye": {"counts": observed, "rows": row_receipts(eye_results), "hits": eye_hits,
                "compatible_cross_panel_linked_hits": mutually_compatible(eye_hits),
                "stage_counts": dict(Counter(f"{row.arm}:{outcome.stage}" for row, outcome in eye_results.items()))},
        "plants": plants,
        "failed_controls": failed_controls,
        "eye_null": {"blocks": dict(zip(NAMES, blocks)), "draws": draws, "exceed": exceed,
                     "inclusive_tail": (1 + exceed) / 400,
                     "max_panel_proposals": dict(zip(NAMES, max_proposals)),
                     "total_panel_proposals": dict(zip(NAMES, total_proposals))},
        "verify": {"physical_eye_cells": 3 * sum(len(panel.glyphs) for panel in packet),
                   "trigrams": sum(len(panel.glyphs) for panel in packet),
                   "plant_roundtrip_trigrams": 48 * sum(len(panel.glyphs) for panel in packet),
                   "independent_scans": len(menu) * (1 + 48 + len(draws)),
                   "nested_injectivity_fixtures": 2},
        "timing_seconds": {"plants": plant_seconds, "eye_null": null_seconds, "total": perf_counter() - begin},
    }
    RESULT.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    PLANT_WITNESSES.write_text(json.dumps(witnesses, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("utc", "menu_size", "failed_controls", "verify", "timing_seconds")}))
    print(json.dumps({"eye_counts": observed, "eye_tail": receipt["eye_null"]["inclusive_tail"]}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    main(parser.parse_args().utc)
