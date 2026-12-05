"""Frozen W396 geometry and matched synthetic packets."""

from collections import Counter, defaultdict
import csv
from itertools import chain, groupby
import json
from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "scripts/work"
sys.path[:0] = [str(WORK / "W348"), str(WORK / "W348/depth")]
from physical import (HOLD, NAMES, PARTITION, emit, hex_digest, pinned, require,
                      permutation, verify_witness, wire_from_coordinates)

OPENING = 24
WIDTHS = ((23, 26), (24, 25), (25, 24), (26, 23),
          (23, 27), (24, 26), (25, 25), (26, 24))
SEEDS = {"plant": 3962026120500, "euler": 3962026120600, "row": 3962026120700}
PROPOSALS = 256
ALPHABET = frozenset(range(83))


def flat(panel):
    return tuple(chain.from_iterable(panel))


def shape(wire):
    return tuple(tuple(map(len, panel)) for panel in wire)


def rowwise(stream, lengths):
    offset = 0
    rows = []
    for length in lengths:
        rows.append(tuple(stream[offset:offset + length]))
        offset += length
    require(offset == len(stream), "Row lengths disagree")
    return tuple(rows)


def opening_mask(wire):
    return tuple(tuple(column.index(value) for value in column)
                 for column in zip(*(panel[0] for panel in wire), strict=True))


def read_eye_geometry_and_archive():
    messages = json.loads(pinned("data/derived/messages.json"))["messages"]
    indexed = defaultdict(list)
    csv_text = pinned("data/derived/trigrams.csv").decode()
    for row in csv.DictReader(csv_text.splitlines()):
        name, index, pair, value = (row[key] for key in ("message", "index", "row_pair", "value"))
        require(int(index) == len(indexed[name]), "CSV index mismatch")
        require(int(value) == int(row["digits_base5"], 5), "CSV value mismatch")
        indexed[name].append((int(pair), row["type"], row["digits_base5"], int(value)))
    require(set(indexed) == set(NAMES), "CSV panel order missing")

    wire, cross, coordinates = [], [], []
    for name in NAMES:
        physical = wire_from_coordinates(messages[name])
        summary = [(record["row_pair"], record["type"], "".join(map(str, record["digits"])),
                    record["value"]) for record in physical]
        require(summary == indexed[name], "CSV and JSON physical triangles differ")
        require(summary[1][3] == HOLD, "Invalid hold frame")
        wire.append(tuple(tuple(record[3] for record in group)
                          for _, group in groupby(summary[2:], key=lambda record: record[0])))
        cross.append(tuple(tuple(record[3] for record in group)
                           for _, group in groupby(indexed[name][2:], key=lambda record: record[0])))
        coordinates.append(physical[2:])
    require(tuple(map(lambda p: len(p[0]), wire)) == (OPENING,) * 9,
            "Opening is not one native row pair across panels")
    geometry = {"names": NAMES, "shape": shape(wire), "opening_mask": opening_mask(wire)}
    return geometry, tuple(wire), tuple(cross), coordinates


def geometry_check(wire, geometry):
    require(shape(wire) == tuple(map(tuple, geometry["shape"])), "Synthetic geometry differs")
    require(opening_mask(wire) == tuple(map(tuple, geometry["opening_mask"])), "Opening mask differs")
    values = tuple(map(flat, wire))
    require(set(chain.from_iterable(values)) == ALPHABET, "Synthetic wire missed alphabet")
    require(all(all(left != right for left, right in zip((HOLD, *panel), panel))
                for panel in values), "Synthetic wire has a held-card conflict")


def draw_plant(ticket, geometry, rng):
    cards = sorted(ALPHABET - {HOLD})
    rng.shuffle(cards)
    offset = 0
    cycles = []
    for length in PARTITION:
        cycles.append(cards[offset:offset + length])
        offset += length
    widths = (2,) * 5 + WIDTHS[ticket - 1]
    bank = sorted(chain.from_iterable(rng.sample(cycle, width)
                                     for cycle, width in zip(cycles, widths, strict=True)))
    bank_set = set(bank)
    _, retreat = permutation(cycles, HOLD)
    decks = [list(range(83)) for panel in geometry["shape"]]
    prefixes = [[] for _ in decks]
    for classes in geometry["opening_mask"]:
        assigned = set()
        for leader in sorted(set(classes)):
            group = [i for i, member in enumerate(classes) if member == leader]
            options = set.intersection(*({decks[i][site] for site in bank} for i in group)) - assigned
            if not options:
                return None
            glyph = rng.choice(sorted(options))
            assigned.add(glyph)
            for i in group:
                deck = decks[i]
                site = deck.index(glyph)
                require(site in bank_set, "Opening selector left its bank")
                prefixes[i].append(site)
                deck[HOLD], deck[site] = deck[site], deck[HOLD]
                decks[i] = [deck[j] for j in retreat]

    tape = tuple((tuple(prefix), *(tuple(rng.choice(bank) for _ in range(length))
                                  for length in lengths[1:]))
                 for prefix, lengths in zip(prefixes, geometry["shape"], strict=True))
    if set(chain.from_iterable(flat(panel) for panel in tape)) != bank_set:
        return None
    wire = emit(tape, cycles, "clock", HOLD)
    if set(chain.from_iterable(flat(panel) for panel in wire)) != ALPHABET:
        return None
    return wire, cycles, tape


def draw_euler(panel, rng):
    stream = flat(panel)
    edges = defaultdict(list)
    for source, target in zip(stream[OPENING - 1:], stream[OPENING:]):
        edges[source].append(target)
    for source in sorted(edges):
        rng.shuffle(edges[source])
    stack = [stream[OPENING - 1]]
    reverse = []
    while stack:
        source = stack[-1]
        if edges[source]:
            stack.append(edges[source].pop())
        else:
            reverse.append(stack.pop())
    walk = reverse[::-1]
    require(len(walk) == len(stream) - OPENING + 1 and walk[-1] == stream[-1],
            "Euler traversal lost an edge or endpoint")
    return rowwise(stream[:OPENING] + tuple(walk[1:]), tuple(map(len, panel)))


def draw_row(panel, rng):
    rows = [panel[0]]
    previous = panel[0][-1]
    for row in panel[1:]:
        left = list(row)
        out = []
        while left:
            allowed = [i for i, value in enumerate(left) if value != previous]
            if not allowed:
                return None
            previous = left.pop(rng.choice(allowed))
            out.append(previous)
        rows.append(tuple(out))
    return tuple(rows)


def control_check(parent, wire, arm, geometry):
    require(parent != wire, "Control did not change its parent")
    geometry_check(wire, geometry)
    for original, altered in zip(parent, wire, strict=True):
        require(original[0] == altered[0], "Control changed the opening")
        if arm == "euler":
            original, altered = flat(original), flat(altered)
            original_edges = Counter(zip(original[OPENING - 1:], original[OPENING:]))
            altered_edges = Counter(zip(altered[OPENING - 1:], altered[OPENING:]))
            require(original_edges == altered_edges and original[-1] == altered[-1],
                    "Euler control changed its transition counts")
        else:
            require(list(map(Counter, original)) == list(map(Counter, altered)),
                    "Row control changed a named histogram")


def fresh_packets(geometry):
    packets = []
    for ticket in range(1, 9):
        seed = SEEDS["plant"] + ticket
        rng = Random(seed)
        parent = None
        for attempt in range(1, PROPOSALS + 1):
            parent = draw_plant(ticket, geometry, rng)
            if parent is not None:
                break
        plant = {"ticket": ticket, "arm": "plant", "seed": seed, "attempts": attempt}
        if parent is not None:
            wire, cycles, tape = parent
            geometry_check(wire, geometry)
            used = set(chain.from_iterable(flat(panel) for panel in tape))
            cap = 59 if ticket <= 4 else 60
            require(len(used) == cap, "Plant missed intended site count")
            plant.update(wire=wire, cycles=cycles, planted_tape_sha256=hex_digest(tape),
                         planted_sites=cap, planted_widths=WIDTHS[ticket - 1])
        packets.append(plant)
        for arm, draw in (("euler", draw_euler), ("row", draw_row)):
            seed = SEEDS[arm] + ticket
            rng = Random(seed)
            control = {"ticket": ticket, "arm": arm, "seed": seed, "attempts": 0}
            if parent is not None:
                for attempt in range(1, PROPOSALS + 1):
                    control["attempts"] = attempt
                    edited = tuple(draw(panel, rng) for panel in wire)
                    if any(panel is None for panel in edited) or edited == wire:
                        continue
                    control_check(wire, edited, arm, geometry)
                    control["wire"] = edited
                    break
            packets.append(control)
    return packets
