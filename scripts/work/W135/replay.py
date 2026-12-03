"""Re-encode the literal trial output using closed-form gear sums."""

import sys
from pathlib import Path
from string import ascii_uppercase

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W091"))
from framing import extract_geometry, rebuild_rows, rendered_rows, verify_replay


def wheels(setting, glyphs):
    base = ascii_uppercase + "ÅÄÖ " + "".join(
        chr(codepoint) for codepoint in range(33, 127) if chr(codepoint) not in ascii_uppercase
    )[:53]
    seeds = ("VOGELSTRAUZIBQFJNDHKXMCYPW", "PORTUGALMIXJKSZFWVEDQCNYHB")
    if setting[1] == "swapped":
        seeds = seeds[::-1]
    plain = "".join(sorted(base, key=lambda letter: (letter not in seeds[0],
                    seeds[0].index(letter) if letter in seeds[0] else base.index(letter))))
    display = [
        glyphs[base.index(letter)] for letter in
        sorted(base, key=lambda letter: (letter not in seeds[1],
               seeds[1].index(letter) if letter in seeds[1] else base.index(letter)))
    ]
    return plain, display


def shift_at(cell, phase, direction):
    gear = (7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9)
    if direction == "reverse":
        gear = gear[::-1]
    wheel = gear[phase:] + gear[:phase]
    revolutions, remaining = divmod(cell, len(wheel))
    return (revolutions * sum(wheel) + sum(wheel[:remaining])) % 83


def encode(body, frame, setting, glyphs):
    plain, display = wheels(setting, glyphs)
    phase = frame % 17 if setting[0] == "frame" else 0
    return [frame] + [
        display[(plain.index(char) + shift_at(cell, phase, setting[2])) % len(display)]
        for cell, char in enumerate(body)
    ]


def verify_physical(encoded, glyphs, numeric, panels):
    return verify_replay(
        [[glyphs.index(value) for value in panel[1:]] for panel in encoded],
        glyphs, numeric, panels,
    )
