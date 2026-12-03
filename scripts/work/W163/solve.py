"""Intersect eight supplied bodies, scan the bank trie and seal predictions."""

import argparse
from dataclasses import dataclass, field

from common import (
    BULK, DEPTHS, HOLD, KNOWN, SIZE, WIDTH, Budget, checked_load, codes, file_pin,
    load, save, slots, verified_menu,
)


@dataclass
class Node:
    example: int = -1
    children: dict = field(default_factory=dict)
    entries: list = field(default_factory=list)


def trie_for(keys):
    root = Node()
    for entry, text in enumerate(keys):
        node = root
        for depth, p in enumerate(codes(text), 1):
            child = node.children.setdefault(p, Node(example=entry))
            if depth in DEPTHS:
                child.entries.append(entry)
            node = child
    return root


def scan_trie(root, wire, schedule, bindings):
    a, b, depth = schedule
    first_slot = [-1] * SIZE
    first_glyph = [-1] * SIZE
    for slot, glyph, cell in bindings:
        first_slot[slot] = first_glyph[glyph] = cell
    found = {str(width): [] for width in DEPTHS}
    rejects = []
    target_start = 8 * KNOWN

    def visit(node, tape, i):
        for p, child in node.children.items():
            rank = (a * p + b) % SIZE
            slot, glyph = tape[rank], wire[i]
            source, inverse = first_slot[slot], first_glyph[glyph]
            cell = target_start + i
            if source >= 0 and source != inverse:
                rejects.append((child.example, source, cell, "slot"))
                continue
            if inverse >= 0 and inverse != source:
                rejects.append((child.example, inverse, cell, "glyph"))
                continue
            if i + 1 in DEPTHS:
                found[str(i + 1)].extend(child.entries)
            if i + 1 == len(wire):
                continue
            if source == -1:
                first_slot[slot] = first_glyph[glyph] = cell
            following = tape.copy()
            slots.move(following, rank, depth)
            visit(child, following, i + 1)
            if source == -1:
                first_slot[slot] = first_glyph[glyph] = -1

    visit(root, list(range(SIZE)), 0)
    return {width: sorted(entries) for width, entries in found.items()}, rejects


def predictions(entry, continuations, wire, schedule, base_bindings):
    a, b, depth = schedule
    tape = list(range(SIZE))
    glyph_at = {slot: glyph for slot, glyph, _ in base_bindings}
    for p, glyph in zip(codes(entry), wire):
        rank = (a * p + b) % SIZE
        glyph_at[tape[rank]] = glyph
        slots.move(tape, rank, depth)
    unused = set(range(SIZE)).difference(glyph_at.values())
    only_unused = next(iter(unused)) if len(unused) == 1 else None
    for continuation in continuations:
        state = tape.copy()
        projected = []
        for p in codes(continuation):
            rank = (a * p + b) % SIZE
            projected.append(glyph_at.get(state[rank], only_unused))
            slots.move(state, rank, depth)
        yield projected


def unanimous(rows, width=HOLD):
    seen = [set() for _ in range(width)]
    for row in rows:
        for pos, glyph in enumerate(row):
            seen[pos].add(glyph)
    return [next(iter(options)) if len(options) == 1 else None for options in seen]


def solve_packet(packet, menu, bank, keys, root, budget):
    known = list(map(codes, packet["cribs"]))
    wire = packet["target"]
    schedules, rejects, forecasts = [], [], []
    for index, schedule in enumerate(menu):
        if index % 64 == 0:
            budget.check()
        conflict, bindings = slots.scan(known, packet["calibration"], schedule, SIZE, 30)
        if conflict is not None:
            continue
        found, failed_edges = scan_trie(root, wire, schedule, bindings)
        schedules.append({"index": index, "bindings": bindings, "entries": found})
        rejects.extend((index, *certificate) for certificate in failed_edges)
        for i in found[str(WIDTH)]:
            entry = keys[i]
            continuations = sorted({origin[3] for origin in bank[entry]})
            forecasts.extend(predictions(entry, continuations, wire, schedule, bindings))
    budget.check()
    return {
        "id": packet["id"], "schedules": schedules, "reject_edges": rejects,
        "consensus": unanimous(forecasts), "forecast_witnesses": len(forecasts),
    }


def main(utc):
    budget = Budget()
    prepared = load(BULK / "prepare.json")
    frozen = checked_load(BULK / "freeze.json", prepared["freeze"])
    bank = checked_load(BULK / "bank.json.gz", frozen["bank"])
    packets = checked_load(BULK / "packets.json.gz", prepared["packets"])
    menu = verified_menu("FI30")
    assert len(menu) == prepared["menu_count"]
    keys = sorted(bank)
    root = trie_for(keys)
    records, unknown = [], []
    for i, packet in enumerate(packets):
        try:
            row = solve_packet(packet, menu, bank, keys, root, budget)
        except TimeoutError:
            unknown = [remaining["id"] for remaining in packets[i:]]
            break
        records.append(row)
        print(f"Scanned packet {packet['id']:02}", flush=True)
    save(BULK / "shortlist.sealed.json.gz", {"packets": records, "unknown": unknown})
    save(BULK / "scan.json", {
        "utc": utc, "inputs": file_pin(BULK / "prepare.json"),
        "seal": file_pin(BULK / "shortlist.sealed.json.gz"),
        "cpu_seconds": budget.elapsed, "wall_seconds": budget.wall,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
