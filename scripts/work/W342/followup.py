"""Use the fixed W342 clock on reference texts and exact finite state graphs."""

import hashlib
import random
import re
import time
import unicodedata
from collections import Counter
from dataclasses import asdict
from itertools import product

from dynamics import (
    INVENTORY, PERIOD, clock_updates, collision_table, compare_primers, synchronization,
)
from replay import Rotation
from trial import ALPHABET, NOTE, RESULTS, ROOT, Setting, dated, pin, write_json


SOURCE_SEED = 2026120334201
PRIMER_SEED = 2026120334202
LENGTHS = (97, 101, 116, 100, 135, 122, 117, 118, 112)
SOURCES = (
    ("English", "kalevala_english_pg5186.txt", "RUNE I."),
    ("Finnish", "kalevala_finnish_pg7000.txt", "Ensimmäinen runo"),
)
CALIBRATION = tuple(Setting("MWYAESA", True, sign, clock) for sign, clock in product(
    (1, -1), ("feedback", "open", "exchanged")
))


def normalized_reference(source, header):
    path = ROOT / "data/reference_texts" / source
    raw_bytes = path.read_bytes()
    lines = raw_bytes.decode("utf-8-sig").splitlines()
    header_line = next(i for i, line in enumerate(lines) if line.strip() == header)
    end_line = next(i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG"))
    assert 0 < header_line < end_line
    body = unicodedata.normalize("NFC", "\n".join(lines[header_line + 1:end_line])).upper()
    text = re.sub(r"[^A-ZÅÄÖ]+", " ", body).strip()
    return text, {
        "input": pin(path, raw_bytes), "header_and_end_line_numbers": [header_line + 1, end_line + 1],
        "normalized_chars": len(text),
    }


def source_tiles(source, header, rng):
    text, source_pin = normalized_reference(source, header)
    width = sum(LENGTHS)
    eligible = len(text) // width
    sample_seed, shuffle_seed = (rng.getrandbits(64) for _ in range(2))
    chosen = random.Random(sample_seed).sample(range(eligible), 64)
    shuffle_rng = random.Random(shuffle_seed)
    packets = []
    for tile in chosen:
        original, shuffled = [], []
        cursor = tile * width
        for size in LENGTHS:
            piece = text[cursor:cursor + size]
            cursor += size
            ranks = tuple(ALPHABET.index(letter) for letter in piece)
            shuffled_ranks = list(ranks)
            shuffle_rng.shuffle(shuffled_ranks)
            assert Counter(ranks) == Counter(shuffled_ranks)
            original.append(ranks)
            shuffled.append(tuple(shuffled_ranks))
        packets.append((original, shuffled))
    return packets, {
        **source_pin, "eligible_nonoverlapping_tiles": eligible,
        "tile_seed": sample_seed, "shuffle_seed": shuffle_seed, "tiles": chosen,
    }


def payload_doubles(encoded):
    return tuple(i for i, (a, b) in enumerate(zip(encoded, encoded[1:])) if a == b)


def describe_packets(packets):
    return {
        "packet_doubles": [packet["payload_doubles"] for packet in packets],
        "packet_glyph_support": [packet["glyph_support"] for packet in packets],
        "packet_indicator_join_doubles": sum(packet["indicator_join_doubles"] for packet in packets),
        "zero_double_panels": sum(packet["zero_double_panels"] for packet in packets),
        "zero_double_packets": sum(packet["all_zero_double"] for packet in packets),
        "full_support_packets": sum(packet["glyph_support"] == 83 for packet in packets),
        "full_support_and_zero_double_packets": sum(
            packet["all_zero_double"] and packet["glyph_support"] == 83 for packet in packets
        ),
        "first_payload_double": next(
            ({"packet": i, **row["witness"]} for i, row in enumerate(packets, 1) if row["witness"]),
            None,
        ),
    }


def synchronization_census(times):
    finite = Counter(time for time in times if time is not None)
    return {
        "panel_count": len(times), "unrejoined_at_end": times.count(None),
        "coalescence_time_census": dict(sorted(finite.items())),
    }


def control_tail(body, rng):
    tail = list(body[24:])
    random.Random(rng.getrandbits(64)).shuffle(tail)
    control = (*body[:24], *tail)
    assert Counter(control) == Counter(body)
    assert control[:24] == body[:24] and len(control) == len(body)
    return control


def source_comparison(setting, clock, updates, table, packets, primer_rng):
    original_reference = Rotation(setting, INVENTORY)
    alternate_setting = Setting("ESAMWYA", True, setting.sign, setting.clock)
    alternate_reference = Rotation(alternate_setting, INVENTORY)
    outputs = {"source_order": [], "source_histogram_shuffle": []}
    coalescence = {"source_order": [], "prefix_retained_ciphertext_shuffle": []}
    for original, shuffled in packets:
        for arm, packet in zip(outputs, (original, shuffled)):
            repeats, joins, no_double_panels = 0, 0, 0
            seen = set()
            witness = None
            for panel, ranks in enumerate(packet):
                plaintext = "".join(ALPHABET[p] for p in ranks)
                canonical = clock.encode(plaintext)
                alternative = alternate_reference.encode(plaintext)
                assert canonical == original_reference.encode(plaintext)
                payload = canonical[1:]
                predicted = tuple(
                    i for i, (p, r) in enumerate(zip(ranks, ranks[1:])) if table[i % PERIOD][p] == r
                )
                assert predicted == payload_doubles(payload) == payload_doubles(alternative[1:])
                repeats += len(predicted)
                join_repeat = canonical[0] == canonical[1]
                joins += join_repeat
                no_double_panels += not (predicted or join_repeat)
                seen.update(canonical)
                if predicted and witness is None:
                    i = predicted[0]
                    witness = {
                        "panel": panel + 1, "payload_cells": [i, i + 1],
                        "plaintext_pair": plaintext[i:i + 2], "emitted_glyph": payload[i],
                    }
                if arm == "source_order":
                    control = control_tail(payload, primer_rng)
                    for seq, results in zip((payload, control), coalescence.values()):
                        results.append(compare_primers(seq, clock, original_reference, updates))
            outputs[arm].append({
                "payload_doubles": repeats, "indicator_join_doubles": joins,
                "zero_double_panels": no_double_panels, "glyph_support": len(seen),
                "all_zero_double": repeats == joins == 0, "witness": witness,
            })
    return {
        "collisions": {arm: describe_packets(rows) for arm, rows in outputs.items()},
        "primer": {arm: synchronization_census(values) for arm, values in coalescence.items()},
        "prefix_coalescence_matches": sum(
            actual == control
            for actual, control in zip(coalescence["source_order"], coalescence["prefix_retained_ciphertext_shuffle"])
            if actual is not None and actual <= 24
        ),
    }


def main():
    start = dated()
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("### Follow-up 1", 1)[1]
    protocol = protocol.split("### Follow-up 3", 1)[0].split("\n## Results\n", 1)[0].strip()
    source_rng = random.Random(SOURCE_SEED)
    primer_rng = random.Random(PRIMER_SEED)
    combos = {}
    source_pins = {}
    for language, file_name, header in SOURCES:
        combos[language], source_pins[language] = source_tiles(file_name, header, source_rng)
    rows = []
    for setting in CALIBRATION:
        clock, updates = clock_updates(setting)
        table, collision = collision_table(setting, updates)
        assert collision["nonzero_increment_witness"] and collision["zero_increment_witness"]
        survival = synchronization(setting, updates)
        source_result = {
            language: source_comparison(setting, clock, updates, table, packets, primer_rng)
            for language, packets in combos.items()
        }
        for result in source_result.values():
            native_census = result["primer"]["source_order"]["coalescence_time_census"]
            null_census = result["primer"]["prefix_retained_ciphertext_shuffle"]["coalescence_time_census"]
            assert all(native_census.get(i, 0) == null_census.get(i, 0) for i in range(1, 25))
            assert sum(native_census.get(i, 0) for i in range(1, 25)) == result["prefix_coalescence_matches"]
        rows.append({
            "setting": asdict(setting), "local_collisions": collision,
            "synchronization": survival, "sources": source_result,
        })
        print(f"Checked {setting.clock}, sign {setting.sign:+d}.", flush=True)
    report = {
        "command": "python3 -B scripts/work/W342/followup.py",
        "start_utc": start, "end_utc": dated(), "elapsed_seconds": time.perf_counter() - begin,
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "menu": rows, "sources": source_pins, "payload_lengths": LENGTHS,
        "source_seed": SOURCE_SEED, "primer_seed": PRIMER_SEED,
    }
    write_json(RESULTS / "followup.json", report)


if __name__ == "__main__":
    main()
