"""Screen the two printed Kryha components with the W175 screw schedule."""

import argparse
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
import random
import sys
import time

sys.path.append(str(Path(__file__).resolve().parents[1] / "W135"))
import trial as precedent
from framing import extract_geometry, packet_from_inputs, rebuild_rows, verify_replay
import wheel_replay

ROOT = Path(__file__).resolve().parents[3]
NOTE = ROOT / "notes/work/WORK_W175.md"
RESULTS = ROOT / "results/work/W175"
BULK = ROOT / "generated/work_W175"
SCREWS = (48, 49, 51, 52, 2, 5, 7, 8, 10, 12, 15, 17, 20,
          22, 24, 29, 30, 32, 33, 37, 38, 40, 41, 44, 45, 47)
COMPONENTS = ("VOGELSTRAUZIBQFJNDHKXMCYPW", "PORTUGALMIXJKSZFWVEDQCNYHB")
MENU = tuple(product(("zero", "frame"), (1, -1), ("after", "before")))
SEED = 20261203175
WIDTH = 83
START, STOP = precedent.utc, time.perf_counter
LENGTHS, PANELS = precedent.LENGTHS, precedent.SHORT
BASE = precedent.BASE
SYNTHETIC_GLYPHS = tuple(glyph for glyph in range(125) if glyph % 3 != 1)
NULL_COUNT = 39


@dataclass
class Decoded:
    text: str
    mixed_ranks: list
    shifts: list


def gaps(screws):
    assert len(set(screws)) == len(screws) == 26 and all(1 <= screw <= 52 for screw in screws)
    distances = tuple((b - a) % 52 for a, b in zip(screws, screws[1:] + screws[:1]))
    assert all(distances) and sum(distances) == 52
    return distances


def charts(glyphs):
    plain_seed, display_seed = COMPONENTS
    plain = "".join(dict.fromkeys(plain_seed + BASE))
    display_order = dict.fromkeys([BASE.index(letter) for letter in display_seed] + list(range(WIDTH)))
    display = [glyphs[rank] for rank in display_order]
    assert len(set(plain)) == len(set(display)) == WIDTH
    return plain, display


def displacements(length, phase, sign, timing, schedule):
    shift = 0
    for cell in range(length):
        step = sign * schedule[(phase + cell) % len(schedule)]
        if timing == "before":
            shift = (shift + step) % WIDTH
        yield shift
        if timing == "after":
            shift = (shift + step) % WIDTH


def evaluate(packet, setting, glyphs, schedule, notch_weights=None, skip_after=None,
             align_to=None):
    plain, display = charts(glyphs)
    index = {glyph: rank for rank, glyph in enumerate(display)}
    phase_rule, sign, timing = setting
    outputs, restored = [], []
    for frame, *body in packet:
        phase = frame % len(schedule) if phase_rule == "frame" else 0
        offset = 0 if align_to is None else index[frame] - plain.index(align_to)
        ranks = [index[glyph] for glyph in body]
        if skip_after is None:
            shifts = [(offset + delta) % WIDTH for delta in
                      displacements(len(body), phase, sign, timing, schedule)]
            text = "".join(plain[(rank - delta) % WIDTH] for rank, delta in zip(ranks, shifts))
        else:
            assert timing == "after"
            chars, shifts = [], []
            shift = offset
            for rank in ranks:
                char = plain[(rank - shift) % WIDTH]
                chars.append(char)
                shifts.append(shift)
                for _ in range(1 + (char == skip_after)):
                    shift = (shift + sign * schedule[phase]) % WIDTH
                    phase = (phase + 1) % len(schedule)
            text = "".join(chars)
        encoded = wheel_replay.encode(
            text, frame, setting, glyphs, COMPONENTS, SCREWS, notch_weights, skip_after, align_to
        )
        assert encoded == [frame, *body], f"Independent replay failed: {setting}"
        outputs.append(Decoded(text, ranks, shifts))
        restored.append(encoded)
    return outputs, restored


def copy_checks(outputs, raw, registrations):
    rows = []
    for name, a, start_a, b, start_b, span in registrations:
        left, right = outputs[a], outputs[b]
        observed, predicted, matches = [], [], []
        first = None
        for offset in range(span):
            i, j = start_a + offset, start_b + offset
            actual = (right.mixed_ranks[j] - left.mixed_ranks[i]) % WIDTH
            expected = (right.shifts[j] - left.shifts[i]) % WIDTH
            observed.append(actual)
            predicted.append(expected)
            equal = left.text[i] == right.text[j]
            matches.append(equal)
            assert equal == (actual == expected)
            if first is None and not equal:
                first = {
                    "offset": offset, "a_body_index": i, "b_body_index": j,
                    "a_glyph": raw[a][i + 1], "b_glyph": raw[b][j + 1],
                    "observed": actual, "scheduled": expected,
                }
        rows.append({
            "registration": name, "a": PANELS[a], "start_a": start_a, "b": PANELS[b],
            "start_b": start_b, "length": span, "matches": sum(matches), "first_mismatch": first,
            "observed": observed, "scheduled": predicted,
        })
    return rows


def check_trace(schedule, notch_weights=None):
    period = len(schedule) * WIDTH
    rotations = 0
    for phase, sign, timing in product(range(len(SCREWS)), (1, -1), ("after", "before")):
        trace = list(wheel_replay.trace(period + 1, SCREWS[phase], sign, timing,
                                       SCREWS, notch_weights=notch_weights))
        assert trace[0] == trace[-1] and len(set(trace[:-1])) == period
        assert [shift for _, shift in trace] == list(
            displacements(period + 1, phase, sign, timing, schedule))
        rotations += len(trace)
    return {"period": period, "traces": len(schedule) * 4, "trace_cells": rotations}


def plants(menu, seed, schedule, notch_weights=None, skip_after=None, align_to=None):
    rng = random.Random(seed)
    registrations = [("authored English", 3, 23, 7, 41, len(precedent.COPY))]
    finnish = "JOEN VESI OLI YHÄ KORKEALLA."
    if notch_weights is not None:
        registrations.append(("authored Finnish", 4, 18, 6, 34, len(finnish)))
    rows = []
    for setting in menu:
        texts = precedent.plant_texts(rng)
        if notch_weights is not None:
            for panel, start in ((4, 18), (6, 34)):
                texts[panel] = texts[panel][:start] + finnish + texts[panel][start + len(finnish):]
        frame_pool = range(125) if align_to is None else SYNTHETIC_GLYPHS
        frames = rng.sample(frame_pool, len(PANELS))
        assert tuple(map(len, texts)) == LENGTHS and set("".join(texts)) == set(BASE)

        def encode(text, frame):
            return wheel_replay.encode(text, frame, setting, SYNTHETIC_GLYPHS,
                                       COMPONENTS, SCREWS, notch_weights, skip_after, align_to)

        raw = [encode(text, frame) for frame, text in zip(frames, texts)]
        outputs, encoded = evaluate(raw, setting, SYNTHETIC_GLYPHS, schedule, notch_weights,
                                    skip_after, align_to)
        assert [body.text for body in outputs] == texts
        assert all(row["first_mismatch"] is None for row in copy_checks(outputs, raw, registrations))
        for length, values in zip(LENGTHS, encoded):
            tiles, extra = divmod(length - 1, 2)
            physical = rebuild_rows(values, (3, 3, 3 * tiles + 2 * extra, 3 * tiles + extra))
            assert extract_geometry(["".join(map(str, row)) for row in physical]) == values
        # The last copied cell is changed, leaving the preceding copy forecast intact.
        at = 41 + len(precedent.COPY) - 1
        alternate = "A" if texts[7][at] != "A" else "B"
        raw[7] = encode(texts[7][:at] + alternate + texts[7][at + 1:], frames[7])
        mutated, _ = evaluate(raw, setting, SYNTHETIC_GLYPHS, schedule, notch_weights,
                              skip_after, align_to)
        failure = copy_checks(mutated, raw, registrations[:1])[0]
        assert failure["first_mismatch"]["offset"] == len(precedent.COPY) - 1
        assert failure["matches"] == len(precedent.COPY) - 1
        rows.append({"setting": setting, "frames": frames, "first_copy_mismatch": failure["first_mismatch"]})
    return {"packets": len(rows), "body_roundtrips": len(rows) * len(PANELS),
            "cells": len(rows) * sum(LENGTHS), "rank_coverage_per_packet": WIDTH,
            "minimum_advances_in_longest_panel": max(LENGTHS) - 1, "packets_detail": rows}


def read_inputs():
    csv = precedent.CSV.read_bytes()
    corpus = precedent.JSON.read_bytes()
    atlas = precedent.ATLAS.read_bytes()
    _, glyphs, eyes, panels = packet_from_inputs(csv, corpus)
    assert all(precedent.no_doubles(row[1:]) for row in eyes)
    return eyes, panels, glyphs, precedent.atlas_rows(atlas.decode()), {
        str(path.relative_to(ROOT)): precedent.pin(source)
        for path, source in ((precedent.CSV, csv), (precedent.JSON, corpus), (precedent.ATLAS, atlas))
    }


def physical_replay(encoded, glyphs, raw, panels):
    ranks = {glyph: i for i, glyph in enumerate(glyphs)}
    return verify_replay([[ranks[glyph] for glyph in row[1:]] for row in encoded],
                         glyphs, raw, panels)


def grade_nulls(packets, setting, glyphs, schedule, **motion):
    values = [[body.text for body in evaluate(packet, setting, glyphs, schedule, **motion)[0]]
              for packet in packets]
    scores = [precedent.letter_count(packet) for packet in values]
    richest = scores.index(max(scores))
    review = {"null_letters": scores, "selected_null_id": richest + 1, "selected_null": values[richest]}
    return values, review


def run():
    started, tick = START(), STOP()
    note = NOTE.read_bytes().split(b"## Test as fixed before running\n", 1)[1]
    protocol = note.split(b"\n## ", 1)[0].strip()
    schedule = gaps(SCREWS)
    trace = check_trace(schedule)
    controls = plants(MENU, SEED, schedule)
    eyes, panels, glyphs, registrations, inputs = read_inputs()
    rng = random.Random(SEED)
    seeds = [rng.getrandbits(64) for _ in range(NULL_COUNT)]
    shuffles = [precedent.shuffle_packet(eyes, seed) for seed in seeds]
    packets = [packet for packet, _ in shuffles]
    assert len({tuple(map(tuple, packet)) for packet in packets}) == NULL_COUNT
    review, nulls = [], []
    for setting in MENU:
        outputs, encoded = evaluate(eyes, setting, glyphs, schedule)
        physical = physical_replay(encoded, glyphs, eyes, panels)
        copies = copy_checks(outputs, eyes, registrations)
        texts = [body.text for body in outputs]
        values, selection = grade_nulls(packets, setting, glyphs, schedule)
        review.append({"setting": setting, "eye": texts, "eye_letters": precedent.letter_count(texts),
                       "physical_replay": physical, "copies": copies, **selection})
        nulls.append({"setting": setting, "outputs": values})
    bulk = precedent.write_json(BULK / "shuffle_outputs.json", nulls)
    record = {
        "command": "python3 -B scripts/work/W175/screen.py run",
        "start": started, "end": START(), "elapsed_seconds": STOP() - tick,
        "protocol": precedent.pin(protocol), "inputs": inputs, "bulk": bulk,
        "screws": SCREWS, "gaps": schedule, "components": COMPONENTS,
        "plaintext_order": charts(glyphs)[0], "display_order": charts(glyphs)[1],
        "trace": trace, "plants": controls,
        "frames": [row[0] for row in eyes], "panels": PANELS, "body_lengths": LENGTHS,
        "eye_replays": len(MENU) * len(PANELS), "null_replays": len(MENU) * NULL_COUNT * len(PANELS),
        "null_seeds": seeds, "shuffle_attempts": [attempts for _, attempts in shuffles],
        "null_changed_body_cells": [
            sum(x != y for a, b in zip(eyes, packet) for x, y in zip(a[1:], b[1:]))
            for packet in packets
        ],
        "settings": review,
    }
    receipt = precedent.write_json(RESULTS / "literal.json", record)
    print(json.dumps({"receipt": receipt, "seconds": record["elapsed_seconds"]}))


def show(receipt, first, last):
    data = json.loads((RESULTS / receipt).read_bytes())
    for i, row in enumerate(data["settings"], 1):
        if first <= i <= last:
            print(f"\nSetting {i}: {row['setting']}")
            for caption, texts in (("Eyes", row["eye"]),
                                   (f"Null {row['selected_null_id']}", row["selected_null"])):
                print(caption)
                for panel, body in zip(data["panels"], texts):
                    print(f"{panel}  {body}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("run")
    view = commands.add_parser("show")
    view.add_argument("first", type=int)
    view.add_argument("last", type=int)
    view.add_argument("--receipt", default="literal.json")
    args = parser.parse_args()
    if args.command == "run":
        run()
    else:
        show(args.receipt, args.first, args.last)
