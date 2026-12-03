"""Finite reset-deck and E5 predictions from the explicit W030 solver packet."""

import json
import math
from pathlib import Path
import sys
from time import perf_counter


def action_bank(panel, candidate):
    actions = panel["actions"].copy()
    actions[panel["hidden"]] = panel["catalogue"][candidate]
    return actions


def slot_updates(shuffle, actions):
    updates = []
    for action in actions:
        update = shuffle.copy()
        for left, right in action:
            update[left], update[right] = update[right], update[left]
        updates.append(update)
    return updates


def origins(source, readers, updates):
    for clock, letter in enumerate(source):
        slot = readers[letter]
        for previous in reversed(source[:clock]):
            slot = updates[previous][slot]
        yield slot


def partial_deck(cribs, readers, updates, size):
    deck = [None] * size
    location = [None] * size
    for crib in cribs:
        for slot, glyph in zip(origins(crib["source"], readers, updates), crib["glyphs"]):
            if deck[slot] is not None and deck[slot] != glyph:
                return None, "slot_conflict"
            if location[glyph] is not None and location[glyph] != slot:
                return None, "glyph_conflict"
            deck[slot] = glyph
            location[glyph] = slot
    return deck, [glyph for glyph, slot in enumerate(location) if slot is None]


def solve(panel, query):
    size = len(panel["shuffle"])
    e5_source = panel["e5_source"]
    slot_domains = [set() for _ in range(size)]
    forecast_domains = [set() for _ in e5_source]
    branches = []
    for candidate in range(len(panel["catalogue"])):
        updates = slot_updates(panel["shuffle"], action_bank(panel, candidate))
        deck, free = partial_deck(query["cribs"], panel["readers"], updates, size)
        if deck is None:
            branches.append({"rejected": free, "completions": 0})
            continue

        domains = [free if glyph is None else (glyph,) for glyph in deck]
        e5_origins = list(origins(e5_source, panel["readers"], updates))
        for union, domain in zip(slot_domains, domains):
            union.update(domain)
        for union, slot in zip(forecast_domains, e5_origins):
            union.update(domains[slot])

        unused = iter(free)
        branches.append({
            "completions": math.factorial(len(free)),
            "witness": [next(unused) if glyph is None else glyph for glyph in deck],
            "direct_pins": size - len(free),
            "forced_slots": size if len(free) == 1 else size - len(free),
            "e5": [domains[slot][0] if len(domains[slot]) == 1 else None for slot in e5_origins],
        })

    return {
        "branches": branches,
        "forced_slots": [next(iter(domain)) if len(domain) == 1 else None for domain in slot_domains],
        "e5": [next(iter(domain)) if len(domain) == 1 else None for domain in forecast_domains],
    }


def main(packet_path, output_path):
    packet = json.loads(Path(packet_path).read_text(encoding="utf-8"))
    started = perf_counter()
    records = {panel["id"]: [solve(panel, query) for query in panel["queries"]] for panel in packet}
    with Path(output_path).open("x", encoding="utf-8") as output:
        json.dump({"solve_seconds": perf_counter() - started, "panels": records}, output, separators=(",", ":"))
        output.write("\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
