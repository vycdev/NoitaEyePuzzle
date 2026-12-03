"""Screen literal word clocks that start a new block at a physical row pair."""

import csv
import hashlib
import io
import json
import random
import time
from collections import Counter
from itertools import cycle, groupby, islice

import encode
from screen import (
    ALPHABET, CSV_PATH, MENU, NOTE, NULL_COUNT, OUTPUT, PLANTS, RESULT, SEED,
    decrypt, no_double, read_bodies, write_json,
)

SETTINGS = [(skip, carry, name, words) for skip in (False, True) for carry in (False, True)
            for name, words in MENU.items() if not (carry and name == "fixed_pond")]
PREFIX = 25
INDICATOR = 66


def read_segments(csv_bytes, bodies):
    rows = {name: [] for name in bodies}
    for cell in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        rows[cell["message"]].append((int(cell["row_pair"]), int(cell["value"])))
    segments = {}
    messages = json.loads((CSV_PATH.parent / "messages.json").read_bytes())["messages"]
    for name in bodies:
        pairs = [list(row) for _, row in groupby(rows[name][1:], key=lambda x: x[0])]
        segments[name] = [[glyph for _, glyph in pair] for pair in pairs]
        assert [glyph for pair in segments[name] for glyph in pair] == bodies[name]
        physical_rows = messages[name]["rendered_stream"].removesuffix("5").split("5")
        physical_lengths = [(len(top) + len(bottom)) // 3
                            for top, bottom in zip(physical_rows[::2], physical_rows[1::2])]
        physical_lengths[0] -= 1
        assert list(map(len, segments[name])) == physical_lengths
    return segments


def decrypt_parts(parts, words, chart, skip, carry):
    index = 0
    output = []
    for i, segment in enumerate(parts):
        payload = segment[1:] if i == 0 and skip else segment
        output.append(decrypt(payload, words, chart, start=index))
        if carry:
            index += 5 * ((len(payload) + 4) // 5)
    return output


def reencrypt_parts(plaintexts, words, chart, skip, carry):
    word_order = cycle(words)
    letters = encode.alphabet()
    doubled_chart = list(chart) * 2
    result = []
    for index, text in enumerate(plaintexts):
        if not carry:
            word_order = cycle(words)
        glyphs = []
        iterator = iter(text)
        while True:
            block = list(islice(iterator, 5))
            if not block:
                break
            word = next(word_order)
            glyphs.extend(doubled_chart[letters.index(char) + letters.index(key)]
                          for char, key in zip(block, cycle(word)))
        result.append([INDICATOR] + glyphs if index == 0 and skip else glyphs)
    return result


def positives():
    chart = [glyph for glyph in range(125) if glyph % 3 != 1]
    sizes = ((1, 4, 5, 6, 9, 10, 19, 24), (5, 8, 13, 16, 19, 24), (2, 3, 7))
    count = 0
    for skip, carry, name, words in SETTINGS:
        seen_other = False
        for text, widths in zip((PLANTS[0], PLANTS[1], ALPHABET), sizes):
            cursor = iter(text)
            plaintext = [list(islice(cursor, width)) for width in widths]
            assert list(map(len, plaintext)) == list(widths)
            if skip:
                plaintext[0] = plaintext[0][1:]
            plaintext = ["".join(row) for row in plaintext]
            ciphertext = reencrypt_parts(plaintext, words, chart, skip, carry)
            assert decrypt_parts(ciphertext, words, chart, skip, carry) == plaintext
            seen_other |= decrypt_parts(ciphertext, words, chart, skip, not carry) != plaintext
            count += 1
        assert seen_other == (name != "fixed_pond")
    return {"panel_roundtrips": count, "declared_widths": sizes}


def shuffle_segments(segments, seed):
    rng = random.Random(seed)
    result, attempts = {}, []
    for name, parts in segments.items():
        original = [glyph for row in parts for glyph in row]
        for attempt in range(1, 10001):
            shuffled = []
            offset = 0
            for row in parts:
                locked = max(0, PREFIX - offset)
                tail = row[locked:]
                rng.shuffle(tail)
                shuffled.append(row[:locked] + tail)
                offset += len(row)
            check = [glyph for row in shuffled for glyph in row]
            if check != original and no_double(check):
                break
        else:
            raise RuntimeError(f"No row-pair shuffle for {name} and seed {seed}")
        assert check[:PREFIX] == original[:PREFIX]
        assert [Counter(row) for row in shuffled] == [Counter(row) for row in parts]
        result[name] = shuffled
        attempts.append(attempt)
    return result, attempts


def run_menu(segments, chart):
    output = {}
    for skip, carry, setting, words in SETTINGS:
        label = f"{'skip' if skip else 'include'}_{'place_carry' if carry else 'reset'}/{setting}"
        texts = {}
        for name, parts in segments.items():
            plain = decrypt_parts(parts, words, chart, skip, carry)
            assert reencrypt_parts(plain, words, chart, skip, carry) == parts, (label, name)
            texts[name] = "".join(plain)
        output[label] = texts
    return output


def main():
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("## Follow-up 9 —", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    controls = positives()
    csv_bytes = CSV_PATH.read_bytes()
    _, bodies, chart = read_bodies(csv_bytes)
    segments = read_segments(csv_bytes, bodies)
    eye = run_menu(segments, chart)
    nulls, packets = [], []
    rng = random.Random(SEED)
    for _ in range(346):
        rng.getrandbits(64)
    for replicate in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        shuffled, attempts = shuffle_segments(segments, seed)
        packets.append({"replicate": replicate, "seed": seed, "attempts": attempts})
        nulls.append(run_menu(shuffled, chart))
    receipt = {
        "command": "python3 -B scripts/work/W073/row_pairs.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "csv_sha256": hashlib.sha256(csv_bytes).hexdigest(),
        "controls": controls,
        "row_pair_lengths": {name: list(map(len, row)) for name, row in segments.items()},
        "eye_replays": len(eye) * len(bodies),
        "null_replays": len(nulls) * len(eye) * len(bodies),
        "null_packets": packets,
        "eye_output": write_json(OUTPUT / "row_eye.json", eye),
        "null_output": write_json(OUTPUT / "row_null.json", nulls),
    }
    receipt["elapsed_seconds"] = time.perf_counter() - begin
    write_json(RESULT / "row_pairs.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "null_packets"}, indent=2))


if __name__ == "__main__":
    main()
