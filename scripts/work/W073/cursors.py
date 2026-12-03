"""Screen two literal key-word cursor conventions with longer periods."""

import hashlib
import json
import random
import time
from collections import Counter
from functools import partial
from itertools import cycle, islice

import encode
from framing import FRAMES, INDICATOR, PREFIX, decode_packet
from screen import (
    ALPHABET, CSV_PATH, MENU, NOTE, NULL_COUNT, OUTPUT, PLANTS, RESULT, SEED,
    constrained_shuffle, decrypt, no_double, null_ranges, read_bodies, summaries, write_json,
)

SETTINGS = [
    (mode, setting, words, period)
    for mode, period in (("visits", 240), ("all_cells", 60))
    for setting, words in MENU.items() if setting != "fixed_pond"
] + [("visits", "fixed_pond", MENU["fixed_pond"], 4)]
KNOWN_BLOCKS = {
    ("visits", "printed"): "PONDP TREET LEDGE SUNSU ONDPO REETR LEDGE NSUNS",
    ("visits", "reversed"): "SUNSU LEDGE TREET PONDP NSUNS LEDGE REETR ONDPO",
    ("all_cells", "printed"): "PONDP REETR LEDGE SUNSU PONDP REETR LEDGE NSUNS",
    ("all_cells", "reversed"): "SUNSU LEDGE EETRE DPOND NSUNS LEDGE EETRE DPOND",
    ("visits", "fixed_pond"): "PONDP ONDPO NDPON DPOND PONDP ONDPO NDPON DPOND",
}


def cursor_ranks(words, length, start, mode):
    for position in range(start, start + length):
        block, cell = divmod(position, 5)
        word = words[block % len(words)]
        cursor = position if mode == "all_cells" else 5 * (block // len(words)) + cell
        yield ALPHABET.index(word[cursor % len(word)])


def forward_word_clock(words, mode):
    streams = {word: cycle(word) for word in words}
    for active in cycle(words):
        for _ in range(5):
            if mode == "all_cells":
                current = {word: next(stream) for word, stream in streams.items()}
                yield current[active]
            else:
                yield next(streams[active])


def forward_packet(texts, words, mode, chart, indicators, carry):
    ranks_to_letters = encode.alphabet()
    ring = tuple(chart) * 2
    clock = forward_word_clock(words, mode)
    cipher = {}
    for body, text in texts.items():
        if not carry:
            clock = forward_word_clock(words, mode)
        encrypted = [
            ring[ranks_to_letters.index(char) + ranks_to_letters.index(key)]
            for char, key in zip(text, clock)
        ]
        cipher[body] = [indicators[body]] + encrypted if indicators is not None else encrypted
    return cipher


def clocks_for(mode):
    return partial(decrypt, clock=partial(cursor_ranks, mode=mode))


def plants():
    chart = [glyph for glyph in range(125) if glyph % 3 != 1]
    vectors = 0
    plaintexts = dict(zip(("A", "B", "C"),
                          (PLANTS[0] + " " + PLANTS[0], PLANTS[1] + " " + 2 * PLANTS[1],
                           PLANTS[2] + PLANTS[0])))
    assert min(map(len, plaintexts.values())) > 240
    for mode, setting, words, period in SETTINGS:
        expected = KNOWN_BLOCKS[mode, setting].replace(" ", "")
        observed = "".join(ALPHABET[value] for value in cursor_ranks(words, len(expected), 0, mode))
        assert observed == expected
        assert "".join(islice(forward_word_clock(words, mode), len(expected))) == expected
        vectors += 1
        period_twice = list(cursor_ranks(words, period * 2, 0, mode))
        assert period_twice[:period] == period_twice[period:]
        assert all(period_twice[:period] != period_twice[shift:shift + period]
                   for shift in range(1, period))
        for skip, carry in FRAMES.values():
            indicators = dict.fromkeys(plaintexts, INDICATOR) if skip else None
            cipher = forward_packet(plaintexts, words, mode, chart, indicators, carry)
            assert decode_packet(cipher, words, chart, skip, carry, clocks_for(mode)) == plaintexts
            assert decode_packet(cipher, words, chart, skip, not carry, clocks_for(mode)) != plaintexts
    pond = MENU["fixed_pond"]
    assert list(cursor_ranks(pond, 480, 0, "visits")) == list(cursor_ranks(pond, 480, 0, "all_cells"))
    return {"known_vectors": vectors, "known_vector_length": 40, "exact_periods": len(SETTINGS),
            "body_lengths": list(map(len, plaintexts.values())), "body_roundtrips": 60,
            "wrong_reset_packet_inequalities": 20}


def prefix_lock(bodies, seed):
    rng = random.Random(seed)
    shuffled, counts = {}, []
    for name, row in bodies.items():
        tail = row[PREFIX:]
        for attempt in range(1, 10001):
            permuted = list(tail)
            rng.shuffle(permuted)
            if permuted != tail and row[PREFIX - 1] != permuted[0] and no_double(permuted):
                shuffled[name] = row[:PREFIX] + permuted
                counts.append(attempt)
                break
        else:
            raise RuntimeError(f"No valid shuffled body {name} with seed {seed}")
    return shuffled, counts


def check_packet(packet, observed, prefix):
    for name, row in packet.items():
        assert Counter(row) == Counter(observed[name]) and no_double(row)
        if prefix:
            assert row[:PREFIX] == observed[name][:PREFIX] and row != observed[name]


def run_menu(packet, chart):
    output = {}
    for frame, (skip, carry) in FRAMES.items():
        indicators = {name: row[0] for name, row in packet.items()} if skip else None
        for mode, setting, words, _ in SETTINGS:
            texts = decode_packet(packet, words, chart, skip, carry, clocks_for(mode))
            rebuilt = forward_packet(texts, words, mode, chart, indicators, carry)
            assert rebuilt == packet, (frame, mode, setting)
            output[f"{frame}/{mode}/{setting}"] = texts
    return output


def main():
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("## Follow-up 5 —", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    known_answers = plants()
    _, bodies, chart = read_bodies(CSV_PATH.read_bytes())
    eye = run_menu(bodies, chart)
    eye_counts = {setting: summaries(texts) for setting, texts in eye.items()}
    original = json.loads((RESULT / "primary.json").read_text())["shuffle_packets"]
    master = random.Random(SEED)
    for _ in range(247):
        master.getrandbits(64)
    nulls, counts, metadata = [], {"primary": [], "prefix_locked": []}, []
    for packet_info in original:
        rows, attempts = constrained_shuffle(list(bodies.values()), packet_info["seed"])
        assert attempts == packet_info["attempts"]
        packet = dict(zip(bodies, rows))
        check_packet(packet, bodies, prefix=False)
        decoded = run_menu(packet, chart)
        nulls.append(decoded)
        counts["primary"].append({setting: summaries(texts) for setting, texts in decoded.items()})
    for replicate in range(1, NULL_COUNT + 1):
        seed = master.getrandbits(64)
        packet, attempts = prefix_lock(bodies, seed)
        check_packet(packet, bodies, prefix=True)
        decoded = run_menu(packet, chart)
        nulls.append(decoded)
        counts["prefix_locked"].append({setting: summaries(texts) for setting, texts in decoded.items()})
        metadata.append({"replicate": replicate, "seed": seed, "attempts": attempts})
    receipt = {
        "command": "python3 -B scripts/work/W073/cursors.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "known_answers": known_answers,
        "schedules": {f"{mode}/{setting}": period for mode, setting, _, period in SETTINGS},
        "eye_replays": len(eye) * len(bodies),
        "null_replays": len(nulls) * len(eye) * len(bodies),
        "eye_diagnostics": eye_counts,
        "null_diagnostic_min_median_max": {name: null_ranges(rows, eye_counts)
                                          for name, rows in counts.items()},
        "prefix_locked_null_packets": metadata,
        "eye_output": write_json(OUTPUT / "cursor_eye.json", eye),
        "null_output": write_json(OUTPUT / "cursor_null.json", nulls),
    }
    receipt["elapsed_seconds"] = time.perf_counter() - begin
    write_json(RESULT / "cursors.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items()
                      if key not in ("prefix_locked_null_packets", "null_diagnostic_min_median_max")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
