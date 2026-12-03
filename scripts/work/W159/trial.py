"""W159 literal tagged Sampo-title routes and supplied-setting controls."""

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import signal
import sys
from time import perf_counter

import replay


ROOT = Path(__file__).resolve().parents[3]
W125 = ROOT / "scripts/work/W125/rank_transfer.py"
W004 = ROOT / "scripts/work/W004/trial.py"
W020 = ROOT / "scripts/work/W020/screen.py"
sys.path.insert(0, str(W125.parent))
from rank_transfer import arithmetic_maps, literal_inverse, pin, write


NOTE = ROOT / "notes/work/WORK_W159.md"
JSON_PATH = ROOT / "data/derived/messages.json"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
BULK = ROOT / "generated/work_W159"
RECEIPT = ROOT / "results/work/W159/screen.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
KEYWORDS = ("SALT", "SAMPO", "MAGNUMOPUS", "TRUEKNOWLEDGE")
ARMS = ("reused", "reversed", "single", "straight")
TAGS = ("occurrence", "position")
NULL_COUNT = 39
SEED = 20261203159
PREFIX = 24
SHUFFLE_CAP = 10_000
PACKET_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PLAIN = (
    "AT DAWN WE CROSSED THE RIVER AND FOLLOWED THE STONE WALL UNTIL THE OLD MILL CAME INTO VIEW THROUGH THE FOG",
    "AAMULLA NOUSIMME POLKUA PITKIN MÄELLE JA NÄIMME JÄRVEN YLLÄ LINTUPARVEN JOKA LENSI HILJAA KOHTI POHJOISTA",
    "THE BAKER LEFT TWO LOAVES ON THE WINDOWSILL THEN WENT BACK TO THE OVEN TO CHECK THE BREAD FOR THE MORNING MARKET",
    "ILLALLA PALASIMME RANTAAN JA AALLOT LÖIVÄT HILJAA VASTEN KIVIÄ KUN AURINKO PAINUI KAUKAISEN METSÄN TAAKSE",
    "WHEN THE WATCHMAN OPENED THE GATE WE CARRIED THE BOX TO THE WORKSHOP AND WROTE THE DELIVERY DATE ON THE BACK OF THE RECEIPT",
    "TALVELLA VANHA TIE PEITTYI LUMEEN JA KYLÄLÄISET KULKIVAT JÄÄN YLI KUNNES PÄIVÄT PITENIVÄT JA REITTI AVATTIIN UUDELLEEN",
    "WE FOUND THE MISSING KEY UNDER A BLUE FLOWERPOT AND LEFT A NOTE ON THE DOOR SO THE NEXT VISITOR COULD FIND IT WITHOUT HELP",
    "YÖLLÄ VARTIJA KUULI TUULEN JA MENI KATSOMAAN OLIKO PORTTI AUKI HÄN SULKI SEN JA PALASI LÄMPIMÄÄN TUPAAN",
    "THE QUICK BROWN FOX JUMPED OVER THE LOW FENCE AND RAN ACROSS THE QUIET ORCHARD BEFORE ANYONE IN THE HOUSE WOKE UP",
)


def key_order(keyword):
    return tuple(sorted(range(len(keyword)), key=lambda column: (keyword[column], column)))


def menu():
    for keyword in KEYWORDS:
        order = key_order(keyword)
        straight = tuple(range(len(keyword)))
        routes = ((order, order), (order, order[::-1]), (order,), (straight, straight))
        for arm, passes in zip(ARMS, routes):
            for tag in TAGS:
                yield f"{keyword}/{arm}/{tag}", passes, tag


def split_rank(rank):
    if rank < 69:
        block, tag = divmod(rank, 3)
        return block, tag, 3
    block, tag = divmod(rank - 69, 2)
    return block + 23, tag, 2


@lru_cache(maxsize=None)
def route_maps(length, orders):
    forward, inverse = arithmetic_maps(length, orders)
    physical = replay.grid_encode(range(length), orders)
    assert forward == physical
    assert inverse == literal_inverse(length, orders)
    assert all(inverse[rank] == offset for offset, rank in enumerate(forward))
    return forward, inverse


def errors_and_projection(cipher, chart, orders, rule):
    forward, inverse = route_maps(len(cipher), orders)
    source = [cipher[offset] for offset in inverse]
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    seen = [0] * len(ALPHABET)
    letters, conflicts = [], []
    for index, glyph in enumerate(source):
        block, actual_tag, width = split_rank(ranks[glyph])
        clock = seen[block] if rule == "occurrence" else index
        should_tag = clock % width
        if actual_tag != should_tag:
            conflicts.append({
                "source_index": index,
                "cipher_body_index": inverse[index],
                "glyph": glyph,
                "expected_glyph": chart[ranks[glyph] - actual_tag + should_tag],
            })
        seen[block] += 1
        letters.append(ALPHABET[block])
    text = "".join(letters)

    # Independent physical inversion, chart projection, and tag encoder.
    physical_source = replay.grid_inverse(cipher, orders)
    pools = replay.letter_codes(chart, ALPHABET)
    names = {glyph: letter for letter, pool in pools.items() for glyph in pool}
    assert physical_source == source
    assert "".join(names[glyph] for glyph in physical_source) == text
    restored = replay.tag_stream(text, chart, ALPHABET, rule)
    wrong = [index for index, (a, b) in enumerate(zip(physical_source, restored)) if a != b]
    assert wrong == [entry["source_index"] for entry in conflicts]
    assert all(restored[entry["source_index"]] == entry["expected_glyph"]
               for entry in conflicts)
    physically_encoded = replay.grid_encode(restored, orders)
    assert physically_encoded == [restored[rank] for rank in forward]
    assert {i for i, (a, b) in enumerate(zip(cipher, physically_encoded)) if a != b} == {
        entry["cipher_body_index"] for entry in conflicts
    }
    return text, conflicts, physically_encoded


def run_plants(settings):
    chart = tuple(glyph for glyph in range(125) if glyph % 3 != 1)
    assert len(chart) == 83 and 66 in chart
    totals = Counter()
    cross = []
    pools = replay.letter_codes(chart, ALPHABET)
    assert len(PLAIN) == len(NAMES)
    for setting, orders, rule in settings:
        keyword, arm, _ = setting.split("/")
        ciphertext = []
        for text in PLAIN:
            tagged = replay.tag_stream(text, chart, ALPHABET, rule)
            cipher = replay.grid_encode(tagged, orders)
            recovered, conflicts, restored = errors_and_projection(cipher, chart, orders, rule)
            assert recovered == text and not conflicts and restored == cipher
            totals[f"{arm}_exact_bodies"] += 1
            if all(a != b for a, b in zip(cipher, cipher[1:])):
                totals[f"{arm}_no_double_bodies"] += 1
            if arm in ARMS[:2]:
                offset = route_maps(len(cipher), orders)[1][0]
                modified = cipher.copy()
                modified[offset] = pools[text[0]][1]
                projected, conflicts, restored = errors_and_projection(modified, chart, orders, rule)
                assert projected == text and restored == cipher
                assert conflicts == [{"source_index": 0, "cipher_body_index": offset,
                                      "glyph": modified[offset], "expected_glyph": cipher[offset]}]
                totals["corrupted_tag_detected"] += 1
            ciphertext.append(cipher)
        if arm in ARMS[2:]:
            for candidate, double, tested_tag in settings:
                candidate_key, candidate_arm, _ = candidate.split("/")
                if candidate_key != keyword or candidate_arm not in ARMS[:2] or tested_tag != rule:
                    continue
                results = [errors_and_projection(cipher, chart, double, rule) for cipher in ciphertext]
                cross.append({"plant": setting, "tested": candidate,
                              "legal_bodies": sum(not errors for _, errors, _ in results),
                              "exact_text_bodies": sum(text == original for (text, _, _), original
                                                       in zip(results, PLAIN))})
    assert totals["corrupted_tag_detected"] == 144 and len(cross) == 32
    return {"lengths": list(map(len, PLAIN)), "counts": dict(totals), "cross": cross}


def read_eye():
    payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))["messages"]
    framed = [payload[name]["values"] for name in NAMES]
    assert framed == replay.read_physical(JSON_PATH, CSV_PATH, NAMES)
    frames = [body[0] for body in framed]
    bodies = [body[1:] for body in framed]
    assert tuple(map(len, bodies)) == PACKET_LENGTHS
    assert all(body[0] == 66 and all(a != b for a, b in zip(body, body[1:])) for body in bodies)
    chart = tuple(sorted(set(glyph for body in bodies for glyph in body)))
    assert len(chart) == 83
    return frames, bodies, chart


def null_packet(bodies, seed):
    rng = Random(seed)
    packet, attempts = [], []
    for body in bodies:
        prefix, suffix = body[:PREFIX], body[PREFIX:]
        for attempt in range(1, SHUFFLE_CAP + 1):
            draw = suffix.copy()
            rng.shuffle(draw)
            result = prefix + draw
            if all(a != b for a, b in zip(result, result[1:])):
                assert Counter(body) == Counter(result) and result[:PREFIX] == prefix
                packet.append(result)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError(f"Shuffle cap exceeded for packet seed {seed}")
    return packet, attempts


def screen_packet(packet, chart, settings):
    evaluations, legal = {}, {}
    for name, orders, tag in settings:
        body_rows = {}
        for body_name, body in zip(NAMES, packet):
            text, conflicts, restored = errors_and_projection(body, chart, orders, tag)
            body_rows[body_name] = {
                "tag_errors": len(conflicts),
                "first_conflict": conflicts[0] if conflicts else None,
            }
            if not conflicts:
                assert restored == body
                legal.setdefault(name, {})[body_name] = text
        evaluations[name] = body_rows
    return evaluations, legal


def break_profiles(settings):
    profiles = {}
    for setting, orders, _ in settings:
        route = setting.rsplit("/", 1)[0]
        if route in profiles:
            continue
        width = len(orders[0])
        profiles[route] = {}
        for body, length in zip(NAMES, PACKET_LENGTHS):
            arithmetic, _ = route_maps(length, orders)
            physical = replay.grid_encode(range(length), orders)
            step = width ** len(orders)
            diffs = [b - a for a, b in zip(arithmetic, arithmetic[1:])]
            assert diffs == [physical[i + 1] - physical[i] for i in range(length - 1)]
            profiles[route][body] = {
                "stride": step, "break_offsets": [i for i, diff in enumerate(diffs) if diff != step],
            }
    return profiles


def run_screen(settings, plants):
    frames, eyes, chart = read_eye()
    eye_results, eye_legal = screen_packet(eyes, chart, settings)
    for name, orders, tag in settings:
        if name not in eye_legal:
            continue
        for body_name, raw_frame, cipher in zip(NAMES, frames, eyes):
            text = eye_legal[name].get(body_name)
            if text is not None:
                restored = replay.grid_encode(replay.tag_stream(text, chart, ALPHABET, tag), orders)
                assert [raw_frame] + restored == [raw_frame] + cipher

    null_rows, null_legal = [], {}
    rng = Random(SEED)
    for index in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        packet, attempts = null_packet(eyes, seed)
        counts, legal = screen_packet(packet, chart, settings)
        if legal:
            null_legal[str(index)] = legal
        null_rows.append({"draw": index, "seed": seed, "attempts": attempts,
                          "changed_cells": sum(a != b for old, new in zip(eyes, packet)
                                               for a, b in zip(old, new)),
                          "tag_errors": {name: [body["tag_errors"] for body in rows.values()]
                                         for name, rows in counts.items()}})

    bulk = BULK / "legal_outputs.json"
    write(bulk, {"eye": eye_legal, "nulls": null_legal})
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0].strip().encode("utf-8")
    write(RECEIPT, {
        "protocol_sha256": sha256(protocol).hexdigest(),
        "pins": {str(path.relative_to(ROOT)): pin(path) for path in (
            JSON_PATH, CSV_PATH, W125, W020, W004, Path(__file__), Path(replay.__file__),
        )},
        "legal_outputs": pin(bulk), "seed": SEED, "prefix": PREFIX,
        "framing": {"raw_frames": frames, "lengths": PACKET_LENGTHS, "chart": chart},
        "settings": {name: orders for name, orders, _ in settings},
        "break_profiles": break_profiles(settings), "eye": eye_results,
        "plants": plants, "nulls": null_rows,
    })
    print(json.dumps({"eye_settings": len(eye_results), "null_packets": len(null_rows),
                      "eye_legal_bodies": sum(map(len, eye_legal.values())),
                      "null_legal_bodies": sum(len(v) for packet in null_legal.values()
                                              for v in packet.values())}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "screen"))
    args = parser.parse_args()
    signal.alarm(120)
    started = perf_counter()
    assert "## Test as fixed before running" in NOTE.read_text(encoding="utf-8")
    settings = list(menu())
    assert len(settings) == 32
    plants = run_plants(settings)
    if args.stage == "screen":
        run_screen(settings, plants)
    print(json.dumps({"stage": args.stage, "plant_bodies": plants["counts"],
                      "runtime_seconds": round(perf_counter() - started, 6)}))
    signal.alarm(0)


if __name__ == "__main__":
    main()
