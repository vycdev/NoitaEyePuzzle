"""Count exact no-double support under the supplied routes on two local editions."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
from random import Random
import re
import signal
from time import perf_counter
import unicodedata

from certificates import source_destinations
import replay
from trial import (
    KEYS, LENGTHS, PANELS, PROSE, RESULT, ROOT, RUN_CAP, SEED, menu, pin,
    protocol_digest, utc, write,
)

REFERENCE = ROOT / "data/reference_texts"
MANIFEST = REFERENCE / "kalevala_manifest.json"
SOURCES = (
    ("EN", "kalevala_english_pg5186.txt", re.compile(r"RUNE [IVXLCDM]+\."), "RUNE I.", "RUNE L."),
    ("FI", "kalevala_finnish_pg7000.txt", re.compile(r"[A-ZÅÄÖ][a-zåäö]+ runo"),
     "Ensimmäinen runo", "Viideskymmenes runo"),
)
SYMBOLS = {symbol: rank for rank, symbol in enumerate(PROSE)}
SPACE = SYMBOLS[" "]
MASTER_SEED = SEED + 300_000
PAIRED_DRAWS = 1_024
SETTINGS = tuple(setting for setting in menu() if not setting.mixed and (
    setting.arm != "identity" or setting.key == KEYS[0]))


def read_runes(source):
    language, name, heading, first, final = source
    metadata = {Path(row["path"]).name: row for row in json.loads(MANIFEST.read_text(encoding="utf-8"))}
    path = REFERENCE / name
    source_pin = pin(path)
    assert source_pin["sha256"] == metadata[name]["sha256"]
    assert source_pin["bytes"] == metadata[name]["size_bytes"]
    lines = [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines()]
    start = lines.index(first)
    finish = lines.index(final, start + 1)
    headings = [i for i in range(start, finish + 1) if heading.fullmatch(lines[i])]
    assert len(headings) == 50 and headings[0] == start and headings[-1] == finish
    runes = []
    for left, right in zip(headings, headings[1:]):
        words = lines[left + 1:right]
        if language == "EN":
            title = next(i for i, line in enumerate(words) if line)
            words = words[title + 1:]
        normalized = unicodedata.normalize("NFC", " ".join(words)).upper()
        text = " ".join(re.findall(r"[A-ZÅÄÖ]+", normalized))
        assert text and not text.startswith(" ") and not text.endswith(" ")
        runes.append(bytes(SYMBOLS[character] for character in text))
    return runes, source_pin


def symbol_bitsets(tape, alphabet_size):
    bit_arrays = [bytearray((len(tape) + 7) // 8) for _ in range(alphabet_size)]
    for position, symbol in enumerate(tape):
        byte, bit = divmod(position, 8)
        bit_arrays[symbol][byte] |= 1 << bit
    return [int.from_bytes(bits, "little") for bits in bit_arrays]


def equal_at_gaps(bitsets, gaps):
    equal = {}
    for gap in gaps:
        repeated = 0
        for symbol in bitsets:
            repeated |= symbol & (symbol >> gap)
        equal[gap] = repeated
    return equal


def bad_starts(equal, edges):
    result = 0
    for i, j in edges:
        result |= equal[abs(i - j)] >> min(i, j)
    return result


def byte_lanes_equal(tape, gaps):
    packed = int.from_bytes(tape, "little")
    high_bits = int.from_bytes(b"\x80" * len(tape), "little")
    low_bits = int.from_bytes(b"\x01" * len(tape), "little")
    # The high bit prevents a borrow from crossing a byte lane. It clears
    # when subtracting one from a lane whose original low bits were zero.
    space_lanes = high_bits & ~(((packed ^ (SPACE * low_bits)) | high_bits) - low_bits)
    equal = {}
    spaces = {}
    for gap in gaps:
        shift = 8 * gap
        different = packed ^ (packed >> shift)
        equal[gap] = high_bits & ~((different | high_bits) - low_bits)
        spaces[gap] = space_lanes & (space_lanes >> shift)
    return equal, spaces


def bad_byte_lanes(equal, edges):
    result = 0
    for left, right in edges:
        result |= equal[abs(left - right)] >> (8 * min(left, right))
    return result


def adjacent_edges(width, keys, arm):
    order = replay.grid_encode(list(range(width)), keys, arm)
    return list(zip(order, order[1:]))


def verify_tiny():
    checks = 0
    for width in range(1, 6):
        for arm in ("tied", "distinct", "identity"):
            edges = adjacent_edges(width, ("TATA",), arm)
            for length in range(7):
                for tape in product(range(3), repeat=length):
                    bitsets = symbol_bitsets(tape, 3)
                    gaps = {abs(i - j) for i, j in edges}
                    lookup = equal_at_gaps(bitsets, gaps)
                    bad = bad_starts(lookup, edges)
                    byte_lookup, _ = byte_lanes_equal(bytes(tape), gaps)
                    bad_lanes = bad_byte_lanes(byte_lookup, edges)
                    for start in range(length - width + 1):
                        window = tape[start:start + width]
                        encrypted = replay.grid_encode(window, ("TATA",), arm)
                        direct = any(a == b for a, b in zip(encrypted, encrypted[1:]))
                        assert bool(bad & (1 << start)) == direct
                        assert bool(bad_lanes & (128 << (8 * start))) == direct
                        checks += 1
    return checks


def eligible_starts(tape, width):
    word_starts = [i + 1 for i, symbol in enumerate(tape[:-1]) if symbol == SPACE]
    word_starts.insert(0, 0)
    return [start for start in word_starts if start + width <= len(tape)
            and tape[start + width - 1] != SPACE
            and (start + width == len(tape) or tape[start + width] == SPACE)]


def count_exact(runes, indexes, bitsets, byte_lanes, width, edges, physical_edges):
    ordinary, spaces_only, spot_checks = 0, 0, 0
    for tape, starts, (whole, spaces, space_bits), (byte_equal, bytes_space) in zip(
        runes, indexes, bitsets, byte_lanes
    ):
        packed_word_starts = ((space_bits << 1) & ~space_bits) | 1
        packed_word_ends = ((space_bits >> 1) & ~space_bits) | (1 << (len(tape) - 1))
        packed_starts = packed_word_starts & (packed_word_ends >> (width - 1))
        assert bin(packed_starts).count("1") == len(starts)
        packed_passes = packed_starts & ~bad_starts(whole, edges)
        packed_space = packed_starts & ~bad_starts(spaces, edges)
        allowed_lanes = bytearray(len(tape))
        for start in starts:
            allowed_lanes[start] = 128
        eligible_bytes = int.from_bytes(allowed_lanes, "little")
        raw_passes = eligible_bytes & ~bad_byte_lanes(byte_equal, physical_edges)
        raw_spaces = eligible_bytes & ~bad_byte_lanes(bytes_space, physical_edges)
        passed, space_passed = bin(raw_passes).count("1"), bin(raw_spaces).count("1")
        assert passed == bin(packed_passes).count("1")
        assert space_passed == bin(packed_space).count("1")
        for start in sorted(set(starts[:1] + starts[-1:])):
            lane = 128 << (8 * start)
            direct = not any(tape[start + i] == tape[start + j] for i, j in physical_edges)
            space_direct = not any(tape[start + i] == tape[start + j] == SPACE for i, j in physical_edges)
            assert bool(raw_passes & lane) == bool(packed_passes & (1 << start)) == direct
            assert bool(raw_spaces & lane) == bool(packed_space & (1 << start)) == space_direct
            spot_checks += 1
        ordinary += passed
        spaces_only += space_passed
    return ordinary, spaces_only, spot_checks


def paired_candidates(runes, indexes, width, seed):
    rng = Random(seed)
    windows = [(rune, start) for rune, starts in enumerate(indexes) for start in starts]
    assert windows
    pairs = []
    for _ in range(PAIRED_DRAWS):
        rune, start = rng.choice(windows)
        original = runes[rune][start:start + width]
        shuffled = list(original)
        rng.shuffle(shuffled)
        letters = [symbol for symbol in original if symbol != SPACE]
        rng.shuffle(letters)
        letter_tape = iter(letters)
        kept_spaces = [SPACE if symbol == SPACE else next(letter_tape) for symbol in original]
        assert Counter(original) == Counter(shuffled) == Counter(kept_spaces)
        assert all((a == SPACE) == (b == SPACE) for a, b in zip(original, kept_spaces))
        pairs.append(tuple(map(bytes, (original, shuffled, kept_spaces))))
    return pairs


def control_counts(pairs, edges):
    counts = [0, 0, 0]
    for arm, texts in enumerate(zip(*pairs)):
        counts[arm] = sum(not any(tape[i] == tape[j] for i, j in edges) for tape in texts)
    return dict(zip(("matched_excerpt", "all_positions_shuffle", "same_spaces_shuffle"), counts))


def run_language(source, rng):
    runes, input_pin = read_runes(source)
    widths = {size for length in LENGTHS for size in (length, length - 1)}
    edges = {}
    literal = {}
    for width in widths:
        for setting in SETTINGS:
            positions = source_destinations(width, setting)
            order = sorted(range(width), key=positions.__getitem__)
            calculation = list(zip(order, order[1:]))
            physical = adjacent_edges(width, setting.passes, setting.arm)
            assert calculation == physical
            edges[width, setting.label], literal[width, setting.label] = calculation, physical
    gaps = {abs(i - j) for pairs in edges.values() for i, j in pairs}
    bitsets = []
    for tape in runes:
        masks = symbol_bitsets(tape, len(PROSE))
        bitsets.append((equal_at_gaps(masks, gaps), equal_at_gaps((masks[SPACE],), gaps), masks[SPACE]))
    byte_lanes = [byte_lanes_equal(tape, gaps) for tape in runes]
    indexed = {width: [eligible_starts(tape, width) for tape in runes] for width in widths}
    results = []
    for frame, lengths in (("canonical", LENGTHS), ("external_indicator", tuple(n - 1 for n in LENGTHS))):
        for panel, width in zip(PANELS, lengths):
            eligible = indexed[width]
            eligible_count = sum(map(len, eligible))
            seed = rng.getrandbits(64)
            paired = paired_candidates(runes, eligible, width, seed)
            rows = {}
            for setting in SETTINGS:
                coordinates = edges[width, setting.label]
                exact, space_only, spot_checks = count_exact(
                    runes, eligible, bitsets, byte_lanes, width, coordinates, literal[width, setting.label],
                )
                rows[setting.label] = {"no_double_placements": exact, "no_space_double_placements": space_only,
                                       "literal_placement_checks": spot_checks,
                                       **control_counts(paired, coordinates)}
            results.append({"frame": frame, "panel": panel, "length": width, "seed": seed,
                            "eligible_placements": eligible_count, "routes": rows})
    return {"input": input_pin, "runes": len(runes), "normalized_cells": sum(map(len, runes)), "cells": results}


def main():
    signal.alarm(RUN_CAP)
    started_utc, started = utc(), perf_counter()
    rng = Random(MASTER_SEED)
    tiny = verify_tiny()
    languages = {source[0]: run_language(source, rng) for source in SOURCES}
    assert sum(len(row["routes"]) for result in languages.values() for row in result["cells"]) == 324
    receipt = write(RESULT / "no_double_excerpts.json", {
        "start_utc": started_utc, "end_utc": utc(), "wall_seconds": perf_counter() - started,
        "script": pin(Path(__file__)), "command": "python3 -B scripts/work/W261/no_double_excerpts.py",
        "protocol_sha256": protocol_digest(
            "### Follow-up 6 — Can ordinary bounded excerpts satisfy the no-double constraint?",
            "## Follow-up protocols",
        ),
        "manifest": pin(MANIFEST), "master_seed": MASTER_SEED, "draws_per_cell": PAIRED_DRAWS,
        "tiny_window_checks": tiny, "languages": languages,
    })
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
