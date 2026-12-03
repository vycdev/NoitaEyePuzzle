#!/usr/bin/env python3
"""Screen literal space masks and minimum separator counts in the Eye bodies."""

import argparse
from bisect import bisect_right
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import random
import re
import subprocess
import sys
from time import perf_counter
import unicodedata

from separators import count_masks, direct_check, graph, minimum, odd_returns, stab

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

RESULTS = ROOT / "results/work/W117"
BOOKS = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
QUOTES = {
    "speech": "SANAN VIRKKOI NOIN NIMESI",
    "sowing": "KYLVI MAITA KYLVI SOITA",
    "loon": "KESKIKESÄN KUIKKA LENTELI SUON YLLÄ",
    "eggs": "VESILINTU MUNI KOLME MUNAA",
}
PLANT_SEED = 2026120311701
NULL_SEED = 2026120311702
BOOK_SEED = 2026120311703
CAPACITY = 41


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def space_positions(text):
    return tuple(index for index, character in enumerate(text) if character == " ")


def literal_pairs(glyphs):
    return [
        (left, right)
        for right, glyph in enumerate(glyphs)
        for left in range(1 - right % 2, right, 2)
        if glyphs[left] == glyph
    ]


def misses(intervals, separators):
    return [
        (left, right) for left, right in intervals
        if not any(left <= position <= right for position in separators)
    ]


def bounds(glyphs, replay_glyphs=None):
    if replay_glyphs is None:
        replay_glyphs = glyphs
    assert tuple(glyphs) == tuple(replay_glyphs)
    intervals = odd_returns(glyphs)
    assert intervals == literal_pairs(replay_glyphs)
    hits, forced = stab(intervals)
    assert all(replay_glyphs[left] == replay_glyphs[right] and (right - left) % 2
               for left, right in forced)
    assert all(prior[1] < next_interval[0] for prior, next_interval in zip(forced, forced[1:]))
    assert not misses(intervals, hits)
    assert direct_check(replay_glyphs, hits)

    unrestricted = minimum(graph(glyphs))
    limited = minimum(graph(glyphs, CAPACITY))
    assert len(unrestricted.separators) == len(hits) == len(forced)
    assert direct_check(replay_glyphs, unrestricted.separators)
    assert len(limited.separators) >= len(hits)
    assert direct_check(replay_glyphs, limited.separators, CAPACITY)
    return {
        "width": len(glyphs),
        "odd_return_intervals": [[left, right, glyphs[left]] for left, right in intervals],
        "greedy_separators": hits,
        "greedy_forced": [[left, right, glyphs[left]] for left, right in forced],
        "parity_dp_separators": unrestricted.separators,
        "parity_optimal_masks": unrestricted.ways,
        "capacity_dp_separators": limited.separators,
        "capacity_optimal_masks": limited.ways,
    }


def read_eyes():
    json_path = ROOT / "data/derived/messages.json"
    csv_path = ROOT / "data/derived/trigrams.csv"
    packets = json.loads(json_path.read_text(encoding="utf-8"))["messages"]
    assert set(packets) == set(NAMES)
    csv_rows = {name: [] for name in NAMES}
    with csv_path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            name, digits = row["message"], row["digits_base5"]
            value = int(digits, 5)
            assert len(digits) == 3 and value == int(row["value"])
            assert int(row["index"]) == len(csv_rows[name])
            csv_rows[name].append((int(row["row_pair"]), row["type"], digits, value))
    primary, replay = {}, {}
    for label, name in zip(PANELS, NAMES):
        packet = packets[name]
        rebuilt = triangles(packet["rows"])
        assert rebuilt == packet["trigrams"]
        assert [item["value"] for item in rebuilt] == packet["values"]
        assert [(item["row_pair"], item["type"], "".join(map(str, item["digits"])), item["value"])
                for item in rebuilt] == csv_rows[name]
        primary[label] = tuple(item["value"] for item in rebuilt[1:])
        replay[label] = tuple(row[3] for row in csv_rows[name][1:])
    assert sum(map(len, primary.values())) == 1027
    return primary, replay, {"messages.json": digest(json_path), "trigrams.csv": digest(csv_path)}


def read_book(path, edition):
    lines = [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines()]
    if edition == "EN":
        head = lines.index("RUNE I.")
        end = lines.index("THE END", head)
        heading = re.compile(r"RUNE [IVXLCDM]+\.")
    else:
        head = lines.index("Ensimmäinen runo")
        end = next(i for i in range(head, len(lines)) if lines[i].startswith("*** END OF"))
        heading = re.compile(r"[A-ZÄÖ][a-zäö]+ runo")
    starts = [i for i in range(head, end) if heading.fullmatch(lines[i])]
    assert starts[0] == head and len(starts) == 50, (edition, starts)
    books = []
    for start, stop in zip(starts, starts[1:] + [end]):
        words = [line for line in lines[start + 1:stop] if line]
        if edition == "EN":
            words = words[1:]
        text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", " ".join(words)).upper())
        text = "".join(
            char if char.isalpha() else " "
            for i, char in enumerate(text)
            if not (char in "-‐‑'’" and 0 < i < len(text) - 1
                    and text[i - 1].isalpha() and text[i + 1].isalpha())
        )
        books.append(" ".join(text.split()))
    assert all(book and book[0].isalpha() and book[-1].isalpha() for book in books)
    return books


def window_populations(books, width):
    cumulative = [0]
    for book in books:
        cumulative.append(cumulative[-1] + max(len(book) - width + 1, 0))
    return cumulative


def sample_books(bodies):
    rng = random.Random(BOOK_SEED)
    result = {}
    for edition, path in BOOKS.items():
        books = read_book(path, edition)
        result[edition] = {"sha256": digest(path), "normalized_tokens": list(map(len, books)), "panels": {}}
        prefixes = [[0] + list(space_prefix(book)) for book in books]
        for label, glyphs in bodies.items():
            width = len(glyphs)
            population = window_populations(books, width)
            draws = []
            for _ in range(32):
                position = rng.randrange(population[-1])
                runo = bisect_right(population, position) - 1
                start = position - population[runo]
                window = books[runo][start:start + width]
                count = window.count(" ")
                assert len(window) == width
                assert count == prefixes[runo][start + width] - prefixes[runo][start]
                draws.append([runo + 1, start, count])
            result[edition]["panels"][label] = {"population": population[-1], "draws": draws}
    return result


def space_prefix(text):
    total = 0
    for char in text:
        total += char == " "
        yield total


def literal_mask_screen(bodies, replay):
    rows = []
    for key, quote in QUOTES.items():
        width, literal = len(quote), space_positions(quote)
        assert (width + 1) // 2 <= CAPACITY
        for label, glyphs in bodies.items():
            prefix = glyphs[:width]
            assert len(prefix) == width
            independent = replay[label][:width]
            intervals = odd_returns(prefix)
            assert intervals == literal_pairs(independent)
            missed = misses(intervals, literal)
            assert (not missed) == direct_check(independent, literal, CAPACITY)
            masks = [(1 << (right + 1)) - (1 << left) for left, right in intervals]
            passing = 0
            denominator = comb(width, len(literal))
            for positions in combinations(range(width), len(literal)):
                bits = sum(1 << position for position in positions)
                passing += all(bits & interval for interval in masks)
            assert passing == count_masks(graph(independent, CAPACITY), len(literal))
            rows.append({
                "quote": key,
                "panel": label,
                "width": width,
                "spaces": literal,
                "missed": [[left, right, independent[left]] for left, right in missed],
                "passed": not missed,
                "passing_equal_count_masks": passing,
                "equal_count_masks": denominator,
            })
    return rows


def tiny_partitions():
    sequences = 0
    partitions = 0
    for alphabet, width_cap in ((range(2), 7), (range(3), 5)):
        for width in range(width_cap + 1):
            masks = [list(combinations(range(width), count)) for count in range(width + 1)]
            partitions += len(alphabet) ** width * 2 ** width
            for glyphs in product(alphabet, repeat=width):
                sequences += 1
                intervals = literal_pairs(glyphs)
                greedy, forcing = stab(odd_returns(glyphs))
                assert odd_returns(glyphs) == intervals
                for capacity in (None, 1, 2):
                    predecessors = graph(glyphs, capacity)
                    histogram = [0] * (width + 1)
                    for count, options in enumerate(masks):
                        for positions in options:
                            legal = direct_check(glyphs, positions, capacity)
                            histogram[count] += legal
                            if capacity is None:
                                assert legal == (not misses(intervals, positions))
                    assert [count_masks(predecessors, k) for k in range(width + 1)] == histogram
                    first = next(k for k, frequency in enumerate(histogram) if frequency)
                    fit = minimum(predecessors)
                    assert len(fit.separators) == first
                    assert fit.ways == histogram[first]
                    assert direct_check(glyphs, fit.separators, capacity)
                    if capacity is None:
                        assert len(greedy) == len(forcing) == first

    endpoint = (0, 1, 2, 0)
    assert direct_check(endpoint, (0,), CAPACITY)
    assert direct_check(endpoint, (3,), CAPACITY)
    assert not direct_check(endpoint, (), CAPACITY)
    assert len(minimum(graph(tuple(range(82)), CAPACITY)).separators) == 0
    distinct = bounds(tuple(range(83)))
    assert not distinct["greedy_separators"]
    assert len(distinct["capacity_dp_separators"]) == 1
    assert distinct["capacity_optimal_masks"] == 83
    assert bounds((0, 1, 0, 1))["capacity_dp_separators"] == ()
    return {"sequences": sequences, "partitions_each_capacity_arm": partitions, "capacity_arms": 3,
            "explicit_cases": 4}


def key_for_plant(rng):
    a = tuple(range(CAPACITY))
    b = tuple(range(CAPACITY, 2 * CAPACITY))
    special = 2 * CAPACITY
    all_sites = tuple(range(special + 1))
    readers = list(rng.sample(a, 26)) + [special]
    moves = [rng.sample(b, len(b)) + rng.sample(a, len(a)) + [special] for _ in range(26)]
    separator = rng.sample(all_sites, len(all_sites))
    while separator[special] not in b:
        separator = rng.sample(all_sites, len(all_sites))
    moves.append(separator)
    return rng.sample(all_sites, len(all_sites)), readers, moves


def encode_symbols(initial, readers, moves, symbols):
    deck = list(initial)
    output = []
    for symbol in symbols:
        output.append(deck[readers[symbol]])
        updated = [None] * len(deck)
        for card, destination in zip(deck, moves[symbol]):
            updated[destination] = card
        deck = updated
    return tuple(output), deck


def decode_symbols(initial, readers, moves, output):
    deck = list(initial)
    by_reader = {position: symbol for symbol, position in enumerate(readers)}
    pulls = [[move.index(site) for site in range(len(deck))] for move in moves]
    symbols = []
    for glyph in output:
        symbol = by_reader[deck.index(glyph)]
        symbols.append(symbol)
        deck = [deck[origin] for origin in pulls[symbol]]
    return symbols, deck


def no_double(glyphs):
    return all(a != b for a, b in zip(glyphs, glyphs[1:]))


def plant_controls():
    rng = random.Random(PLANT_SEED)
    null_rng = random.Random(NULL_SEED)
    rows = []
    for rate in (0, 0.04, 0.16):
        for width in (96, 110, 128, 96):
            initial, readers, moves = key_for_plant(rng)
            symbols = [26 if rng.random() < rate else rng.randrange(26) for _ in range(width)]
            mask = tuple(i for i, symbol in enumerate(symbols) if symbol == 26)
            output, terminal = encode_symbols(initial, readers, moves, symbols)
            decoded, terminal_replay = decode_symbols(initial, readers, moves, output)
            assert decoded == symbols and terminal_replay == terminal and no_double(output)
            assert not misses(odd_returns(output), mask) and direct_check(output, mask, CAPACITY)
            planted = bounds(output)
            assert len(planted["capacity_dp_separators"]) <= len(mask)
            if not rate:
                assert not planted["capacity_dp_separators"]
            permuted = list(output)
            for attempts in range(1, 10_001):
                null_rng.shuffle(permuted)
                if no_double(permuted):
                    break
            else:
                raise TimeoutError("matched null proposal cap")
            assert Counter(permuted) == Counter(output)
            control = bounds(permuted)
            rows.append({
                "rate": rate, "width": width, "plant": output, "null": permuted,
                "separators": mask, "null_proposals": attempts,
                "plant_minimum": len(planted["capacity_dp_separators"]),
                "null_minimum": len(control["capacity_dp_separators"]),
                "null_passed_plant_mask": direct_check(permuted, mask, CAPACITY),
            })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls", action="store_true", help="run correctness controls without Eye access")
    args = parser.parse_args()
    start, clock = utc(), perf_counter()
    tiny = tiny_partitions()
    plants = plant_controls()
    result = {"start_utc": start, "tiny": tiny, "plants": plants}
    print("Validated tiny cases:", tiny, flush=True)
    print("Matched plants: width, true separators, plant minimum, null minimum, null mask fit", flush=True)
    for row in plants:
        print(row["width"], len(row["separators"]), row["plant_minimum"], row["null_minimum"],
              row["null_passed_plant_mask"], flush=True)
    if args.controls:
        print("Control wall seconds:", round(perf_counter() - clock, 3))
        return
    bodies, replay, fingerprints = read_eyes()
    result["input_sha256"] = fingerprints
    result["bodies"] = {label: bounds(glyphs, replay[label]) for label, glyphs in bodies.items()}
    result["literals"] = literal_mask_screen(bodies, replay)
    result["books"] = sample_books(bodies)
    result["end_utc"] = utc()
    result["wall_seconds"] = round(perf_counter() - clock, 4)
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / "screen.json"
    path.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print("Saved", path.relative_to(ROOT), "in", result["wall_seconds"], "seconds")


if __name__ == "__main__":
    main()
