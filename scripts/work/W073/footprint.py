"""Bound out-of-inventory cells under arbitrary 20-period shifts."""

import hashlib
import json
import time
from collections import Counter, defaultdict
from itertools import combinations
from string import digits

from copies import PERIOD, clock_origins
from framing import FRAMES
from replay_copies import MESSAGES, as_clocks, reconstruct
from screen import ALPHABET, CSV_PATH, MODULUS, NOTE, PLANTS, RESULT, read_bodies, write_json

LETTERS = ALPHABET[:30]
PUNCTUATION = ".,!?;:'\"-()"
INVENTORIES = {
    "letters_space": LETTERS,
    "with_punctuation": LETTERS + PUNCTUATION,
    "with_digits": LETTERS + PUNCTUATION + digits,
    "all": ALPHABET,
}


def partition(bodies, skip, carry, by_body):
    phases = defaultdict(list)
    origins = clock_origins(bodies, skip, carry)
    for name, row in bodies.items():
        for i in range(int(skip), len(row)):
            phase = (origins[name] + i) % PERIOD
            key = (name, phase) if by_body else phase
            phases[key].append(row[i])
    return phases


def histogram_bounds(groups, chart):
    histograms = [Counter(group) for group in groups.values()]
    inventory_ranks = {
        name: [ALPHABET.index(letter) for letter in allowed]
        for name, allowed in INVENTORIES.items()
    }
    bounds = {}
    for name, ranks in inventory_ranks.items():
        sorted_minimum = 0
        arbitrary_minimum = 0
        for histogram in histograms:
            total = sum(histogram.values())
            in_inventory = max(
                sum(histogram[chart[(rank + shift) % MODULUS]] for rank in ranks)
                for shift in range(MODULUS)
            )
            sorted_minimum += total - in_inventory
            top_ranks = sorted(histogram.values(), reverse=True)[:len(ranks)]
            arbitrary_minimum += total - sum(top_ranks)
        bounds[name] = {"sorted_chart": sorted_minimum,
                        "arbitrary_phase_permutations": arbitrary_minimum}
    return {
        "group_count": len(groups),
        "cells": sum(map(len, groups.values())),
        "distinct_glyph_count_range": [min(map(len, histograms)), max(map(len, histograms))],
        "min_outside": bounds,
    }


def replay_groups(physical, frame, by_body, chart):
    by_clock = defaultdict(list)
    for (body, _), (glyph, phase) in as_clocks(physical, frame).items():
        key = (body, phase) if by_body else phase
        by_clock[key].append(glyph)
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    replay = {name: {"sorted_chart": 0, "arbitrary_phase_permutations": 0}
              for name in INVENTORIES}
    for glyphs in by_clock.values():
        encrypted = [ranks[glyph] for glyph in glyphs]
        histogram = Counter(encrypted)
        layers = [sum(count >= height for count in histogram.values())
                  for height in range(1, max(histogram.values()) + 1)]
        for name, letters in INVENTORIES.items():
            allowed = frozenset(letters)
            replay[name]["sorted_chart"] += min(
                sum(ALPHABET[(label - shift) % MODULUS] not in allowed for label in encrypted)
                for shift in range(MODULUS)
            )
            replay[name]["arbitrary_phase_permutations"] += sum(
                max(0, count - len(allowed)) for count in layers
            )
    return {"group_count": len(by_clock), "cells": sum(map(len, by_clock.values())),
            "distinct_glyph_count_range": [min(len(set(row)) for row in by_clock.values()),
                                           max(len(set(row)) for row in by_clock.values())],
            "min_outside": replay}


def planted_packet(rep, inventory, skip, carry):
    tail = "".join(letter for letter in inventory if letter not in LETTERS)
    texts = {
        "A": "".join(letter for letter in PLANTS[0] if letter in LETTERS) + tail,
        "B": "".join(letter for letter in PLANTS[1] if letter in LETTERS) + tail[::-1],
    }
    modulo_table = [(rep * (i + 1) + i * i + 19) % MODULUS for i in range(PERIOD)]
    packet = {}
    clock = 0
    for name, plain in texts.items():
        if not carry:
            clock = 0
        glyphs = []
        for letter in plain:
            glyphs.append((ALPHABET.index(letter) + modulo_table[clock % PERIOD]) % MODULUS)
            clock += 1
        packet[name] = [66] + glyphs if skip else glyphs
    return packet


def controls(chart):
    assert [len(set(value)) for value in INVENTORIES.values()] == [30, 41, 51, 83]
    for name, letters in list(INVENTORIES.items())[:-1]:
        for rep in range(8):
            for skip, carry in FRAMES.values():
                packet = planted_packet(rep, letters, skip, carry)
                phases = partition(packet, skip, carry, by_body=False)
                bounds = histogram_bounds(phases, chart)["min_outside"][name]
                assert bounds == {"sorted_chart": 0, "arbitrary_phase_permutations": 0}
        overflow = {0: list(range(len(letters) + 1))}
        bounds = histogram_bounds(overflow, chart)["min_outside"][name]
        assert bounds["sorted_chart"] >= 1
        assert bounds["arbitrary_phase_permutations"] == 1
    toy = [0, 0, 0, 1, 1, 2, 4]
    for size in range(1, 6):
        survivors = max(sum(glyph in allowed for glyph in toy)
                        for allowed in combinations(range(5), size))
        assert survivors == sum(sorted(Counter(toy).values(), reverse=True)[:size])
    return {"positive_packets": 96, "overflow_cases": 3, "tiny_subset_sizes": 5}


def main():
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("## Follow-up 3 —", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    plants = controls(list(range(MODULUS)))
    csv_bytes = CSV_PATH.read_bytes()
    _, bodies, chart = read_bodies(csv_bytes)
    physical = reconstruct()
    assert list(physical.values()) == list(bodies.values())
    settings = [(frame, skip, carry, False) for frame, (skip, carry) in FRAMES.items()]
    settings += [("include_reset", False, False, True), ("skip_reset", True, False, True)]
    output = {}
    for frame, skip, carry, by_body in settings:
        key = frame + ("/by_body" if by_body else "/shared")
        phases = partition(bodies, skip, carry, by_body)
        result = histogram_bounds(phases, chart)
        assert result == replay_groups(physical, frame, by_body, chart), key
        output[key] = result
    receipt = {
        "command": "python3 -B scripts/work/W073/footprint.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "csv_sha256": hashlib.sha256(csv_bytes).hexdigest(),
        "messages_sha256": hashlib.sha256(MESSAGES.read_bytes()).hexdigest(),
        "controls": plants,
        "inventories": INVENTORIES,
        "bounds": output,
        "elapsed_seconds": time.perf_counter() - begin,
    }
    write_json(RESULT / "footprint.json", receipt)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
