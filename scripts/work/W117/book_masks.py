#!/usr/bin/env python3
"""Census exact Kalevala spacing masks under the two-bank constraints."""

from collections import Counter
from itertools import accumulate, product
import json
from math import comb
from time import perf_counter

from offbank import mask_obstruction
from screen import BOOKS, CAPACITY, RESULTS, digest, read_book, read_eyes, space_positions, utc
from separators import direct_check, graph, odd_returns


def all_equal_pairs(glyphs):
    pairs = [(i, j) for j, glyph in enumerate(glyphs) for i in range(j) if glyphs[i] == glyph]
    return sorted(pairs, key=lambda pair: pair[1] - pair[0])


def space_bits(text):
    raw = bytearray((len(text) + 7) // 8)
    for position in space_positions(text):
        raw[position // 8] |= 1 << (position % 8)
    return int.from_bytes(raw, "little")


def sieve(text, width, intervals, equal_pairs):
    """Bit s represents the normalized book window starting at token s."""
    starts = max(len(text) - width + 1, 0)
    if not starts:
        return b"", b""
    spaces = space_bits(text)
    covered = [0]
    for length in range(width):
        covered.append(covered[-1] | (spaces >> length))

    parity = (1 << starts) - 1
    for left, right in intervals:
        parity &= covered[right - left + 1] >> left
    offbank = parity
    for left, right in equal_pairs:
        unhit_through_prior = ~(covered[right - left] >> left)
        offbank &= ~((spaces >> right) & unhit_through_prior)
    size = (starts + 7) // 8
    return parity.to_bytes(size, "little"), offbank.to_bytes(size, "little")


def next_space_table(text):
    next_positions = [len(text)] * (len(text) + 1)
    for position in reversed(range(len(text))):
        next_positions[position] = position if text[position] == " " else next_positions[position + 1]
    return next_positions


def has_bit(packed, i):
    return bool(packed[i // 8] & (1 << (i % 8)))


def restrict_endpoints(predecessors, leading, trailing):
    last_real_node = len(predecessors) - 2
    require, forbid = set(), set()
    for node, present in ((1, leading), (last_real_node, trailing)):
        (require if present else forbid).add(node)
    return [
        [
            p for p in candidates
            if p not in forbid and not any(p < r < node for r in require)
        ] if node not in forbid else []
        for node, candidates in enumerate(predecessors)
    ]


def cardinality_histogram(predecessors, max_spaces):
    ways = [[1] + [0] * max_spaces]
    for parents in predecessors[1:-1]:
        total = [0] * (max_spaces + 1)
        for parent in parents:
            for count, ways_here in enumerate(ways[parent][:-1], 1):
                total[count] += ways_here
        ways.append(total)
    return [sum(ways[parent][k] for parent in predecessors[-1]) for k in range(max_spaces + 1)]


def tiny_controls():
    windows, matched_masks = 0, 0
    for width in range(2, 6):
        for glyphs in product(range(2), repeat=width):
            eq = all_equal_pairs(glyphs)
            intervals = odd_returns(glyphs)
            brute_counts = {offbank: Counter() for offbank in (False, True)}
            for mask in product((False, True), repeat=width):
                positions = tuple(i for i, sep in enumerate(mask) if sep)
                for offbank in brute_counts:
                    accepted = direct_check(glyphs, positions, CAPACITY, offbank=offbank)
                    brute_counts[offbank][sum(mask), mask[0], mask[-1]] += accepted
                matched_masks += 1
            for offbank, counts in brute_counts.items():
                predecessors = graph(glyphs, CAPACITY, offbank=offbank)
                for leading, trailing in product((False, True), repeat=2):
                    restricted = restrict_endpoints(predecessors, leading, trailing)
                    computed = cardinality_histogram(restricted, width)
                    assert computed == [counts[k, leading, trailing] for k in range(width + 1)]
            for chars in product("x ", repeat=7):
                text = "".join(chars)
                results = sieve(text, width, intervals, eq)
                for i in range(len(text) - width + 1):
                    positions = space_positions(text[i:i + width])
                    for offbank in (False, True):
                        assert has_bit(results[offbank], i) == direct_check(
                            glyphs, positions, CAPACITY, offbank=offbank
                        )
                    windows += 1
    return {"tiny_windows": windows, "tiny_masks": matched_masks}


def score_runo(text, glyphs, interval_bits, interval_replay, equal_pairs):
    width = len(glyphs)
    hit_bits, offbank_bits = sieve(text, width, interval_bits, equal_pairs)
    next_space = next_space_table(text)
    spaces = tuple(char == " " for char in text)
    prefix = tuple(accumulate(spaces, initial=0))
    strata = Counter()
    parity_passes = Counter()
    offbank_passes = Counter()
    examples = {}
    for start in range(len(text) - width + 1):
        end = start + width
        parity = has_bit(hit_bits, start)
        offbank = has_bit(offbank_bits, start)
        direct_parity = all(next_space[start + left] <= start + right
                            for left, right in interval_replay)
        assert parity == direct_parity
        direct_offbank = direct_parity and all(
            not spaces[start + right] or next_space[start + left] != start + right
            for left, right in equal_pairs
        )
        assert offbank == direct_offbank
        stratum = prefix[end] - prefix[start], spaces[start], spaces[end - 1]
        strata[stratum] += 1
        if parity:
            parity_passes[stratum] += 1
        if offbank:
            offbank_passes[stratum] += 1
        for mode, passed in (("parity", parity), ("offbank", offbank)):
            key = mode, passed
            if key not in examples:
                positions = space_positions(text[start:end])
                if mode == "offbank":
                    witness = mask_obstruction(glyphs, positions, CAPACITY, None)
                else:
                    witness = next((
                        {"kind": "odd-return", "cells": [left, right], "glyph": glyphs[left]}
                        for left, right in interval_replay
                        if all(not left <= sep <= right for sep in positions)
                    ), None)
                assert (witness is None) == passed
                examples[key] = {"start": start, "separator_positions": positions, "obstruction": witness}
    return strata, parity_passes, offbank_passes, examples


def matrix(books, glyphs, independent, samples, lower_bound):
    width = len(glyphs)
    intervals = odd_returns(glyphs)
    equal_pairs = all_equal_pairs(independent)
    replay_intervals = [(l, r) for l, r in equal_pairs if (r - l) % 2]
    assert set(intervals) == set(replay_intervals)
    all_starts, parity_starts, offbank_starts = Counter(), Counter(), Counter()
    first = {}
    for runo, text in enumerate(books, 1):
        strata, parity, offbank, examples = score_runo(
            text, independent, intervals, replay_intervals, equal_pairs
        )
        all_starts.update(strata)
        parity_starts.update(parity)
        offbank_starts.update(offbank)
        for (mode, passed), example in examples.items():
            first.setdefault(f"{mode}_{'pass' if passed else 'fail'}", {"runo": runo, **example})

    sampled = [0, 0]
    for runo, start, count in samples:
        text = books[runo - 1][start:start + width]
        positions = space_positions(text)
        assert len(text) == width and len(positions) == count
        for offbank in (False, True):
            sampled[offbank] += direct_check(independent, positions, CAPACITY, offbank=offbank)

    stats = []
    max_spaces = max(k for k, _, _ in all_starts)
    parity_graph = graph(glyphs, CAPACITY)
    offbank_graph = graph(glyphs, CAPACITY, offbank=True)
    for lead, tail in product((False, True), repeat=2):
        matched_parity = cardinality_histogram(restrict_endpoints(parity_graph, lead, tail), max_spaces)
        matched_offbank = cardinality_histogram(restrict_endpoints(offbank_graph, lead, tail), max_spaces)
        for k in range(max_spaces + 1):
            key = (k, lead, tail)
            if all_starts[key]:
                stats.append({
                    "separators": k, "leading_space": lead, "trailing_space": tail,
                    "windows": all_starts[key], "parity": parity_starts[key], "offbank": offbank_starts[key],
                    "uniform_masks": comb(width - 2, k - int(lead) - int(tail)),
                    "uniform_parity": matched_parity[k], "uniform_offbank": matched_offbank[k],
                })
    size = sum(all_starts.values())
    return {
        "width": width, "windows": size, "count_can_pass": sum(c for (k, _, _), c in all_starts.items()
                                                            if k >= lower_bound),
        "parity_passes": sum(parity_starts.values()), "offbank_passes": sum(offbank_starts.values()),
        "uniform_expected_parity": sum(s["windows"] * s["uniform_parity"] / s["uniform_masks"] for s in stats),
        "uniform_expected_offbank": sum(s["windows"] * s["uniform_offbank"] / s["uniform_masks"] for s in stats),
        "sampled_parity_offbank": sampled, "strata": stats, "examples": first,
    }


def main():
    start, clock = utc(), perf_counter()
    controls = tiny_controls()
    primary = json.loads((RESULTS / "screen.json").read_text(encoding="utf-8"))
    bodies, independent, fingerprints = read_eyes()
    assert fingerprints == primary["input_sha256"]
    result = {"start_utc": start, "tiny": controls, "editions": {}}
    for edition, path in BOOKS.items():
        book = read_book(path, edition)
        assert digest(path) == primary["books"][edition]["sha256"]
        longest = max(len(word) for text in book for word in text.split(" "))
        assert (longest + 1) // 2 <= CAPACITY
        edition_rows = {"longest_ordinary_run": longest, "panels": {}}
        for panel, glyphs in bodies.items():
            samples = primary["books"][edition]["panels"][panel]["draws"]
            primary_bound = len(primary["bodies"][panel]["capacity_dp_separators"])
            row = matrix(book, glyphs, independent[panel], samples, primary_bound)
            assert row["windows"] == primary["books"][edition]["panels"][panel]["population"]
            edition_rows["panels"][panel] = row
            print(edition, panel, row["windows"], row["parity_passes"], row["offbank_passes"], flush=True)
        result["editions"][edition] = edition_rows
    result["end_utc"] = utc()
    result["wall_seconds"] = round(perf_counter() - clock, 4)
    path = RESULTS / "book_masks.json"
    path.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print("Census complete with full replay in", result["wall_seconds"], "seconds")


if __name__ == "__main__":
    main()
