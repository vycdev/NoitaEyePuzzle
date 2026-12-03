"""Replay the source indicator and test a separate literal 83-symbol adaptation."""

import argparse
import json
import random
import time
from itertools import accumulate, product

import replay
from euler_controls import draw
from trial import (
    ATLAS, BASE, CSV, GEAR, GENERATED, JSON, LENGTHS, NOTE, RESULTS, SEED, SHORT, WIDTH, WORDS,
    atlas_rows, copy_comparison, letter_count, load_eyes, pin, plant_texts, utc, write_json,
)

SOURCE_PLAIN = "VOGELSTRAUZIBQFJNDHKXMCYPW"
SOURCE_DISPLAY = "PORTUGALMIXJKSZFWVEDQCNYHB"
SOURCE_CIPHERTEXTS = (
    "YNEFTBEIGNW", "ZSIAQWAPNDSC", "AGOHKMAEZJGJ", "BHQVGOKJLQK", "CQWSOYFLTPQT",
    "DEZJBCGGOHEH", "EVSXHQPUPYVP", "FZXLCBWOYQZY", "FZXLCBHOYZG",
)
SOURCE_HEADERS = ("3643", "3644", "3645", "3646", "3647", "3648", "3649", "3651", "3650")
SOURCE_CONTINUATIONS = ("AU", "FJF", "FJB", "LE", "FJJ", "FJB", "FJJ", "FJJ", "AT")
MENU = tuple(product(("printed", "swapped"), ("forward", "reverse"), ("one-step", "J-skip")))


def historical_replay(written_sign=-1, first_table=False):
    # Printed basic hole-to-hole jumps from hole 48 through hole 8.
    basic = (4, 3, 3, 4, 5, 4, 3, 4, 3, 3, 3, 4)
    active = (48, 49, 51, 52, 2, 5, 7, 8)
    gear_distances = [sum(basic[(a - 48) % 52:(b - 48) % 52]) for a, b in zip(active, active[1:])]
    steps = list(accumulate([0, *gear_distances, 7, 7, 24 - 7]))
    stops = [*active, 10, 12, 17]
    assert steps == [0, 4, 10, 14, 23, 33, 39, 43, 50, 57, 74]
    reference = (SOURCE_DISPLAY.index("N") - SOURCE_PLAIN.index("Z")) % 26
    expected_indicator = SOURCE_PLAIN[(SOURCE_DISPLAY.index("Y") - reference) % 26]
    assert expected_indicator == "I"
    digits = str.maketrans("0123456789", "OKEQZHSBLV")
    output = []
    ciphertexts = list(SOURCE_CIPHERTEXTS)
    if first_table:
        ciphertexts[3] = ciphertexts[3][:5] + "C" + ciphertexts[3][6:]
    for i, (raw, serial, suffix) in enumerate(zip(ciphertexts, SOURCE_HEADERS, SOURCE_CONTINUATIONS), 1):
        body = raw[1:]
        expected = "ZZ" + serial.translate(digits) + "ZZ" + suffix
        initial = SOURCE_DISPLAY.index(raw[0]) - SOURCE_PLAIN.index(expected_indicator)
        decoded = "".join(SOURCE_PLAIN[(SOURCE_DISPLAY.index(c) - initial - written_sign * s) % 26]
                          for c, s in zip(body, steps))
        normalizer = SOURCE_DISPLAY.index(raw[0]) - SOURCE_DISPLAY.index("Y")
        # Independently build a circle for each printed stop after normalization.
        normalized_displacements = tuple(zip(stops, (0, 4, 10, 14, 23, 33, 39, 43, 50, 57, 74)))
        rebuilt = [raw[0]]
        for letter, (_, displacement) in zip(expected, normalized_displacements):
            rotation = (reference + written_sign * displacement) % 26
            strip = SOURCE_DISPLAY[rotation:] + SOURCE_DISPLAY[:rotation]
            normalized_char = strip[SOURCE_PLAIN.index(letter)]
            unnormalized = SOURCE_DISPLAY[(SOURCE_DISPLAY.index(normalized_char) + normalizer) % 26]
            rebuilt.append(unnormalized)
        decoy = None
        if len(suffix) == 3:
            no_skip_rotation = initial + written_sign * (steps[-2] + 16 - 7)
            decoy = SOURCE_DISPLAY[(SOURCE_PLAIN.index(expected[-1]) + no_skip_rotation) % 26]
        output.append({
            "number": i, "cells": len(body), "decode_exact": decoded == expected,
            "replay_exact": "".join(rebuilt) == raw, "after_j_decoy_rejected": (
                None if decoy is None else decoy != body[-1]
            ),
            "mismatches": [
                {"body_index": t, "printed_raw": a, "replayed_raw": b, "source_plain": c, "decoded": d}
                for t, (a, b, c, d) in enumerate(zip(body, rebuilt[1:], expected, decoded)) if a != b or c != d
            ],
        })
    return {
        "source": "https://cryptocellar.org/kryha/nr2417.pdf",
        "start_hole": 48, "source_indicator_plaintext": expected_indicator,
        "body_stops": stops, "body_displacements": steps, "cases": output,
        "replayed_body_cells": sum(row["cells"] for row in output),
        "passed": all(row["decode_exact"] and row["replay_exact"]
                      and row["after_j_decoy_rejected"] is not False for row in output),
    }


def decode(raw, setting, glyphs, sign):
    role, direction, interrupt = setting
    plain_seed, display_seed = WORDS if role == "printed" else WORDS[::-1]
    plain = "".join(dict.fromkeys(plain_seed + BASE))
    wheel = [glyphs[BASE.index(char)] for char in dict.fromkeys(display_seed + BASE)]
    gear = GEAR if direction == "forward" else GEAR[::-1]
    by_glyph = {glyph: i for i, glyph in enumerate(wheel)}
    displacement = (by_glyph[raw[0]] - plain.index("I")) % WIDTH
    phase = 0
    ranks, offsets, chars = [], [], []
    for glyph in raw[1:]:
        rank = by_glyph[glyph]
        char = plain[(rank - displacement) % WIDTH]
        chars.append(char)
        ranks.append(rank)
        offsets.append(displacement)
        for _ in range(2 if interrupt == "J-skip" and char == "J" else 1):
            displacement = (displacement + sign * gear[phase]) % WIDTH
            phase = (phase + 1) % len(gear)
    return "".join(chars), ranks, offsets


def encode(text, frame, setting, glyphs, sign):
    roles, direction, interrupt = setting
    plain, wheel = replay.wheels(("indicator", roles, direction), glyphs)
    consumed = list(accumulate([0, *(1 + (interrupt == "J-skip" and ch == "J") for ch in text)]))
    alignment = wheel.index(frame) - plain.index("I")
    return [frame] + [
        wheel[(plain.index(char) + alignment + sign * replay.shift_at(stop, 0, direction)) % WIDTH]
        for char, stop in zip(text, consumed)
    ]


def evaluate(packet, setting, glyphs, sign):
    decoded = [decode(raw, setting, glyphs, sign) for raw in packet]
    encoded = [encode(row[0], raw[0], setting, glyphs, sign) for row, raw in zip(decoded, packet)]
    assert encoded == packet
    return decoded, encoded


def plant_variant(sign, seed):
    glyphs = tuple(glyph for glyph in range(125) if glyph % 3 != 1)
    rng = random.Random(seed)
    frames = rng.sample(glyphs, len(SHORT))
    decoy_checks = []
    for setting in MENU:
        texts = plant_texts(rng)
        assert tuple(map(len, texts)) == LENGTHS and set("".join(texts)) == set(BASE)
        packet = [encode(text, frame, setting, glyphs, sign) for text, frame in zip(texts, frames)]
        decoded, rebuilt = evaluate(packet, setting, glyphs, sign)
        assert [row[0] for row in decoded] == texts and rebuilt == packet
        if setting[-1] == "J-skip":
            decoy = (*setting[:2], "one-step")
            changes = [decode(raw, decoy, glyphs, sign)[0] != text for raw, text in zip(packet, texts)]
            assert all(change for change, text in zip(changes, texts) if "J" in text[:-1])
            assert any(changes)
            decoy_checks.append(sum(changes))
    return {"packets": 8, "body_roundtrips": len(MENU) * len(SHORT), "cells": len(MENU) * sum(LENGTHS),
            "all_ranks_each": True, "frames": frames, "skip_decoy_body_changes": decoy_checks}


def run(source_sign):
    began = utc()
    timer = time.perf_counter()
    note = NOTE.read_bytes()
    if source_sign:
        protocol = note.split(b"### Follow-up 7 protocol\n", 1)[1].split(b"\n### Follow-up 6 protocol\n", 1)[0]
        sign, seed = -1, SEED + 17
        receipt_name, atlas_name, bulk_name = "indicator_sign.json", "indicator_sign_atlas.json", "indicator_sign_outputs.json"
    else:
        protocol = note.split(b"### Follow-up 5 protocol\n", 1)[1].split(b"\n### Follow-up protocols\n", 1)[0]
        sign, seed = 1, SEED
        receipt_name, atlas_name, bulk_name = "indicator_trial.json", "indicator_atlas.json", "indicator_trial_outputs.json"
    historical = historical_replay()
    metadata = {
        "command": "python3 -B scripts/work/W135/indicator_trial.py run" + (" --source-sign" if source_sign else ""),
        "start": began, "protocol": pin(protocol.strip()), "historical_control": historical,
        "displacement_sign": sign, "plant_seed": seed,
    }
    if not historical["passed"]:
        metadata.update({"state": "SOURCE_REPLAY_FAILED", "end": utc()})
        print(json.dumps(write_json(RESULTS / receipt_name, metadata), indent=2))
        return
    metadata["synthetic_controls"] = plant_variant(sign, seed)
    csv_bytes, json_bytes, atlas_bytes = CSV.read_bytes(), JSON.read_bytes(), ATLAS.read_bytes()
    eyes, panels, glyphs = load_eyes(csv_bytes, json_bytes)
    assert all(raw[0] in glyphs for raw in eyes)
    book = atlas_rows(atlas_bytes.decode())
    euler_receipt = json.loads((RESULTS / "euler_controls.json").read_bytes())
    packets = [draw(eyes, seed) for seed in euler_receipt["seeds"]]
    views, bulk, atlas, physical = [], [], [], []
    for setting in MENU:
        decoded, encoded = evaluate(eyes, setting, glyphs, sign)
        physical.append(replay.verify_physical(encoded, glyphs, eyes, panels))
        pairs = copy_comparison(decoded, book, eyes, ("indicator", *setting[:2]), glyphs)
        atlas.append({"setting": setting, "pairs": pairs})
        eye = [row[0] for row in decoded]
        controls = [[row[0] for row in evaluate(packet, setting, glyphs, sign)[0]] for packet in packets]
        eye_count = letter_count(eye)
        counts = [letter_count(text) for text in controls]
        closest = min(range(len(counts)), key=lambda i: (abs(counts[i] - eye_count), i))
        views.append({
            "setting": setting, "eye": eye, "eye_letters": eye_count, "euler_letter_counts": counts,
            "closest_id": closest + 1, "closest": controls[closest],
            "body_j_counts": [text.count("J") for text in eye],
        })
        bulk.append({"setting": setting, "euler": controls})
    metadata.update({
        "state": "COMPLETE", "end": utc(), "elapsed_seconds": time.perf_counter() - timer,
        "null_body_roundtrips": len(MENU) * len(SHORT) * len(packets), "physical_replays": physical,
        "panels": SHORT, "settings": views,
        "atlas": write_json(RESULTS / atlas_name, atlas),
        "bulk": write_json(GENERATED / bulk_name, bulk),
    })
    print(json.dumps(write_json(RESULTS / receipt_name, metadata), indent=2))


def show(index, source_sign):
    name = "indicator_sign.json" if source_sign else "indicator_trial.json"
    receipt = json.loads((RESULTS / name).read_bytes())
    item = receipt["settings"][index - 1]
    print(f"{index}: {item['setting']} | Eye: {item['eye_letters']}/{sum(LENGTHS)} letters")
    for panel, body in zip(receipt["panels"], item["eye"]):
        print(f"{panel}  {body}")
    replicate = item["closest_id"]
    count = item["euler_letter_counts"][replicate - 1]
    print(f"Euler control #{replicate}: {count}/{sum(LENGTHS)} letters")
    for panel, body in zip(receipt["panels"], item["closest"]):
        print(f"{panel}  {body}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    source = commands.add_parser("source")
    source.add_argument("--first-table", action="store_true")
    source.add_argument("--initial-sign", action="store_true")
    execute = commands.add_parser("run")
    execute.add_argument("--source-sign", action="store_true")
    view = commands.add_parser("show")
    view.add_argument("index", type=int, choices=range(1, 9))
    view.add_argument("--source-sign", action="store_true")
    args = parser.parse_args()
    if args.command == "source":
        print(json.dumps(historical_replay(1 if args.initial_sign else -1, args.first_table), indent=2))
    elif args.command == "run":
        run(args.source_sign)
    else:
        show(args.index, args.source_sign)
