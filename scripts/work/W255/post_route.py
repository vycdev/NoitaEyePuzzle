"""Replay the eight literal melodies with the shift assigned at emission."""

import hashlib
import json
import random
import re
import sys
import time
from collections import Counter

import screen
from replay import direct_rank

SOURCE = screen.ROOT / "notes/gather/GATHER_2213.md"


def source_pitches():
    line = next(line for line in SOURCE.read_text(encoding="utf-8").splitlines()
                if line.startswith("| F2213-38 |"))
    melodies = re.search(r'\("([A-G# ]+)", "([A-G# ]+)"\)', line).groups()
    chromatic = "C C# D D# E F F# G G# A A# B".split()
    return tuple(tuple(chromatic.index(note) for note in melody.split()) for melody in melodies)


def decode(raw, index, setting, chart):
    offset = 1 + setting.indicator
    phase = int(setting.west_b and index % 2 == 1)
    inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    decoded = []
    for start in range(offset, len(raw), 5):
        pitch = screen.MELODIES[phase]
        block = raw[start:start + 5]
        route = screen.order(pitch, len(block))
        shifted = [screen.ALPHABET[(inverse[glyph] - setting.sign * pitch[slot]) % 83]
                   for slot, glyph in enumerate(block)]
        plain = [""] * len(block)
        for source, char in zip(route, shifted):
            plain[source] = char
        decoded.extend(plain)
        phase = 1 - phase
    return "".join(decoded)


def encode(text, frames, name, setting, chart, pitches):
    prefix = frames[:2] if setting.indicator else frames[:1]
    ciphertext = list(prefix) + [None] * len(text)
    offset = int(setting.west_b and name.startswith("west"))
    for source, char in enumerate(text):
        block, local = divmod(source, 5)
        notes = pitches[(block + offset) % 2]
        emitted = direct_rank(notes, local, min(5, len(text) - 5 * block))
        symbol = chart[(screen.ALPHABET.index(char) + setting.sign * notes[emitted]) % 83]
        index = len(prefix) + 5 * block + emitted
        assert ciphertext[index] is None
        ciphertext[index] = symbol
    assert None not in ciphertext
    return ciphertext


def checked(raw, reference, i, name, setting, chart, pitches):
    plain = decode(raw, i, setting, chart)
    assert encode(plain, reference, name, setting, chart, pitches) == reference
    return plain


def plants(pitches):
    # A emits original indices 1,3,0,2,4. The three-slot B tail emits 1,0,2.
    plain = "".join(screen.ALPHABET[i] for i in (78, 0, 79, 80, 81, 1, 2, 3))
    expected = [117, 7, 0, 2, 0, 7, 6, 1, 14]
    assert checked(expected, expected, 0, "east1", screen.PRIMARY[0], list(range(83)), pitches) == plain
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    frames = [117, screen.INDICATOR]
    checks, tails = [], {0: set(), 1: set()}
    for j, setting in enumerate(screen.PRIMARY):
        full = encode(screen.ALPHABET, frames, "west1", setting, chart, pitches)
        assert checked(full, full, 1, "west1", setting, chart, pitches) == screen.ALPHABET
        bodies = []
        for i, name in enumerate(screen.NAMES):
            language = (i + j // 2 + 1) % 2
            length = 100 + 10 * (i % 5) + (2 * i + j + 3) % 10
            passage = (screen.EN, screen.FI)[language][(j + 1) % 6]
            assert length <= len(passage)
            plain = passage[:length]
            ciphertext = encode(plain, frames, name, setting, chart, pitches)
            assert checked(ciphertext, ciphertext, i, name, setting, chart, pitches) == plain
            assert screen.decode(ciphertext, name, setting, chart) != plain
            block, tail = divmod(length, 5)
            tails[(block + int(setting.west_b and i % 2 == 1)) % 2].add(tail)
            bodies.append([name, ("EN", "FI")[language], length])
        checks.append({"cell": setting.label, "bodies": bodies})
    assert tails == {0: set(range(5)), 1: set(range(5))}
    return checks


def cohorts(eyes, prior):
    """Regenerate the original controls and check their exact draw receipts."""
    rng = random.Random(screen.SEED)
    for arm, draws in prior["null_draws"].items():
        packets = []
        for expected in draws:
            if arm == "prefix24":
                null, receipt = screen.prefix_null(eyes, rng)
            else:
                assert arm == "prefix24_clock10"
                null, receipt = screen.clock_null(eyes, rng.getrandbits(64))
            receipt["changed_cells"] = sum(a != b for name in screen.NAMES
                                           for a, b in zip(null[name], eyes[name]))
            assert receipt == expected
            packets.append(null)
        assert len(packets) == screen.NULL_COUNT
        yield arm, packets


def evaluate(raw, references, chart, pitches):
    return {f"post/{setting.label.removeprefix('block/')}": {
        name: checked(raw[name], references[name], i, name, setting, chart, pitches)
        for i, name in enumerate(screen.NAMES)} for setting in screen.PRIMARY}


def summarize(eyes, outputs):
    selected, receipts = [], []
    for cell in eyes:
        record = {"cell": cell, "eye": {
            "strict": sum(map(screen.strict_count, eyes[cell].values())),
            "longest_prose": max(map(screen.longest_prose, eyes[cell].values())),
        }}
        for arm, packets in outputs.items():
            lines = [(screen.longest_prose(packet[cell][name]), rep, i, packet[cell][name])
                     for rep, packet in enumerate(packets, 1) for i, name in enumerate(screen.NAMES)]
            ranked = sorted(lines, key=lambda line: (-line[0], line[1], line[2]))
            keep = [line for j, line in enumerate(ranked) if j < 2 or line[0] >= 45]
            counts = [sum(map(screen.strict_count, packet[cell].values())) for packet in packets]
            record[arm] = {"strict_min_max": [min(counts), max(counts)], "longest_prose": ranked[0][0],
                           "selected": [[rep, screen.NAMES[i], run] for run, rep, i, _ in keep]}
            selected.extend(f"{cell} {arm}#{rep} {screen.NAMES[i]} ({len(plain)} cells)\n{plain}"
                            for _, rep, i, plain in keep)
        receipts.append(record)
    return "\n\n".join(selected) + "\n", receipts


def protocol_hash(heading, next_heading):
    text = screen.NOTE.read_text(encoding="utf-8")
    protocol = text.split(heading + "\n", 1)[1].split(next_heading + "\n", 1)[0].strip()
    return hashlib.sha256(protocol.encode("utf-8")).hexdigest()


def main():
    start = time.perf_counter()
    protocol = protocol_hash("### Follow-up 1 — Apply shifts after the route",
                             "### Follow-up 2 — Bound prose coverage with arbitrary block routes")
    pitches = source_pitches()
    assert pitches == screen.MELODIES
    supplied = plants(pitches)
    raw, physical, chart = screen.load_eyes()
    prior_path = screen.RESULTS / "literal.json"
    prior = json.loads(prior_path.read_text(encoding="utf-8"))
    assert chart == prior["chart"]
    eyes = evaluate(raw, physical, chart, pitches)
    outputs = {}
    for arm, packets in cohorts(raw, prior):
        outputs[arm] = [evaluate(null, null, chart, pitches) for null in packets]
        if arm == "prefix24_clock10":
            for packet in outputs[arm]:
                for cell, bodies in packet.items():
                    for name, plain in bodies.items():
                        assert Counter(plain) == Counter(eyes[cell][name])
    selected, diagnostics = summarize(eyes, outputs)
    artifacts = [
        screen.write(screen.GENERATED / "post_eye.txt", screen.display(eyes)),
        screen.write(screen.GENERATED / "post_selected_controls.txt", selected),
        screen.write_json(screen.GENERATED / "post_outputs.json", {"eye": eyes, "nulls": outputs}),
    ]
    receipt = {
        "command": "python3 -B scripts/work/W255/post_route.py",
        "python": sys.version.split()[0], "protocol_sha256": protocol,
        "script": screen.digest(screen.Path(__file__).resolve()),
        "main_receipt": screen.digest(prior_path), "source": screen.digest(SOURCE),
        "pitch_rows": pitches, "plants": supplied, "plant_replays": 72,
        "wrong_operation_tests": 72, "whole_chart_checks": 8, "known_vector_checks": 1,
        "eye_replays": 72, "null_replays": 72 * 2 * screen.NULL_COUNT,
        "diagnostics": diagnostics, "artifacts": artifacts, "seconds": time.perf_counter() - start,
    }
    screen.write_json(screen.RESULTS / "post_route.json", receipt)
    print("Post-route replays", receipt["eye_replays"], receipt["null_replays"], "runtime", receipt["seconds"])


if __name__ == "__main__":
    main()
