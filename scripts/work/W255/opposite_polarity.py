"""Screen both literal opposite-polarity assignments to the A/B rows."""

import json
import time
from collections import Counter
from itertools import product
from pathlib import Path

import post_route
import replay
import screen

MENU = tuple(product((1, -1), (False, True), (False, True), (False, True)))


def decode(raw, index, setting, chart):
    a_sign, west_b, indicator, post = setting
    phase = int(west_b and index % 2 == 1)
    inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    decoded = []
    for start in range(1 + indicator, len(raw), 5):
        pitch = screen.MELODIES[phase]
        sign = (a_sign, -a_sign)[phase]
        block = raw[start:start + 5]
        route = screen.order(pitch, len(block))
        plain = [""] * len(block)
        for emitted, source in enumerate(route):
            slot = emitted if post else source
            plain[source] = screen.ALPHABET[(inverse[block[emitted]] - sign * pitch[slot]) % 83]
        decoded.extend(plain)
        phase = 1 - phase
    return "".join(decoded)


def replay_forward(text, frames, name, setting, chart, pitches):
    a_sign, west_b, indicator, post = setting
    prefix = frames[:2] if indicator else frames[:1]
    ciphertext = list(prefix) + [None] * len(text)
    west_start = int(west_b and name.startswith("west"))
    for source, char in enumerate(text):
        block, local = divmod(source, 5)
        melody = (block + west_start) % 2
        notes = pitches[melody]
        slot = replay.direct_rank(notes, local, min(5, len(text) - 5 * block))
        pitch = notes[slot if post else local] * a_sign * (-1) ** melody
        emitted = len(prefix) + 5 * block + slot
        assert ciphertext[emitted] is None
        ciphertext[emitted] = chart[(screen.ALPHABET.index(char) + pitch) % 83]
    assert None not in ciphertext
    return ciphertext


def label(setting):
    a_sign, west_b, indicator, post = setting
    return "/".join((
        "post" if post else "before",
        f"A{a_sign:+d}-B{-a_sign:+d}",
        "eastA-westB" if west_b else "allA",
        "indicator" if indicator else "cell0",
    ))


def controls(pitches):
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    frames = [117, screen.INDICATOR]
    cohort = []
    for j, setting in enumerate(MENU):
        ciphertext = replay_forward(screen.ALPHABET, frames, "west1", setting, chart, pitches)
        assert decode(ciphertext, 1, setting, chart) == screen.ALPHABET
        panel_lengths = []
        for i, name in enumerate(screen.NAMES):
            length = 100 + 10 * (i % 5) + (2 * i + j) % 10
            language = (i + j // 2) % 2
            text = (screen.EN, screen.FI)[language][j % 6][:length]
            assert length == len(text)
            ciphertext = replay_forward(text, frames, name, setting, chart, pitches)
            assert decode(ciphertext, i, setting, chart) == text
            panel_lengths.append([name, ("EN", "FI")[language], length])
        cohort.append({"cell": label(setting), "panels": panel_lengths})
    return cohort


def evaluate(raw, references, chart, pitches):
    outputs = {}
    for setting in MENU:
        rows = {}
        for i, name in enumerate(screen.NAMES):
            plain = decode(raw[name], i, setting, chart)
            assert replay_forward(plain, references[name], name, setting, chart, pitches) == references[name]
            rows[name] = plain
        outputs[label(setting)] = rows
    return outputs


def main():
    start = time.perf_counter()
    protocol = post_route.protocol_hash("### Follow-up 5 — Give the two printed melodies opposite polarities",
                                        "### Results of the opposite-polarity screen")
    pitches = post_route.source_pitches()
    assert pitches == screen.MELODIES
    supplied = controls(pitches)
    raw, physical, chart = screen.load_eyes()
    prior = json.loads((screen.RESULTS / "literal.json").read_text(encoding="utf-8"))
    eyes = evaluate(raw, physical, chart, pitches)
    nulls = {}
    for arm, packets in post_route.cohorts(raw, prior):
        nulls[arm] = [evaluate(packet, packet, chart, pitches) for packet in packets]
        if arm == "prefix24_clock10":
            for packet in nulls[arm]:
                for cell, bodies in packet.items():
                    for name, plain in bodies.items():
                        assert Counter(plain) == Counter(eyes[cell][name])
    selected, diagnostics = post_route.summarize(eyes, nulls)
    pins = [
        screen.write(screen.GENERATED / "mixed_eye.txt", screen.display(eyes)),
        screen.write(screen.GENERATED / "mixed_selected_controls.txt", selected),
        screen.write_json(screen.GENERATED / "mixed_outputs.json", {"eye": eyes, "nulls": nulls}),
    ]
    receipt = {
        "command": "python3 -B scripts/work/W255/opposite_polarity.py",
        "protocol_sha256": protocol, "script": screen.digest(Path(__file__).resolve()),
        "plants": supplied, "plant_replays": 144, "full_chart_replays": 16,
        "eye_replays": 144, "null_replays": 144 * 2 * screen.NULL_COUNT,
        "diagnostics": diagnostics, "artifacts": pins, "seconds": time.perf_counter() - start,
    }
    screen.write_json(screen.RESULTS / "opposite_polarity.json", receipt)
    print("Opposite-polarity replays", receipt["eye_replays"], receipt["null_replays"],
          "runtime seconds", receipt["seconds"])


if __name__ == "__main__":
    main()
