#!/usr/bin/env python3
"""Use both banks adjacent to the off-bank site in a fixed separator move."""

from itertools import combinations, product
import json
import random
from time import perf_counter

from offbank import DeckOracle, mask_obstruction, replay_graph
from screen import (
    CAPACITY, PLANT_SEED, QUOTES, RESULTS, encode_symbols, key_for_plant, read_eyes, space_positions, utc,
)
from separators import Partition, graph

MODES = tuple(product("AB", repeat=2))


def slot_bits(glyphs, capacity):
    observed = dict.fromkeys(glyphs)
    assert len(observed) <= 2 * capacity + 1
    labels = {glyph: 1 << i for i, glyph in enumerate(observed)}
    return tuple(labels[glyph] for glyph in glyphs)


def exit_edges(glyphs, capacity, destination):
    """List each permitted run with the available initial bank and J labels."""
    n = len(glyphs)
    universe = (1 << (2 * capacity + 1)) - 1
    bits = slot_bits(glyphs, capacity)
    successors = [{} for _ in range(n + 1)]
    for start in range(n + 1):
        banks = [set(), set()]
        if start:
            banks[destination == "B"].add(bits[start - 1])
        for end in range(start, n + 1):
            final = end == n
            glyph = 0 if final else bits[end]
            if glyph not in banks[0] and glyph not in banks[1]:
                a, b = map(sum, banks)
                initial_a = a if len(banks[0]) == capacity else universe & ~(b | glyph)
                initial_b = b if len(banks[1]) == capacity else universe & ~(a | glyph)
                offbank = universe & ~(a | b) if final else glyph
                available = (initial_a, initial_b)
                if (end - start) % 2:
                    available = available[::-1]
                successors[start][end + 1] = (available, offbank)
            if final:
                break
            parity = (end - start) % 2
            if glyph in banks[1 - parity]:
                break
            banks[parity].add(glyph)
            if len(banks[parity]) > capacity:
                break
    return successors


def forward_minimum(edges, incoming):
    terminal = len(edges)
    arrivals = [{} for _ in range(terminal + 1)]
    for stop in edges[0]:
        arrivals[stop][0] = (int(stop != terminal), 1, None)
    for stop in range(1, terminal):
        for start, (cost, ways, _) in arrivals[stop].items():
            available, _ = edges[start][stop]
            incoming_cards = available[incoming == "B"]
            for next_stop, (_, next_j_cards) in edges[stop].items():
                if not incoming_cards & next_j_cards:
                    continue
                next_cost = cost + (next_stop != terminal)
                known = arrivals[next_stop].get(stop)
                if known is None or next_cost < known[0]:
                    arrivals[next_stop][stop] = (next_cost, ways, start)
                elif next_cost == known[0]:
                    arrivals[next_stop][stop] = (known[0], known[1] + ways, known[2])

    ending = arrivals[terminal]
    if not ending:
        return Partition(None, 0)
    start = min(ending, key=lambda node: ending[node][0])
    best_cost = ending[start][0]
    ways = sum(count for cost, count, _ in ending.values() if cost == best_cost)
    partition = []
    stop = terminal
    while start:
        partition.append(start - 1)
        stop, start = start, arrivals[stop][start][2]
    return Partition(tuple(reversed(partition)), ways)


def raw_coloring(glyphs, start, stop, outgoing):
    run = glyphs[start:stop - 1]
    a = set(run[::2])
    b = set(run[1::2])
    if start:
        (a if outgoing == "A" else b).add(glyphs[start - 1])
    return a, b


def raw_bank_and_j(glyphs, start, stop, capacity, incoming, outgoing, universe):
    a, b = raw_coloring(glyphs, start, stop, outgoing)
    if len(glyphs) + 1 == stop:
        j_labels = universe - a - b
    else:
        j_labels = {glyphs[stop - 1]}
    bank_at_start = (incoming == "B") ^ ((stop - start - 1) % 2)
    own, other = (b, a) if bank_at_start else (a, b)
    possible = own if len(own) == capacity else universe - other - j_labels
    return possible, j_labels


def label_universe(glyphs, capacity):
    observed = set(glyphs)
    return observed | {f"unused {i}" for i in range(2 * capacity + 1 - len(observed))}


def backward_minimum(glyphs, capacity, incoming, outgoing):
    earlier = replay_graph(glyphs, capacity, outgoing)
    terminal = len(earlier) - 1
    universe = label_universe(glyphs, capacity)
    suffixes = [{} for _ in earlier]
    by_j_label = [{} for _ in earlier]
    for start in earlier[terminal]:
        suffixes[start][terminal] = (0, 1)
        _, j_labels = raw_bank_and_j(glyphs, start, terminal, capacity, incoming, outgoing, universe)
        by_j_label[start][terminal] = j_labels
    for stop in range(terminal - 1, 0, -1):
        for start in earlier[stop]:
            preimage, j_labels = raw_bank_and_j(glyphs, start, stop, capacity, incoming, outgoing, universe)
            compatible = [
                (cost, ways) for next_stop, (cost, ways) in suffixes[stop].items()
                if not preimage.isdisjoint(by_j_label[stop][next_stop])
            ]
            if compatible:
                best_cost = min(cost for cost, _ in compatible)
                suffixes[start][stop] = (1 + best_cost, sum(ways for cost, ways in compatible if cost == best_cost))
                by_j_label[start][stop] = j_labels
    if not suffixes[0]:
        return None, 0
    best = min(cost for cost, _ in suffixes[0].values())
    return best, sum(ways for cost, ways in suffixes[0].values() if cost == best)


def mask_conflict(glyphs, separators, capacity, incoming, outgoing):
    replay = mask_obstruction(glyphs, separators, capacity, outgoing)
    if replay:
        return replay
    universe = label_universe(glyphs, capacity)
    sentinels = (0, *(position + 1 for position in separators), len(glyphs) + 1)
    runs = [
        raw_bank_and_j(glyphs, start, stop, capacity, incoming, outgoing, universe)
        for start, stop in zip(sentinels, sentinels[1:])
    ]
    for index, (prior, following) in enumerate(zip(runs, runs[1:]), 1):
        preimage, _ = prior
        _, next_j = following
        if preimage.isdisjoint(next_j):
            following_sep = sentinels[index + 1] - 1
            cells = [sentinels[index] - 1]
            if following_sep < len(glyphs):
                cells.append(following_sep)
            return {"kind": "preimage-bank", "cells": cells, "required_bank": incoming, "possible": len(preimage)}
    return None


def checked_modes(glyphs, replay, capacity):
    results = {}
    for outgoing in "AB":
        edges = exit_edges(glyphs, capacity, outgoing)
        simpler = graph(replay, capacity, offbank=True, destination=outgoing)
        simple_edges = {(start, stop) for stop, starts in enumerate(simpler) for start in starts}
        assert simple_edges == {(start, stop) for start, options in enumerate(edges) for stop in options}
        for incoming in "AB":
            result = forward_minimum(edges, incoming)
            assert (result.count, result.ways) == backward_minimum(replay, capacity, incoming, outgoing)
            if result.separators is not None:
                assert mask_conflict(replay, result.separators, capacity, incoming, outgoing) is None
            results[(incoming, outgoing)] = result
    return results


def tiny_replay():
    cases = {}
    for capacity, max_width in ((1, 5), (2, 3)):
        oracle = DeckOracle(capacity, MODES)
        alphabet = range(2 * capacity + 1)
        counts = {"sequences": 0, "partitions_each_mode": 0}
        for width in range(max_width + 1):
            partitions = [mask for count in range(width + 1) for mask in combinations(range(width), count)]
            for glyphs in product(alphabet, repeat=width):
                counts["sequences"] += 1
                counts["partitions_each_mode"] += len(partitions)
                projected = checked_modes(glyphs, glyphs, capacity)
                for mode in MODES:
                    accepted = []
                    for positions in partitions:
                        passes = mask_conflict(glyphs, positions, capacity, *mode) is None
                        assert passes == oracle.survives(glyphs, positions, mode), (mode, glyphs, positions)
                        if passes:
                            accepted.append(len(positions))
                    smallest = min(accepted, default=None)
                    assert projected[mode].count == smallest
                    assert projected[mode].ways == accepted.count(smallest)
        cases[capacity] = counts
    return cases


def labels(modes):
    return {
        "".join(mode): {"minimum": fit.count, "separators": fit.separators, "optimal_masks": fit.ways}
        for mode, fit in modes.items()
    }


def replay_plants(primary):
    rng = random.Random(PLANT_SEED)
    checks = []
    for row in primary["plants"]:
        initial, readers, moves = key_for_plant(rng)
        symbols = [26 if rng.random() < row["rate"] else rng.randrange(26) for _ in range(row["width"])]
        plant, null = tuple(row["plant"]), tuple(row["null"])
        assert encode_symbols(initial, readers, moves, symbols)[0] == plant
        assert tuple(i for i, symbol in enumerate(symbols) if symbol == 26) == tuple(row["separators"])
        push = moves[-1]
        j_site = 2 * CAPACITY
        mode = ("A" if push.index(j_site) < CAPACITY else "B",
                "A" if push[j_site] < CAPACITY else "B")
        assert mode[1] == "B"
        positions = tuple(row["separators"])
        assert mask_conflict(plant, positions, CAPACITY, *mode) is None
        plant_result = checked_modes(plant, plant, CAPACITY)
        null_result = checked_modes(null, null, CAPACITY)
        assert plant_result[mode].count <= len(positions)
        checks.append({
            "actual_mode": "".join(mode), "spaces": len(positions),
            "plant_modes": labels(plant_result), "null_modes": labels(null_result),
            "null_accepts_true_mask_in_some_mode": any(
                mask_conflict(null, positions, CAPACITY, *pair) is None for pair in MODES
            ),
        })
    return checks


def main():
    start, clock = utc(), perf_counter()
    tiny = tiny_replay()
    print("Physical deck oracle:", tiny, flush=True)
    primary = json.loads((RESULTS / "screen.json").read_text(encoding="utf-8"))
    plants = replay_plants(primary)
    bodies, independent, fingerprints = read_eyes()
    assert fingerprints == primary["input_sha256"]
    result = {
        "start_utc": start, "tiny": tiny, "plants": plants, "input_sha256": fingerprints,
        "bodies": {panel: labels(checked_modes(glyphs, independent[panel], CAPACITY))
                   for panel, glyphs in bodies.items()},
        "literals": {
            quote_id: {
                panel: {
                    "".join(mode): mask_conflict(glyphs[:len(quote)], space_positions(quote), CAPACITY, *mode)
                    for mode in MODES
                } for panel, glyphs in independent.items()
            } for quote_id, quote in QUOTES.items()
        },
        "end_utc": utc(), "wall_seconds": round(perf_counter() - clock, 4),
    }
    (RESULTS / "bank_pair.json").write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print("Incoming/outgoing bank replay complete in", result["wall_seconds"], "seconds")


if __name__ == "__main__":
    main()
