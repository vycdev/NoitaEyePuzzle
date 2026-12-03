#!/usr/bin/env python3
"""Census all fixed incoming/outgoing bank combinations on the book masks."""

from bisect import bisect_left
from itertools import product
import json
from time import perf_counter

from bank_pair import MODES, label_universe, mask_conflict, raw_bank_and_j
from book_masks import all_equal_pairs, has_bit, sieve, space_bits
from offbank import obstruction
from screen import BOOKS, CAPACITY, RESULTS, digest, read_book, read_eyes, space_positions, utc


def space_regions(spaces, width):
    """Track nonempty and singly occupied runs by the parity of that space."""
    nonempty = [0]
    unique = ([0], [0])
    for offset in range(width):
        next_space = spaces >> offset
        fresh = next_space & ~nonempty[-1]
        for parity in range(2):
            held = unique[parity][-1] & ~next_space
            unique[parity].append(held | fresh if offset % 2 == parity else held)
        nonempty.append(nonempty[-1] | next_space)
    return nonempty, unique


def sieve_modes(text, width, equal_pairs, arbitrary):
    if not arbitrary:
        return (b"",) * len(MODES)
    size = len(arbitrary)
    admitted = [int.from_bytes(arbitrary, "little")] * len(MODES)
    spaces = space_bits(text)
    covered, unique = space_regions(spaces, width)
    for left, right in equal_pairs:
        between = right - left - 1
        left_is_space = spaces >> left
        right_is_space = spaces >> right
        no_space_inside = ~(covered[between] >> (left + 1))
        after_separator = left_is_space & no_space_inside
        wrong_unique = tuple(mask[between] >> (left + 1) for mask in unique)
        for i, (preimage, destination) in enumerate(MODES):
            incoming, outgoing = (preimage == "B"), (destination == "B")
            invalid_outgoing = after_separator
            if outgoing == between % 2:
                invalid_outgoing &= right_is_space
            invalid_incoming = right_is_space & (
                ((~left_is_space) & wrong_unique[incoming])
                | (left_is_space & wrong_unique[1 ^ incoming ^ outgoing])
            )
            admitted[i] &= ~(invalid_outgoing | invalid_incoming)
        if not any(admitted):
            break
    return tuple(bits.to_bytes(size, "little") for bits in admitted)


def triple_table(glyphs, max_run, capacity):
    """Independent literal-run check, compressed to allowed triples of nodes."""
    terminal = len(glyphs) + 1
    mode_bits = {}
    universe = label_universe(glyphs, capacity)
    for index, (incoming, outgoing) in enumerate(MODES):
        fragment = [{} for _ in range(terminal + 1)]
        for stop in range(1, terminal + 1):
            for start in range(max(0, stop - max_run - 1), stop):
                if obstruction(glyphs, start, stop - 1, capacity, outgoing) is None:
                    fragment[start][stop] = raw_bank_and_j(
                        glyphs, start, stop, capacity, incoming, outgoing, universe
                    )
        for left, after_left in enumerate(fragment):
            for middle, (preimage, _) in after_left.items():
                for right, (_, next_j) in fragment[middle].items():
                    if not preimage.isdisjoint(next_j):
                        key = (left, middle, right)
                        mode_bits[key] = mode_bits.get(key, 0) | (1 << index)
    return mode_bits


def replay_modes(separators, width, triples):
    nodes = (0, *(position + 1 for position in separators), width + 1)
    alive = (1 << len(MODES)) - 1
    for consecutive in zip(nodes, nodes[1:], nodes[2:]):
        alive &= triples.get(consecutive, 0)
        if not alive:
            break
    return alive


def validate_small():
    cases = 0
    for width in range(1, 6):
        for glyphs in product(range(2), repeat=width):
            equal = all_equal_pairs(glyphs)
            odd = [(l, r) for l, r in equal if (r - l) % 2]
            triples = triple_table(glyphs, width, 6)
            for letters in product("x ", repeat=7):
                text = "".join(letters)
                _, arbitrary = sieve(text, width, odd, equal)
                projected = sieve_modes(text, width, equal, arbitrary)
                for start in range(len(text) - width + 1):
                    mask = space_positions(text[start:start + width])
                    reconstructed = 0
                    for i, mode in enumerate(MODES):
                        legal = mask_conflict(glyphs, mask, 6, *mode) is None
                        assert legal == has_bit(projected[i], start)
                        reconstructed |= legal << i
                    if has_bit(arbitrary, start):
                        assert reconstructed == replay_modes(mask, width, triples)
                    else:
                        assert reconstructed == 0
                    cases += 1
    return cases


def census(books, glyphs, replay, max_run):
    width = len(glyphs)
    assert width > max_run and 2 * max_run + 2 < 2 * CAPACITY + 1
    assert (max_run + 1) // 2 + 2 <= CAPACITY
    pairs = all_equal_pairs(glyphs)
    intervals = [(l, r) for l, r in pairs if (r - l) % 2]
    triples = triple_table(replay, max_run, CAPACITY)
    passed = [0] * len(MODES)
    seen_arbitrary, union, population = 0, 0, 0
    witnesses = {}
    for runo, text in enumerate(books, 1):
        starts = len(text) - width + 1
        if starts <= 0:
            continue
        population += starts
        _, arbit = sieve(text, width, intervals, pairs)
        settings = sieve_modes(text, width, pairs, arbit)
        spaces = space_positions(text)
        for position in range(starts):
            if not has_bit(arbit, position):
                continue
            seen_arbitrary += 1
            lo = bisect_left(spaces, position)
            hi = bisect_left(spaces, position + width, lo)
            mask = tuple(cell - position for cell in spaces[lo:hi])
            actual = sum(has_bit(bits, position) << i for i, bits in enumerate(settings))
            replayed = replay_modes(mask, width, triples)
            assert actual == replayed, (runo, position, mask, actual, replayed)
            if actual:
                union += 1
                for i, mode in enumerate(MODES):
                    if actual & (1 << i):
                        passed[i] += 1
                        label = "".join(mode)
                        if label not in witnesses:
                            assert mask_conflict(replay, mask, CAPACITY, *mode) is None
                            witnesses[label] = {"runo": runo, "start": position, "mask": mask}
    return {
        "width": width, "windows": population, "offbank_arbitrary": seen_arbitrary,
        "fixed_pair_union": union, "fixed_pair_counts": dict(zip(map("".join, MODES), passed)),
        "witnesses": witnesses,
    }


def main():
    start, clock = utc(), perf_counter()
    tiny = validate_small()
    primary = json.loads((RESULTS / "screen.json").read_text(encoding="utf-8"))
    prior = json.loads((RESULTS / "book_masks.json").read_text(encoding="utf-8"))
    bodies, independent, fingerprints = read_eyes()
    assert fingerprints == primary["input_sha256"]
    result = {"start_utc": start, "tiny_windows": tiny, "editions": {}}
    for edition, path in BOOKS.items():
        books = read_book(path, edition)
        assert digest(path) == primary["books"][edition]["sha256"]
        known = prior["editions"][edition]
        max_run = max(len(word) for text in books for word in text.split(" "))
        assert max_run == known["longest_ordinary_run"]
        rows = {}
        for panel, glyphs in bodies.items():
            row = census(books, glyphs, independent[panel], max_run)
            assert row["windows"] == known["panels"][panel]["windows"]
            assert row["offbank_arbitrary"] == known["panels"][panel]["offbank_passes"]
            rows[panel] = row
            print(edition, panel, row["fixed_pair_union"], row["fixed_pair_counts"], flush=True)
        result["editions"][edition] = rows
    result["end_utc"] = utc()
    result["wall_seconds"] = round(perf_counter() - clock, 4)
    (RESULTS / "book_bank_pairs.json").write_text(json.dumps(result, separators=(",", ":")) + "\n",
                                                  encoding="utf-8")
    print("Census complete with full replay in", result["wall_seconds"], "seconds")


if __name__ == "__main__":
    main()
