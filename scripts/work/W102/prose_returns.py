"""Measure the exact joint six-lag return counts without finding source positions."""

from itertools import accumulate, product
from pathlib import Path
import random
from time import perf_counter

import dial
import mechanical
from run import ALPHABET, BULK, FRAMED, LENGTHS, NOTE, load_eye, pin, publish, utc, w060
from source_returns import LETTERS, prefix, source_form


SOURCES = {
    "EN-prose": ("alice_pg11.txt", "utf-8-sig", "Alice was beginning to get very tired",
                 "https://raw.githubusercontent.com/GITenberg/Alice-s-Adventures-in-Wonderland_11/master/11.txt"),
    "FI-prose": ("seitseman_pg11940.txt", "iso-8859-1", "Jukolan talo, eteläisessä Hämeessä",
                 "https://raw.githubusercontent.com/GITenberg/Seitsem-n-veljest-Kertomus_11940/master/11940-8.txt"),
}
LAGS = range(1, 7)


def read_prose(filename, encoding, opening, url):
    content = (BULK / filename).read_bytes()
    lines = content.decode(encoding).splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("*** START OF"))
    end = next(i for i, line in enumerate(lines) if line.startswith("*** END OF"))
    first = next(i for i in range(start, end) if opening in lines[i])
    last = next((i for i in range(first, end) if lines[i].startswith("End of the Project Gutenberg EBook")), end)
    normalized = w060.normalize(lines[first:last])
    ranks = {letter: i for i, letter in enumerate(ALPHABET)}
    return bytes(ranks[letter] for letter in normalized), {
        **pin(content), "file": filename, "url": url, "encoding": encoding,
        "line_interval_1_based_exclusive_end": [first + 1, last + 1], "normalized_length": len(normalized),
    }


def counts(body):
    return tuple(sum(a == b for a, b in zip(body, body[k:])) for k in LAGS)


def return_tables(phases):
    return tuple(prefix(a == b for a, b in zip(phases, phases[k:])) for k in LAGS)


def tables(source, direction, width):
    travel = [dial.directed_step(a, b, width + 1, direction) for a, b in zip(source, source[1:])]
    phases = bytes(n % width for n in accumulate(travel, initial=0))
    shifted = accumulate(direction * (b - a) <= 0 for a, b in zip(source, source[1:]))
    strip = bytes([source[0] % width] + [(rank + direction * w) % width
                                        for rank, w in zip(source[1:], shifted)])
    measured = return_tables(phases)
    assert measured == return_tables(strip)
    return prefix(a == b for a, b in zip(source, source[1:])), measured


def return_vector(returns, left, length):
    right = left + length
    return tuple(row[right - k] - row[left] if k < length else 0 for k, row in zip(LAGS, returns))


def count_windows(profile, length, wanted):
    illegal, (lag1, lag2, lag3, lag4, lag5, lag6) = profile
    window_count = len(illegal) - length + 1
    assert len(wanted) == 6 and wanted[0] == 0
    legal = three = six = 0
    for left in range(window_count):
        right = left + length
        if illegal[right - 1] != illegal[left]:
            continue
        legal += 1
        if lag1[right - 1] != lag1[left]:
            continue
        if lag2[right - 2] - lag2[left] == wanted[1] and lag3[right - 3] - lag3[left] == wanted[2]:
            three += 1
            if (lag4[right - 4] - lag4[left] == wanted[3]
                    and lag5[right - 5] - lag5[left] == wanted[4]
                    and lag6[right - 6] - lag6[left] == wanted[5]):
                six += 1
    return {"starts": window_count, "legal": legal, "matching_lags_1_3": three, "matching_lags_1_6": six}


def test_small():
    rng = random.Random(102086)
    checked = 0
    for i in range(24):
        width = 8 if i % 2 == 0 else 83
        stream = bytes(rng.randrange(width) for _ in range(19))
        ring = list(range(width))
        for direction in (1, -1):
            illegal, returns = tables(stream, direction, width)
            for length in range(4, 10):
                for left in range(len(stream) - length + 1):
                    body = stream[left:left + length]
                    usable = all(a != b for a, b in zip(body, body[1:]))
                    assert usable == (illegal[left + length - 1] == illegal[left])
                    if usable:
                        direct = counts(mechanical.encode(body, ring, direction))
                        assert direct == return_vector(returns, left, length)
                    checked += 1
    return checked


def cell(source, direction, seed, observed):
    real = tables(source, direction, 83)
    rng = random.Random(seed)
    letters = list(range(LETTERS))
    rng.shuffle(letters)
    perm = bytes(letters + list(range(LETTERS, 256)))
    null = tables(source.translate(perm), direction, 83)
    assert real[0] == null[0]
    candidate_checks = 0
    rows = {}
    for i, (name, length, wanted) in enumerate(zip(FRAMED, LENGTHS, observed)):
        measured = count_windows(real, length, wanted)
        paired = [0, 0, 0, 0, 0]
        for trial in range(256):
            left = rng.randrange(measured["starts"])
            if i < 2 and trial == 0:
                for distance in range(measured["starts"]):
                    begin = (left + distance) % measured["starts"]
                    body = source[begin:begin + length]
                    if all(a != b for a, b in zip(body, body[1:])):
                        direct = counts(mechanical.encode(body, list(range(83)), direction))
                        assert direct == return_vector(real[1], begin, length)
                        candidate_checks += 1
                        break
                else:
                    raise AssertionError("Expected a legal source window for the control")
            if real[0][left + length - 1] == real[0][left]:
                natural = return_vector(real[1], left, length)
                shuffled = return_vector(null[1], left, length)
                paired[0] += 1
                paired[1] += natural[:3] == wanted[:3]
                paired[2] += natural == wanted
                paired[3] += shuffled[:3] == wanted[:3]
                paired[4] += shuffled == wanted
        measured["paired_control"] = dict(zip(("legal", "real_3", "real_6", "shuffled_3", "shuffled_6"), paired))
        rows[name] = measured
    return {"source_length": len(source), "mechanical_controls": candidate_checks,
            "seed": seed, "bodies": rows}


def main():
    start, begun = perf_counter(), utc()
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 6", 1)[1].split("## What was run", 1)[0]
    tiny = test_small()
    texts = {f"{lang}-verse-{i}": body for lang in ("EN", "FI")
             for i, body in enumerate(w060.halves(lang), 1)}
    prose = {}
    for tag, args in SOURCES.items():
        texts[tag], prose[tag] = read_prose(*args)
    bodies, _, raw, _, eye_pins = load_eye()
    observed = [counts(body) for body in bodies]
    assert observed == [counts(row[1:]) for row in raw]
    cells = {}
    for (name, source), letters, repair, direction in product(texts.items(), (False, True), (False, True), (1, -1)):
        label = "/".join((name, "letters" if letters else "spaced", "Q" if repair else "raw",
                          "cw" if direction == 1 else "ccw"))
        cells[label] = cell(source_form(source, letters, repair), direction, 102100 + len(cells), observed)
    result = {"begun_utc": begun, "finished_utc": utc(), "elapsed_seconds": perf_counter() - start,
              "protocol": pin(protocol.encode("utf-8")), "code": pin(Path(__file__).read_bytes()),
              "input_pins": eye_pins, "prose_sources": prose, "tiny_controls": tiny,
              "observed": dict(zip(FRAMED, observed)), "cells": cells}
    publish("prose-returns", result)


if __name__ == "__main__":
    main()
