"""Census the Wheatstone short-return invariants without fitting a glyph order."""

from array import array
from collections import Counter
from itertools import accumulate, product
from pathlib import Path
import random
from time import perf_counter

import controls
import dial
import mechanical
from run import ALPHABET, FRAMED, LENGTHS, NOTE, load_eye, pin, publish, utc, w060


LETTERS = ALPHABET.index(" ")
LAGS = (1, 2, 3)


def same_glyph_counts(body):
    return tuple(sum(left == right for left, right in zip(body, body[lag:])) for lag in LAGS)


def prefix(markers):
    return array("I", accumulate(markers, initial=0))


def return_prefixes(phases):
    return tuple(prefix(a == b for a, b in zip(phases, phases[lag:])) for lag in LAGS)


def profile(source, direction, width):
    travel = [dial.directed_step(a, b, width + 1, direction) for a, b in zip(source, source[1:])]
    phases = bytes(step % width for step in accumulate(travel, initial=0))
    returns = return_prefixes(phases)
    illegal = prefix(step == width + 1 for step in travel)

    # The long hand's move to a smaller rank (clockwise), a larger rank
    # (counterclockwise), or its full illegal turn shifts the strip one tooth.
    shifted = accumulate(direction * (b - a) <= 0 for a, b in zip(source, source[1:]))
    strip = bytes([(source[0] % width)] + [(rank + direction * wraps) % width
                                          for rank, wraps in zip(source[1:], shifted)])
    assert returns == return_prefixes(strip)
    assert illegal == prefix(a == b for a, b in zip(source, source[1:]))
    return illegal, returns


def tally(table, start, length):
    end = start + length
    illegal, returns = table
    forbidden = illegal[end - 1] - illegal[start]
    counts = tuple(row[end - lag] - row[start] for lag, row in zip(LAGS, returns))
    return forbidden, counts


def census(table, source_len, length, wanted):
    illegal, (lag1, lag2, lag3) = table
    assert wanted[0] == 0
    window_count = source_len - length + 1
    legal = 0
    joint = Counter()
    for i in range(window_count):
        end = i + length
        if illegal[end - 1] != illegal[i]:
            continue
        legal += 1
        if lag1[end - 1] == lag1[i]:
            joint[(lag2[end - 2] - lag2[i], lag3[end - 3] - lag3[i])] += 1
    return {"starts": window_count, "legal": legal, "zero_adjacent_returns": sum(joint.values()),
            "matching": joint[wanted[1:]],
            "joint_lags_2_3": {f"{a},{b}": value for (a, b), value in sorted(joint.items())}}


def source_form(source, letters_only, repair):
    if letters_only:
        source = bytes(rank for rank in source if rank < LETTERS)
    if not repair:
        return source
    repaired = bytearray()
    q, x = ALPHABET.index("Q"), ALPHABET.index("X")
    for rank in source:
        if repaired and rank == repaired[-1]:
            rank = x if rank == q else q
        repaired.append(rank)
    return bytes(repaired)


def check_physical(source, direction, width, wanted):
    ring = list(range(width - 1, -1, -1))
    cipher = mechanical.encode(source, ring, direction)
    assert same_glyph_counts(cipher) == wanted
    assert all((cipher[i] == cipher[i + 1]) == (source[i + 1] == (source[i] - direction) % (width + 1))
               for i in range(len(source) - 1))
    if wanted[0] == 0:
        assert all((cipher[i] == cipher[i + 2]) == (source[i + 2] == (source[i] - direction) % (width + 1))
                   for i in range(len(source) - 2))


def self_check():
    tiny, tiny_zero_adjacent, loops, all_legal, direct_windows = 0, 0, 0, 0, 0
    for width in range(2, 6):
        for length in range(2, 6):
            for source in product(range(width), repeat=length):
                if any(a == b for a, b in zip(source, source[1:])):
                    continue
                for d in (1, -1):
                    table = profile(source, d, width)
                    # Prefix differences for lags at least the window length
                    # are outside the census API. The absent pairs count zero.
                    result = tuple(row[-1] for row in table[1])
                    assert table[0][-1] == 0
                    check_physical(source, d, width, result)
                    tiny += 1
                    tiny_zero_adjacent += result[0] == 0
    rng = random.Random(102086)
    for i in range(24):
        width = 8 if i % 2 == 0 else 83
        stream = bytes(rng.randrange(width) for _ in range(19))
        ring = list(range(width))
        for direction in (1, -1):
            table = profile(stream, direction, width)
            for length in range(4, 10):
                found = Counter()
                legal = 0
                for start in range(len(stream) - length + 1):
                    body = stream[start:start + length]
                    illegal = sum(a == b for a, b in zip(body, body[1:]))
                    expected, counts = tally(table, start, length)
                    assert illegal == expected
                    direct_windows += 1
                    if not illegal:
                        legal += 1
                        match = same_glyph_counts(mechanical.encode(body, ring, direction))
                        assert counts == match
                        if counts[0] == 0:
                            found[f"{counts[1]},{counts[2]}"] += 1
                row = census(table, len(stream), length, (0, 0, 0))
                assert row["joint_lags_2_3"] == found and row["legal"] == legal
                all_legal += legal
                loops += 1
    return {"tiny_legal_direction_cases": tiny, "tiny_zero_adjacent_cases": tiny_zero_adjacent,
            "tiny_censuses": loops, "direct_windows": direct_windows, "direct_legal": all_legal}


def sample_pair(source, natural_table, shuffled_table, direction, rng, length, wanted, replay_count):
    sample = {"legal": 0, "source": [0, 0, 0], "shuffled": [0, 0, 0],
              "matched_source": 0, "matched_shuffled": 0, "replayed": 0}
    table_size = len(source) - length + 1
    for index in range(512):
        start = rng.randrange(table_size)
        n_bad, natural = tally(natural_table, start, length)
        null_bad, shuffled = tally(shuffled_table, start, length)
        assert n_bad == null_bad
        if not n_bad:
            sample["legal"] += 1
            for slot, (a, b) in enumerate(zip(natural, shuffled)):
                sample["source"][slot] += a
                sample["shuffled"][slot] += b
            sample["matched_source"] += natural == wanted
            sample["matched_shuffled"] += shuffled == wanted
        if index < replay_count:
            candidate = start
            while True:
                bad, counts = tally(natural_table, candidate, length)
                window = source[candidate:candidate + length]
                assert bad == sum(a == b for a, b in zip(window, window[1:]))
                if not bad:
                    check_physical(window, direction, 83, counts)
                    sample["replayed"] += 1
                    break
                candidate = (candidate + 1) % table_size
                if candidate == start:
                    raise AssertionError("No legal source window for the replay control")
    return sample


def study(source, direction, seed, observed):
    natural = profile(source, direction, 83)
    rng = random.Random(seed)
    letter_order = list(range(LETTERS))
    rng.shuffle(letter_order)
    permutation = bytes(letter_order + list(range(LETTERS, 256)))
    relabelled = profile(source.translate(permutation), direction, 83)
    rows = {}
    for i, (name, length, wanted) in enumerate(zip(FRAMED, LENGTHS, observed)):
        rows[name] = census(natural, len(source), length, wanted)
        rows[name]["paired_control"] = sample_pair(source, natural, relabelled, direction, rng,
                                                  length, wanted, 2 if i < 8 else 0)
    return {"prepared_source_length": len(source), "null_seed": seed, "bodies": rows}


def main():
    start, begun = perf_counter(), utc()
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 3", 1)[1].split("## What was run", 1)[0]
    test = self_check()
    editions = {language: w060.halves(language) for language in ("EN", "FI")}
    known = 0
    for language, seed in (("EN", 102060), ("FI", 102061)):
        known_bodies, _, _ = controls.draw_text(editions[language][1], LENGTHS, seed)
        for body in known_bodies:
            for direction in (1, -1):
                table = profile(body, direction, 83)
                bad, expected = tally(table, 0, len(body))
                assert bad == 0
                check_physical(body, direction, 83, expected)
                known += 1
    bodies, _, raw, _, eye_pins = load_eye()
    observed = [same_glyph_counts(body) for body in bodies]
    assert all(counts[0] == 0 for counts in observed)
    assert observed == [tuple(sum(raw_row[i] == raw_row[i + lag]
                                  for i in range(1, len(raw_row) - lag)) for lag in LAGS)
                        for raw_row in raw]
    cells = {}
    for language, half, letters, repair, direction in product(("EN", "FI"), (0, 1), (False, True),
                                                               (False, True), (1, -1)):
        source = source_form(editions[language][half], letters, repair)
        tag = "/".join([language, str(half + 1), "letters" if letters else "spaced",
                        "Q" if repair else "raw", "cw" if direction == 1 else "ccw"])
        cells[tag] = study(source, direction, 102085 + len(cells), observed)
    result = {"begun_utc": begun, "finished_utc": utc(), "elapsed_seconds": perf_counter() - start,
              "protocol": pin(protocol.encode("utf-8")), "code": pin(Path(__file__).read_bytes()),
              "input_pins": eye_pins, "known_bodies_replayed": known, "self_check": test,
              "eye_lag_counts": dict(zip(FRAMED, observed)), "cells": cells}
    publish("source-returns", result)


if __name__ == "__main__":
    main()
