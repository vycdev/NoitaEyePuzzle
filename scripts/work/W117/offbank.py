#!/usr/bin/env python3
"""Check the special-site reader and the fixed destination bank of its card."""

from itertools import combinations, permutations, product
import json
from time import perf_counter

from screen import CAPACITY, QUOTES, RESULTS, read_eyes, space_positions, utc
from separators import count_masks, graph, minimum

MODES = (None, "A", "B", "J")


def mode_label(mode):
    return mode if mode is not None else "arbitrary"


def obstruction(glyphs, start, end, capacity, mode):
    """Literal raw-cell replay for one run and its optional adjacent separators."""
    run = glyphs[start:end]
    evens, odds = set(run[::2]), set(run[1::2])
    ordinary = evens | odds
    if evens & odds:
        for left, glyph in enumerate(run):
            if glyph in (evens if left % 2 else odds):
                right = next(i for i in range(left + 1, len(run), 2) if run[i] == glyph)
                return {"kind": "odd-return", "cells": [start + left, start + right], "glyph": glyph}
    terminal = glyphs[end] if end < len(glyphs) else None
    if terminal in ordinary:
        return {"kind": "entry-to-J", "cells": [start + run.index(terminal), end], "glyph": terminal}
    if start and mode:
        previous = glyphs[start - 1]
        if mode == "J":
            if previous in ordinary:
                return {"kind": "J-remains-off-bank", "cells": [start - 1, start + run.index(previous)],
                        "glyph": previous}
            if terminal is not None and terminal != previous:
                return {"kind": "J-must-repeat", "cells": [start - 1, end],
                        "glyphs": [previous, terminal]}
        else:
            opposite = odds if mode == "A" else evens
            if previous in opposite:
                opposite_parity = 1 if mode == "A" else 0
                position = next(i for i in range(opposite_parity, len(run), 2) if run[i] == previous)
                return {"kind": "wrong-destination-bank", "cells": [start - 1, start + position],
                        "glyph": previous}
            if terminal == previous:
                return {"kind": "J-must-change", "cells": [start - 1, end], "glyph": previous}
            intended = evens if mode == "A" else odds
            intended.add(previous)
    if max(len(evens), len(odds)) > capacity:
        return {"kind": "capacity", "run": [start, end], "support_sizes": [len(evens), len(odds)]}
    return None


def mask_obstruction(glyphs, positions, capacity, mode):
    start = 0
    for end in (*positions, len(glyphs)):
        conflict = obstruction(glyphs, start, end, capacity, mode)
        if conflict:
            return conflict
        start = end + 1
    return None


def replay_graph(glyphs, capacity, mode):
    return [[]] + [
        [start for start in range(end + 1) if obstruction(glyphs, start, end, capacity, mode) is None]
        for end in range(len(glyphs) + 1)
    ]


def paired_graph(glyphs, independent, capacity, mode):
    actual = graph(glyphs, capacity, offbank=True, destination=mode)
    assert actual == replay_graph(independent, capacity, mode)
    return actual


class DeckOracle:
    """Use complete finite deck states and legal pull permutations."""

    def __init__(self, capacity, extra_modes=()):
        sites = tuple(range(2 * capacity + 1))
        special = sites[-1]
        decks = list(permutations(sites))
        deck_ids = {deck: i for i, deck in enumerate(decks)}
        self.initial = (1 << len(decks)) - 1
        pulls = {"letter": []}
        pulls.update({mode: [] for mode in MODES})
        pulls.update({mode: [] for mode in extra_modes})
        for pull in decks:
            outgoing = pull.index(special)
            if outgoing == special:
                mode = "J"
                if all(site >= capacity for site in pull[:capacity]):
                    pulls["letter"].append(pull)
            else:
                mode = "A" if outgoing < capacity else "B"
            pulls[mode].append(pull)
            pulls[None].append(pull)
            if mode != "J":
                incoming = "A" if pull[special] < capacity else "B"
                pair = (incoming, mode)
                if pair in pulls:
                    pulls[pair].append(pull)

        self.move = {}
        self.read = {}
        for key, options in pulls.items():
            reader = 0 if key == "letter" else special
            self.read[key] = [0] * len(sites)
            self.move[key] = []
            for deck_id, deck in enumerate(decks):
                self.read[key][deck[reader]] |= 1 << deck_id
                reachable = 0
                for pull in options:
                    after = tuple(deck[origin] for origin in pull)
                    reachable |= 1 << deck_ids[after]
                self.move[key].append(reachable)

    def survives(self, glyphs, positions, mode):
        possible = self.initial
        for i, glyph in enumerate(glyphs):
            key = mode if i in positions else "letter"
            matching = possible & self.read[key][glyph]
            possible = 0
            while matching:
                bit = matching & -matching
                matching -= bit
                possible |= self.move[key][bit.bit_length() - 1]
            if not possible:
                return False
        return True


def tiny_replay():
    cases = {}
    for capacity, max_width in ((1, 5), (2, 3)):
        oracle = DeckOracle(capacity)
        alphabet = range(2 * capacity + 1)
        sequences, partitions = 0, 0
        for width in range(max_width + 1):
            masks = [list(combinations(range(width), k)) for k in range(width + 1)]
            for glyphs in product(alphabet, repeat=width):
                sequences += 1
                partitions += 2 ** width
                for mode in MODES:
                    predecessors = paired_graph(glyphs, glyphs, capacity, mode)
                    histogram = [0] * (width + 1)
                    for count, options in enumerate(masks):
                        for positions in options:
                            legal = mask_obstruction(glyphs, positions, capacity, mode) is None
                            assert legal == oracle.survives(glyphs, positions, mode), (mode, glyphs, positions)
                            histogram[count] += legal
                    assert [count_masks(predecessors, k) for k in range(width + 1)] == histogram
                    fit = minimum(predecessors)
                    first = next((i for i, count in enumerate(histogram) if count), None)
                    assert fit.count == first
                    assert fit.ways == (histogram[first] if first is not None else 0)
        cases[capacity] = {"sequences": sequences, "partitions_each_mode": partitions}
    return cases


def replay_plants(primary):
    outcomes = []
    for row in primary["plants"]:
        positions = tuple(row["separators"])
        plant, null = tuple(row["plant"]), tuple(row["null"])
        outcome = {}
        for mode in MODES:
            plant_fit = minimum(paired_graph(plant, plant, CAPACITY, mode))
            null_fit = minimum(paired_graph(null, null, CAPACITY, mode))
            plant_mask = mask_obstruction(plant, positions, CAPACITY, mode)
            if mode in (None, "B"):
                assert plant_mask is None and plant_fit.count <= len(positions)
            outcome[mode_label(mode)] = {
                "plant_minimum": plant_fit.count,
                "null_minimum": null_fit.count,
                "plant_mask_passes": plant_mask is None,
                "null_mask_passes": mask_obstruction(null, positions, CAPACITY, mode) is None,
            }
        outcomes.append(outcome)
    return outcomes


def screen_body(glyphs, independent):
    row = {}
    for mode in MODES:
        result = minimum(paired_graph(glyphs, independent, CAPACITY, mode))
        if result.separators is not None:
            assert mask_obstruction(independent, result.separators, CAPACITY, mode) is None
        row[mode_label(mode)] = {
            "minimum": result.count, "separators": result.separators, "optimal_masks": result.ways,
        }
    return row


def screen_literals(bodies, replay):
    rows = []
    for quote_id, quote in QUOTES.items():
        positions = space_positions(quote)
        for label, sequence in bodies.items():
            width = len(quote)
            glyphs, independent = sequence[:width], replay[label][:width]
            modes = {}
            for mode in MODES:
                predecessors = paired_graph(glyphs, independent, CAPACITY, mode)
                modes[mode_label(mode)] = {
                    "obstruction": mask_obstruction(independent, positions, CAPACITY, mode),
                    "passing_equal_count_masks": count_masks(predecessors, len(positions)),
                }
            rows.append({"quote": quote_id, "body": label, "modes": modes})
    return rows


def main():
    start, clock = utc(), perf_counter()
    tiny = tiny_replay()
    primary = json.loads((RESULTS / "screen.json").read_text(encoding="utf-8"))
    plants = replay_plants(primary)
    print("Physical deck oracle:", tiny, flush=True)
    bodies, independent, fingerprints = read_eyes()
    assert fingerprints == primary["input_sha256"]
    result = {
        "start_utc": start, "tiny": tiny, "plants": plants,
        "input_sha256": fingerprints,
        "bodies": {label: screen_body(glyphs, independent[label]) for label, glyphs in bodies.items()},
        "literals": screen_literals(bodies, independent),
        "end_utc": utc(),
        "wall_seconds": round(perf_counter() - clock, 4),
    }
    path = RESULTS / "offbank.json"
    path.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print("Saved", path.relative_to(path.parents[3]), "in", result["wall_seconds"], "seconds")


if __name__ == "__main__":
    main()
