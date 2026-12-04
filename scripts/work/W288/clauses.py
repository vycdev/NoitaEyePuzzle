#!/usr/bin/env python3
"""Screen two fixed Genoese clause pairs at physical Eye row-pair ends."""

import csv
import hashlib
import io
import json
import random
import string
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass
from itertools import groupby, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W101"))
from crib_screen import extend
from corpus import NAMES, triangles

PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
RAW_LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
LITERALS = {
    "expanded": (("SUB PENA DUPLI", "INTRARE"), "ET CETERA"),
    "short": (("RENUNCIANS", "PRIVILEGIO FORI"), "ETC"),
}
MODES = tuple(product((False, True), repeat=3))
ALPHABET = string.ascii_uppercase + " #"
NULL_SEED = 2026120428822666
NULL_DRAWS = 199
CONTROL_SEED = 288226660
FORECAST_FLOOR = 3
CUTOFF = 24
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
RESULT = ROOT / "results/work/W288/primary.json"
NOTE = ROOT / "notes/work/WORK_W288.md"


@dataclass(frozen=True)
class Clause:
    head: str
    tail: str
    tokens: str

    @property
    def plain(self):
        return self.head + self.tail


@dataclass(frozen=True, order=True)
class Window:
    panel: int
    row_pair: int
    start: int
    last: int


@dataclass(frozen=True)
class Packet:
    values: tuple
    row_pairs: tuple


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def make_clause(head, abbreviation, spaces, tagged):
    if spaces:
        tail = " " + abbreviation
    else:
        head, tail = head.replace(" ", ""), abbreviation.replace(" ", "")
    plaintext = head + tail
    assert set(plaintext) <= set(string.ascii_uppercase + " ")
    encoded = []
    for symbol in plaintext:
        if tagged and symbol != " " and encoded and encoded[-1] == symbol:
            encoded.append("#")
        else:
            encoded.append(symbol)
    return Clause(head, tail, "".join(encoded))


def make_windows(packet, length):
    windows = []
    for panel, row_pairs in enumerate(packet.row_pairs):
        for pair, cells in groupby(range(len(row_pairs)), key=row_pairs.__getitem__):
            indices = tuple(cells)
            end = indices[-1]
            start = end - length + 1
            if end > CUTOFF and start >= max(1, indices[0]):
                windows.append(Window(panel, pair, start, end))
    return windows


def physical_windows(packet, length):
    windows = []
    for panel, row_pairs in enumerate(packet.row_pairs):
        for start in range(1, len(row_pairs) - length + 1):
            last = start + length - 1
            if last <= CUTOFF:
                continue
            pair = row_pairs[last]
            if any(row_pairs[cell] != pair for cell in range(start, last + 1)):
                continue
            if last + 1 == len(row_pairs) or row_pairs[last + 1] != pair:
                windows.append(Window(panel, pair, start, last))
    return windows


def glyphpart(packet, window, start=0, stop=None):
    end = window.last + 1 if stop is None else window.start + stop
    return packet.values[window.panel][window.start + start:end]


def cells(packet, window, tokens, start=0):
    actual = glyphpart(packet, window, start, start + len(tokens))
    assert len(actual) == len(tokens)
    return tuple(
        (window.panel, window.start + offset, token, glyph)
        for offset, (token, glyph) in enumerate(zip(tokens, actual), start)
    )


def forecast_map(left_chart, head_cells, plaintext):
    return tuple(
        (left_chart[cell[2]], cell)
        for cell, plain in zip(head_cells, plaintext)
        if plain != " " and cell[2] in left_chart
    )


def spell(tokens):
    decoded = []
    for token in tokens:
        if token == "#":
            assert decoded and decoded[-1] in string.ascii_uppercase
            decoded.append(decoded[-1])
        else:
            decoded.append(token)
    return "".join(decoded)


def checked_hit(left, right, training, target, predictions, forward, packet, first, second):
    chart = {token: cell[3] for token, cell in forward.items()}
    inverse = {glyph: token for token, glyph in chart.items()}
    assert len(chart) == len(inverse)
    for window, clause in ((left, first), (right, second)):
        observed = glyphpart(packet, window)
        assert tuple(chart[token] for token in clause.tokens) == observed
        assert spell(inverse[glyph] for glyph in observed) == clause.plain
    trained_tokens = {cell[2] for cell in training}
    suffix = target[len(second.head):]
    return {
        "windows": [window_dict(window, packet) for window in (left, right)],
        "chart": chart,
        "replay": [first.plain, second.plain],
        "forecasts": predictions,
        "suffix_cells": len(suffix),
        "suffix_forecast_from_training": sum(cell[2] in trained_tokens for cell in suffix),
    }


def scan(packet, first, second, lefts, rights):
    stages, hits = {}, {}
    floor = sum(
        plain != " " and token in first.tokens
        for plain, token in zip(second.head, second.tokens)
    )
    for left in lefts:
        training = cells(packet, left, first.tokens)
        train_forward, train_inverse = {}, {}
        conflict = extend(training, train_forward, train_inverse)
        for right in rights:
            if left.panel == right.panel:
                continue
            key = left, right
            if conflict:
                stages[key] = "training_conflict"
                continue
            if floor < FORECAST_FLOOR:
                stages[key] = "forecast_floor"
                continue
            head = cells(packet, right, second.tokens[:len(second.head)])
            forecasts = forecast_map(train_forward, head, second.head)
            assert len(forecasts) == floor
            if any(source[3] != target[3] for source, target in forecasts):
                stages[key] = "forecast_miss"
                continue
            forward, inverse = train_forward.copy(), train_inverse.copy()
            if extend(head, forward, inverse):
                stages[key] = "head_conflict"
                continue
            # The forecast path does not access the target abbreviation until here.
            suffix = cells(packet, right, second.tokens[len(second.head):], len(second.head))
            if extend(suffix, forward, inverse):
                stages[key] = "suffix_conflict"
                continue
            stages[key] = "qualified"
            hits[key] = checked_hit(
                left, right, training, head + suffix, forecasts, forward, packet, first, second
            )
    return stages, hits, floor


def relations_match(tokens, glyphs):
    """Audit the equality and inequality of every pair of aligned cells."""
    assert len(tokens) == len(glyphs)
    for index, (token, glyph) in enumerate(zip(tokens, glyphs)):
        for prior in range(index):
            if (tokens[prior] == token) != (glyphs[prior] == glyph):
                return False
    return True


def audit(packet, first, second, lefts, rights):
    stages, predictions = {}, {}
    head_length = len(second.head)
    private = second.tokens[:head_length]
    positions = []
    for index, token in enumerate(private):
        if second.head[index] != " ":
            earlier = next((i for i, t in enumerate(first.tokens) if t == token), None)
            if earlier is not None:
                positions.append((earlier, index))
    for left in lefts:
        training = glyphpart(packet, left)
        training_ok = relations_match(first.tokens, training)
        for right in rights:
            if left.panel == right.panel:
                continue
            key = left, right
            if not training_ok:
                stages[key] = "training_conflict"
                continue
            if len(positions) < FORECAST_FLOOR:
                stages[key] = "forecast_floor"
                continue
            head = glyphpart(packet, right, stop=head_length)
            if any(training[a] != head[b] for a, b in positions):
                stages[key] = "forecast_miss"
                continue
            if not relations_match(first.tokens + private, training + head):
                stages[key] = "head_conflict"
                continue
            complete = glyphpart(packet, right)
            if not relations_match(first.tokens + second.tokens, training + complete):
                stages[key] = "suffix_conflict"
                continue
            stages[key] = "qualified"
            predictions[key] = tuple(
                (
                    (left.panel, left.start + a, first.tokens[a], training[a]),
                    (right.panel, right.start + b, second.tokens[b], head[b]),
                )
                for a, b in positions
            )
            interpolation = tuple(
                training[first.tokens.index(token)] if token in first.tokens else complete[index]
                for index, token in enumerate(second.tokens)
            )
            assert interpolation == complete
    return stages, predictions, len(positions)


def window_dict(window, packet):
    fields = asdict(window)
    fields["panel"] = PANELS[window.panel]
    fields["whole_body_end"] = window.last == len(packet.values[window.panel]) - 1
    return fields


def check_mode(csv_packet, physical_packet, heads, abbreviation, mode, detail=False):
    spaces, tagged, reverse = mode
    ordered = heads[::-1] if reverse else heads
    first, second = [make_clause(head, abbreviation, spaces, tagged) for head in ordered]
    lefts = make_windows(csv_packet, len(first.tokens))
    rights = make_windows(csv_packet, len(second.tokens))
    audit_lefts = physical_windows(physical_packet, len(first.tokens))
    audit_rights = physical_windows(physical_packet, len(second.tokens))
    assert lefts == audit_lefts and rights == audit_rights
    stages, hits, potential_floor = scan(csv_packet, first, second, lefts, rights)
    independent, predicted, direct_floor = audit(physical_packet, first, second, audit_lefts, audit_rights)
    assert stages == independent and potential_floor == direct_floor
    assert {key: hit["forecasts"] for key, hit in hits.items()} == predicted

    row = {
        "spaces": spaces,
        "tagged": tagged,
        "reverse": reverse,
        "lengths": [len(first.tokens), len(second.tokens)],
        "possible_forecasts": potential_floor,
        "windows_per_role": [len(lefts), len(rights)],
        "stages": dict(Counter(stages.values())),
    }
    if detail:
        row["role_details"] = [
            {
                "plain": clause.plain,
                "tokens": clause.tokens,
                "whole_body_ends": sum(w.last == len(csv_packet.values[w.panel]) - 1 for w in ws),
                "after_cell_24_in_full": sum(w.start > CUTOFF for w in ws),
                "standalone": [
                    window_dict(w, csv_packet)
                    for w in ws
                    if relations_match(clause.tokens, glyphpart(csv_packet, w))
                ],
            }
            for clause, ws in ((first, lefts), (second, rights))
        ]
        row["hits"] = list(hits.values())
    return row, stages, hits


def screen(csv_packet, physical_packet, literals, detail=False):
    output = {}
    for arm, (heads, abbreviation) in literals.items():
        comparisons, scored, rows = 0, set(), []
        for mode in MODES:
            row, stages, hits = check_mode(csv_packet, physical_packet, heads, abbreviation, mode, detail)
            comparisons += len(stages)
            scored.update((right, left) if mode[2] else (left, right) for left, right in hits)
            rows.append(row)
        output[arm] = {"comparisons": comparisons, "score": len(scored), "modes": rows}
    return output


def decode_physical(rows_by_panel):
    reconstructed = tuple(triangles(rows) for rows in rows_by_panel)
    return Packet(
        tuple(tuple(cell["value"] for cell in panel) for panel in reconstructed),
        tuple(tuple(cell["row_pair"] for cell in panel) for panel in reconstructed),
    ), reconstructed


def read_eyes():
    raw_csv, raw_json = CSV.read_bytes(), JSON.read_bytes()
    csv_panels = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(raw_csv.decode("utf-8-sig"))):
        panel = csv_panels[row["message"]]
        assert int(row["index"]) == len(panel)
        panel.append((int(row["row_pair"]), row["type"], row["digits_base5"], int(row["value"])))
    csv_packet = Packet(
        tuple(tuple(cell[3] for cell in panel) for panel in csv_panels.values()),
        tuple(tuple(cell[0] for cell in panel) for panel in csv_panels.values()),
    )
    messages = json.loads(raw_json)["messages"]
    physical_packet, triangles_by_panel = decode_physical([messages[name]["rows"] for name in NAMES])
    assert csv_packet == physical_packet
    assert tuple(map(len, csv_packet.values)) == RAW_LENGTHS
    for name, reconstructed in zip(NAMES, triangles_by_panel):
        assert reconstructed == messages[name]["trigrams"]
        replay = [
            (cell["row_pair"], cell["type"], "".join(map(str, cell["digits"])), cell["value"])
            for cell in reconstructed
        ]
        assert replay == csv_panels[name]
    return csv_packet, physical_packet, {CSV.name: sha256(raw_csv), JSON.name: sha256(raw_json)}


def physical_plant(packet):
    rows_by_panel = []
    for panel, row_pairs in zip(packet.values, packet.row_pairs):
        rows = []
        for _, indices in groupby(range(len(panel)), key=row_pairs.__getitem__):
            upper, lower = [], []
            for index, raw in enumerate(indices):
                a, rem = divmod(panel[raw], 25)
                b, c = divmod(rem, 5)
                if index % 2 == 0:
                    upper.extend((a, b))
                    lower.append(c)
                else:
                    upper.append(c)
                    lower.extend((b, a))
            rows.extend((upper, lower))
        rows_by_panel.append(rows)
    physical, _ = decode_physical(rows_by_panel)
    assert physical == packet
    return physical


def patch_window(packet, w, glyphs):
    panels = list(packet.values)
    source = panels[w.panel]
    panels[w.panel] = source[:w.start] + tuple(glyphs) + source[w.start + len(glyphs):]
    return Packet(tuple(panels), packet.row_pairs)


def make_control(case, heads, abbreviation, mode):
    spaces, tagged, reverse = mode
    order = (1, 0) if reverse else (0, 1)
    first, second = [make_clause(heads[i], abbreviation, spaces, tagged) for i in order]
    rng = random.Random(CONTROL_SEED + case)
    chart = dict(zip(ALPHABET, rng.sample(range(83), len(ALPHABET))))
    background = sorted(set(range(83)) - set(chart.values()))
    panels, geometry = [], []
    for length in RAW_LENGTHS:
        cells_in_panel = []
        for _ in range(length):
            cells_in_panel.append(rng.choice([g for g in background if g not in cells_in_panel[-1:]]))
        panels.append(tuple(cells_in_panel))
        geometry.append(tuple(min(cell // 27, 3) for cell in range(length)))
    packet = Packet(tuple(panels), tuple(geometry))
    intended = []
    for i, clause, panel in zip(order, (first, second), (case % 9, (case + 3) % 9)):
        options = [w for w in make_windows(packet, len(clause.tokens)) if w.panel == panel]
        w = options[(case + i) % len(options)]
        intended.append(w)
        packet = patch_window(packet, w, [chart[token] for token in clause.tokens])

    private, suffix = second.tokens[:len(second.head)], second.tokens[len(second.head):]
    choices = sorted((set(private) & set(string.ascii_uppercase)) - set(suffix))
    trained = next(token for token in choices if token in first.tokens)
    other = next(token for token in choices if token != trained)
    permuted = private.translate(str.maketrans(trained + other, other + trained))
    negative = patch_window(packet, intended[1], [chart[token] for token in permuted])
    assert glyphpart(negative, intended[1], len(private)) == glyphpart(packet, intended[1], len(private))
    assert relations_match(second.tokens, glyphpart(negative, intended[1]))
    return packet, negative, tuple(intended), chart, (trained, other)


def qualify_controls():
    reports = []
    for case, (arm, mode) in enumerate(product(LITERALS, MODES)):
        heads, abbreviation = LITERALS[arm]
        planted, wrong, intended, chart, exchanged = make_control(case, heads, abbreviation, mode)
        positive, _, positive_hits = check_mode(planted, physical_plant(planted), heads, abbreviation, mode)
        negative, negative_stages, negative_hits = check_mode(wrong, physical_plant(wrong), heads, abbreviation, mode)
        assert intended in positive_hits and intended not in negative_hits
        assert negative_stages[intended] == "forecast_miss"
        selected = positive_hits[intended]
        assert all(chart[token] == glyph for token, glyph in selected["chart"].items())
        reports.append({
            "case": case,
            "arm": arm,
            "seed": CONTROL_SEED + case,
            "intended": selected,
            "wrong_head_exchange": exchanged,
            "wrong_head_stage": negative_stages[intended],
            "positive": positive,
            "negative": negative,
        })
    return reports


def shuffle_head(head, rng):
    words = []
    for word in head.split():
        letters = list(word)
        rng.shuffle(letters)
        words.append("".join(letters))
    return " ".join(words)


def shuffle_literals(rng):
    return {
        arm: (tuple(shuffle_head(head, rng) for head in heads), abbreviation)
        for arm, (heads, abbreviation) in LITERALS.items()
    }


def main():
    begin = time.perf_counter()
    controls = qualify_controls()
    csv_packet, physical_packet, hashes = read_eyes()
    eyes = screen(csv_packet, physical_packet, LITERALS, detail=True)
    assert all(
        mode["possible_forecasts"] >= FORECAST_FLOOR
        for arm in eyes.values()
        for mode in arm["modes"]
    )
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(NULL_DRAWS):
        shuffled = shuffle_literals(rng)
        scores = screen(csv_packet, physical_packet, shuffled)
        nulls.append({
            "heads": {arm: heads for arm, (heads, _) in shuffled.items()},
            "scores": {arm: row["score"] for arm, row in scores.items()},
            "stages": {arm: [mode["stages"] for mode in row["modes"]] for arm, row in scores.items()},
        })
        assert all(row["comparisons"] == eyes[arm]["comparisons"] for arm, row in scores.items())
    tails = {
        arm: [1 + sum(null["scores"][arm] >= row["score"] for null in nulls), 1 + NULL_DRAWS]
        for arm, row in eyes.items()
    }
    result = {
        "python": sys.version.split()[0],
        "inputs_sha256": hashes,
        "script_sha256": sha256(Path(__file__).read_bytes()),
        "run_note_sha256": sha256(NOTE.read_bytes()),
        "literals": LITERALS,
        "row_pair_lengths": [list(Counter(row_pairs).values()) for row_pairs in csv_packet.row_pairs],
        "controls": controls,
        "eyes": eyes,
        "null_seed": NULL_SEED,
        "nulls": nulls,
        "tails": tails,
        "seconds": time.perf_counter() - begin,
    }
    RESULT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({
        "scores": {arm: row["score"] for arm, row in eyes.items()},
        "comparisons": {arm: row["comparisons"] for arm, row in eyes.items()},
        "tails": tails,
        "seconds": result["seconds"],
    }))


if __name__ == "__main__":
    main()
