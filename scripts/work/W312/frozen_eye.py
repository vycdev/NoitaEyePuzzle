#!/usr/bin/env python3
"""Verify W297, launch its once-only Eye ticket, and replay the result."""

import argparse
import csv
import hashlib
import io
import json
import math
import platform
import sys
import time
from collections import Counter
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
W297 = ROOT / "scripts/work/W297"
FREEZE = ROOT / "results/work/W297/freeze.json"
FREEZE_SHA256 = "3197fec0dcdb4a3804fd4225076272df6b9ded1b803786704f1ea8ff00247074"
OUT = ROOT / "results/work/W312"
BULK = ROOT / "generated/work_W312/scratch"
INPUT = BULK / "eye_input.json"
OUTPUT = BULK / "eye_output.json"
STARTED = BULK / "eye_invocation.json"
SEALED = BULK / "eye_seal.json"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
PANELS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
TICKET = "Q01"
KEYS = (
    (1, (0, 1, 2, 3)),
    (23, (0, 4, 8, 12)),
    (41, (1, 5, 9, 13)),
    (82, (0, 7, 12, 16)),
)


class Triangle(NamedTuple):
    pair: int
    direction: str
    digits: tuple
    coordinates: tuple

    @property
    def value(self):
        a, b, c = self.digits
        return (a * 5 + b) * 5 + c


def fingerprint(raw):
    return {"size": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def check_pins():
    raw = FREEZE.read_bytes()
    assert fingerprint(raw)["sha256"] == FREEZE_SHA256
    frozen = json.loads(raw)
    for path, declared in frozen["pins"].items():
        assert fingerprint((ROOT / path).read_bytes()) == declared, path
    return frozen


# Verify the pin manifest before importing or running its code.
FROZEN = check_pins()
sys.path.insert(0, str(W297))
import audit
import clock_search
import protocol
import sampling

from protocol import (
    BASE, BODIES, CPU_SECONDS, DOSE, HALF, INCREMENTS, LENGTHS, MOD, PALETTES,
    PERIOD, SIZE, TERMS, TRAIN, dumps, read, utc, write,
)

assert {Path(module.__file__).resolve().parent for module in
        (audit, clock_search, protocol, sampling)} == {W297}
for module in ("spec", "samples", "selector", "rotation", "source", "core",
               "lag4_isomorph_precision", "class_xgak"):
    path = Path(sys.modules[module].__file__).resolve().relative_to(ROOT)
    assert str(path) in FROZEN["pins"], path


def build_counts():
    live_settings = {
        "baseline": list(BASE),
        "increments": list(INCREMENTS),
        "key_menu": SIZE,
        "lengths": list(LENGTHS),
        "palettes": {name: sorted(palette) for name, palette in PALETTES.items()},
        "training": list(TRAIN),
        "cpu_seconds_per_packet": CPU_SECONDS,
        "python": platform.python_version(),
    }
    for setting, live in live_settings.items():
        assert FROZEN[setting] == live, setting
    assert HALF == 17 and PERIOD == 34 and DOSE == 4 and TERMS == 1009
    assert FROZEN["cutoffs"] == {"EN": None, "FI": None}
    books = sampling.load_books()
    independent_books = audit.independent_books()
    assert books == independent_books
    counts = sampling.train(books, TRAIN)
    assert counts == audit.independent_counts(independent_books)
    assert fingerprint(dumps(counts))["sha256"] == FROZEN["counts_sha256"]
    return counts


def walk_rows(rows):
    assert len(rows) % 2 == 0
    used = set()
    cells = []
    for row in range(0, len(rows), 2):
        for col in range(0, max(len(rows[row]), len(rows[row + 1])), 3):
            placements = (
                ("up", ((row, col), (row, col + 1), (row + 1, col))),
                ("down", ((row + 1, col + 2), (row + 1, col + 1), (row, col + 2))),
            )
            for direction, sites in placements:
                present = [c < len(rows[r]) for r, c in sites]
                if not any(present):
                    continue
                assert all(present) and used.isdisjoint(sites), (row, col, direction)
                digits = tuple(rows[r][c] for r, c in sites)
                assert all(digit in range(5) for digit in digits)
                cells.append(Triangle(row // 2, direction, digits, sites))
                used.update(sites)
    assert len(used) == sum(map(len, rows))
    return cells


def parse_csv(raw):
    by_panel = {panel: [] for panel in PANELS}
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""))
    assert reader.fieldnames == ["message", "index", "row_pair", "type", "digits_base5", "value"]
    for row in reader:
        cells = by_panel[row["message"]]
        assert int(row["index"]) == len(cells)
        digits = row["digits_base5"]
        value = int(row["value"])
        assert len(digits) == 3 and int(digits, 5) == value
        cells.append((int(row["row_pair"]), row["type"], tuple(map(int, digits)), value))
    return by_panel


def assemble(csv_cells, rows, chart=None):
    frames, canonical, physical = [], [], []
    for panel in PANELS:
        walked = walk_rows(rows[panel])
        csv_body = csv_cells[panel]
        assert [(g.pair, g.direction, g.digits, g.value) for g in walked] == csv_body, panel
        frames.append(walked[0].value)
        canonical.append([cell[3] for cell in csv_body[1:]])
        physical.append(walked)
    assert tuple(map(len, canonical)) == LENGTHS
    if chart is None:
        chart = sorted({value for body in canonical for value in body})
    assert len(chart) == MOD
    ranks = {value: i for i, value in enumerate(chart)}
    packet = [[ranks[value] for value in body] for body in canonical]
    return packet, frames, chart, physical


def eye_frame():
    csv_raw = CSV.read_bytes()
    json_raw = JSON.read_bytes()
    csv_cells = parse_csv(csv_raw)
    messages = json.loads(json_raw)["messages"]
    assert set(messages) == set(PANELS)
    rows = {panel: messages[panel]["rows"] for panel in PANELS}
    packet, frames, chart, physical = assemble(csv_cells, rows)
    for panel, walked in zip(PANELS, physical):
        assert [cell.value for cell in walked] == messages[panel]["values"], panel
    sources = {
        str(path.relative_to(ROOT)): fingerprint(raw)
        for path, raw in ((CSV, csv_raw), (JSON, json_raw))
    }
    return packet, frames, chart, physical, rows, csv_cells, sources


def digits_for(value):
    a, remainder = divmod(value, 25)
    return a, *divmod(remainder, 5)


def replay_physical(cipher, frames, chart, physical, rows):
    for panel, body, frame, placements in zip(PANELS, cipher, frames, physical):
        raw = [frame, *[chart[rank] for rank in body]]
        rebuilt = [[None] * len(row) for row in rows[panel]]
        assert len(raw) == len(placements)
        for value, triangle in zip(raw, placements):
            for (row, col), digit in zip(triangle.coordinates, digits_for(value)):
                rebuilt[row][col] = digit
        assert rebuilt == rows[panel], panel


def verify_census(packet, row, counts, frame):
    audit.check_solution(packet, row, audit.independent_scores(counts), FROZEN["cutoffs"])
    for candidate in row["census"]:
        delta, phases = candidate["key"]
        reencrypted = audit.physical(candidate["text"], dict.fromkeys(phases, delta))
        assert reencrypted == packet
        replay_physical(reencrypted, *frame)


def synthetic_frame(packet):
    rows = {}
    csv_text = io.StringIO(newline="")
    writer = csv.writer(csv_text)
    writer.writerow(["message", "index", "row_pair", "type", "digits_base5", "value"])
    for b, (panel, body) in enumerate(zip(PANELS, packet)):
        raw = [MOD + b, *body]
        panel_rows = []
        for start in range(0, len(raw), 8):
            top, bottom = [], []
            chunk = raw[start:start + 8]
            for i, value in enumerate(chunk):
                first, second, third = digits_for(value)
                if i % 2 == 0:
                    top.extend((first, second))
                    bottom.append(third)
                else:
                    top.append(third)
                    bottom.extend((second, first))
                writer.writerow((panel, start + i, start // 8, ("up", "down")[i % 2],
                                 f"{first}{second}{third}", value))
            panel_rows.extend((top, bottom))
        rows[panel] = panel_rows
    csv_cells = parse_csv(csv_text.getvalue().encode("utf-8"))
    rebuilt, frames, chart, physical = assemble(csv_cells, rows, list(range(MOD)))
    assert rebuilt == packet
    return rebuilt, (frames, chart, physical, rows)


def fixed_half_violations(packet, csv_cells, chart):
    rank = {value: index for index, value in enumerate(chart)}
    result = {}
    for language, palette in PALETTES.items():
        running = []
        indexed = []
        for name, panel, body in zip(BODIES, PANELS, packet):
            for t, (cipher, (half, phase, shift)) in enumerate(zip(body, audit.clock(len(body)))):
                plain = (cipher - shift) % MOD
                if half == 0 and plain not in palette:
                    running.append((name, t, phase, cipher, plain))
            for raw_index, (_, _, _, glyph) in enumerate(csv_cells[panel][1:], start=1):
                t = raw_index - 1
                phase = t % 34
                if phase < 17:
                    cipher = rank[glyph]
                    plain = (cipher - sum(INCREMENTS[:phase])) % 83
                    if plain not in palette:
                        indexed.append((name, t, phase, cipher, plain))
        assert running == indexed
        result[language] = {
            "cells": running,
            "by_body": dict(Counter(name for name, *_ in running)),
            "by_phase": dict(Counter(phase for _, _, phase, _, _ in running)),
            "t_ge_1": sum(t >= 1 for _, t, *_ in running),
            "t_ge_24": sum(t >= 24 for _, t, *_ in running),
        }
    return result


def controls():
    started, timer = utc(), time.process_time()
    OUT.mkdir(parents=True, exist_ok=True)
    counts = build_counts()
    tables = clock_search.models(counts)
    summaries = []
    for language, palette in PALETTES.items():
        letters = sorted(palette)
        for k, (delta, phases) in enumerate(KEYS):
            plain = [
                [letters[(7 * t + 11 * b + 3 * k) % len(letters)] for t in range(length)]
                for b, length in enumerate(LENGTHS)
            ]
            plain[0][0] = 26 if language == "FI" else 25
            for body in plain:
                body[15] = 29
            second = dict.fromkeys(phases, delta)
            parent = [sampling.encode(body, second) for body in plain]
            assert audit.physical(plain, second) == parent
            assert all(body[0] != 66 and body[15] == 66 for body in parent)
            arms = {
                "plant": (),
                "head": ((8, 0, 66),),
                "late_fixed": ((7, 34, 66),),
                "late_mutable": ((0, 17, 0), (1, 17, 27), (2, 17, 54)),
            }
            for arm, edits in arms.items():
                trial = [body.copy() for body in parent]
                for b, t, value in edits:
                    trial[b][t] = value
                checked, frame = synthetic_frame(trial)
                row = clock_search.solve_ticket(checked, tables, FROZEN["cutoffs"])
                assert row["status"] == "complete", (language, k, arm)
                verify_census(checked, row, counts, frame)
                if arm == "plant":
                    assert any(c["language"] == language and c["key"] == [delta, list(phases)]
                               and c["text"] == plain for c in row["census"])
                else:
                    assert not row["census"] and row["offer"] is None
                if arm == "late_mutable":
                    assert all(
                        (value - shift) % MOD in palette
                        for body in trial for value, (half, _, shift)
                        in zip(body, audit.clock(len(body))) if half == 0
                    )
                    assert all(
                        not all((value - shift) % MOD in PALETTES["FI"] for _, _, value in edits)
                        for shift in range(MOD)
                    )
                summaries.append({
                    "language": language, "key": [delta, phases], "arm": arm,
                    "palette_counts": dict(Counter(c["language"] for c in row["census"])),
                    "cpu_seconds": row["cpu_seconds"],
                })
    write(OUT / "controls.json", {
        "started": started, "finished": utc(), "rows": summaries,
        "process_cpu_seconds": time.process_time() - timer,
    })
    print("Eight supplied-key frame controls and twenty-four paired negatives verified.")


def launch():
    BULK.mkdir(parents=True, exist_ok=True)
    assert not any(path.exists() for path in (INPUT, OUTPUT, STARTED, SEALED)), "Eye run already started"
    assert len(read(OUT / "controls.json")["rows"]) == 32, "Framing controls are required"
    counts = build_counts()
    packet, *_, sources = eye_frame()
    input_sha = write(INPUT, {"counts": counts, "cutoffs": FROZEN["cutoffs"], "packets": {TICKET: packet}})
    write(STARTED, {"entered_utc": utc(), "input_sha256": input_sha, "sources": sources})
    clock_search.run(INPUT, OUTPUT)
    write(SEALED, {"finished_utc": utc(), "output": fingerprint(OUTPUT.read_bytes())})
    clock_search.review(OUTPUT)


def verify():
    started, timer = utc(), time.process_time()
    launch_record, seal = read(STARTED), read(SEALED)
    counts = build_counts()
    packet, frames, chart, physical, rows, csv_cells, sources = eye_frame()
    assert launch_record["sources"] == sources
    assert launch_record["input_sha256"] == fingerprint(INPUT.read_bytes())["sha256"]
    assert read(INPUT) == {"counts": counts, "cutoffs": FROZEN["cutoffs"], "packets": {TICKET: packet}}
    assert seal["output"] == fingerprint(OUTPUT.read_bytes())
    output = read(OUTPUT)
    assert set(output["rows"]) == {TICKET}
    row = output["rows"][TICKET]
    verify_census(packet, row, counts, (frames, chart, physical, rows))
    assert SIZE == (MOD - 1) * math.comb(HALF, DOSE)
    certificate = fixed_half_violations(packet, csv_cells, chart)
    heads = [body[0] for body in packet]
    first_glyphs = [walk[1].value for walk in physical]
    first_clock = next(audit.clock(1))
    if row["status"] == "complete" and not row["census"]:
        assert first_clock == (0, 0, 0) and BASE[0] == 0
        assert heads == first_glyphs == [66] * len(PANELS)
        assert all(66 not in palette for palette in PALETTES.values())
    summary = {
        "started": output["started"], "finished": output["finished"],
        "status": row["status"], "cpu_seconds": row["cpu_seconds"],
        "accounted_keys": row.get("accounted_keys"),
        "accounted_key_palette_cells": row.get("accounted_key_palette_cells"),
        "candidates": {name: sum(c["language"] == name for c in row["census"])
                       for name in PALETTES},
        "offer": row["offer"] is not None, "rotation": row.get("rotation"),
    }
    write(OUT / "receipt.json", {
        "invocation": launch_record, "seal": seal, "solver": summary,
        "verified_utc": utc(), "verification_started_utc": started,
        "verification_cpu_seconds": time.process_time() - timer,
        "freeze_sha256": FREEZE_SHA256, "pins_verified": len(FROZEN["pins"]),
        "counts_sha256": FROZEN["counts_sha256"],
        "training_trigrams": {lang: sum(triple[-1] for triple in tally) for lang, tally in counts.items()},
        "training_types": {lang: len(tally) for lang, tally in counts.items()},
        "body_order": BODIES, "lengths": LENGTHS, "chart": chart,
        "raw_frame_glyphs": frames, "first_glyphs": first_glyphs, "first_ranks": heads,
        "first_clock": first_clock, "physical_eyes": [sum(map(len, rows[p])) for p in PANELS],
        "fixed_half_violations": certificate,
    })
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("controls", "eye", "verify"))
    command = parser.parse_args().command
    {"controls": controls, "eye": launch, "verify": verify}[command]()


if __name__ == "__main__":
    main()
