"""Literal two-rail ciphertext feedback as a rival to plaintext feedback."""

import json
from dataclasses import replace
from pathlib import Path

import replay
import trial


MENU = [replace(s, mechanism="ciphertext") for s in trial.MENU if s.mechanism == "feedback"]


def decode(panel, setting, chart):
    ranks = {glyph: i for i, glyph in enumerate(chart)}
    encoded = {rail: [] for rail in setting.primers}
    seeds = {rail: [trial.LETTER_RANK[p] for p in text] for rail, text in setting.primers.items()}
    output = []
    for rail, glyph in zip(trial.clocks(panel, setting), panel.values[setting.start:]):
        seed, history = seeds[rail], encoded[rail]
        index = len(history)
        tap = seed[index] if index < len(seed) else history[index - len(seed)]
        rank = ranks[glyph]
        output.append(trial.ALPHABET[(rank - setting.sign * tap) % len(chart)])
        history.append(rank)
    return "".join(output)


def encode(plain, triangles, prefix, setting, chart):
    positions = replay.partition(triangles, setting.primers, setting.frame, setting.mechanism)
    output = list(prefix) + [None] * len(plain)
    for rail, cells in positions.items():
        emissions = [trial.ALPHABET.index(p) for p in setting.primers[rail]]
        for t, pos in enumerate(cells):
            value = (trial.ALPHABET.index(plain[pos - setting.start]) + setting.sign * emissions[t]) % len(chart)
            emissions.append(value)
            output[pos] = chart[value]
    assert all(glyph is not None for glyph in output)
    return output


def independent_inverse(panel, setting, chart):
    groups = replay.partition(panel.triangles, setting.primers, setting.frame, setting.mechanism)
    result = [None] * (len(panel.values) - setting.start)
    for rail, cells in groups.items():
        values = [chart.index(panel.values[i]) for i in cells]
        seed = [trial.ALPHABET.index(p) for p in setting.primers[rail]]
        shifts = (seed + values)[:len(values)]
        assert len(values) == len(shifts)
        for pos, value, shift in zip(cells, values, shifts):
            result[pos - setting.start] = trial.ALPHABET[(value - setting.sign * shift) % len(chart)]
    assert all(letter is not None for letter in result)
    return "".join(result)


def checked_decode(panel, setting, chart):
    plain = decode(panel, setting, chart)
    assert plain == independent_inverse(panel, setting, chart)
    wire = encode(plain, panel.triangles, panel.values[:setting.start], setting, chart)
    assert wire == panel.values
    assert replay.render(wire, panel.triangles, panel.widths) == panel.rows
    return plain


def controls(menu):
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    for i, setting in enumerate(menu):
        exercise = trial.ALPHABET + trial.ALPHABET[::-1]
        for plain in (*trial.PLANT_TEXT[i % len(trial.PLANT_TEXT)], exercise):
            # Use only the geometry from the plaintext-feedback plant builder.
            shape = trial.make_plant(plain, replace(setting, mechanism="feedback"), chart)
            rows = replay.render(encode(plain, shape.triangles, shape.values[:setting.start], setting, chart),
                                 shape.triangles, shape.widths)
            triangles = replay.physical_triangles(rows)
            panel = trial.Panel([t.value for t in triangles], [t.rail for t in triangles], triangles, rows)
            assert checked_decode(panel, setting, chart) == plain
            assert trial.decrypt(panel, replace(setting, mechanism="feedback"), chart) != plain
    return {"bilingual_packets": len(menu), "exact_bodies": 2 * len(menu), "all_rank_exercises": len(menu),
            "wrong_feedback_law_changes": 3 * len(menu)}


def main():
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 1 —", 1)[1].split("\n### Follow-up 2 —", 1)[0].strip()
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    receipt = trial.launch(MENU, "ciphertext", "python3 -B scripts/work/W307/ciphertext.py", protocol,
                           check_plants=controls, decode=checked_decode, extra_code=(Path(__file__).resolve(),))
    assert receipt["null_packets"] == primary["null_packets"]


if __name__ == "__main__":
    main()
