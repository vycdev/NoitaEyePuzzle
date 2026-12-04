"""All-body W258 signature scan with prefix- and inventory-matched nulls."""

from collections import Counter, defaultdict
from itertools import groupby, product
from random import Random
import time

import replay
import screen
import transport


PREFIX = 10
GAP = 3
TAIL = 12
PRESERVED = 25
DRAWS = 399


def starts(bodies, width):
    return [(body, start) for body, glyphs in bodies.items() for start in range(len(glyphs) - width + 1)]


def prefix(bodies, location):
    body, start = location
    return tuple(bodies[body][start:start + PREFIX])


def prefix_join(bodies, short_starts, long_starts):
    by_prefix = defaultdict(list)
    for loc in long_starts:
        by_prefix[prefix(bodies, loc)].append(loc)
    return {(short, long) for short in short_starts for long in by_prefix.get(prefix(bodies, short), ())
            if short[0] != long[0]}


def join_by_sort(bodies, short_starts, long_starts):
    combined = sorted((prefix(bodies, pos), role, pos) for role, starts_ in enumerate((short_starts, long_starts))
                      for pos in starts_)
    joined = set()
    for _, occurrences in groupby(combined, key=lambda row: row[0]):
        rows = list(occurrences)
        short = [row[2] for row in rows if row[1] == 0]
        long = [row[2] for row in rows if row[1] == 1]
        joined.update((a, b) for a, b in product(short, long) if a[0] != b[0])
    return joined


def brute_join(bodies, short_starts, long_starts):
    short_rows = [(pos, prefix(bodies, pos)) for pos in short_starts]
    long_rows = [(pos, prefix(bodies, pos)) for pos in long_starts]
    count = 0
    matched = set()
    for short, left in short_rows:
        for long, right in long_rows:
            if short[0] == long[0]:
                continue
            count += 1
            if left == right:
                matched.add((short, long))
    return count, matched


def grade(slot, continuation):
    result = transport.audit(continuation)
    swaps = {frozenset((a, b)) for a, b in continuation if a != b}
    support = {tuple(sorted(pair)): sum(glyph in pair for glyph in slot) for pair in swaps}
    slot_pass = all(count % 2 == 1 for count in support.values())
    independent = []
    for left, right in continuation:
        if left != right:
            a, b, c = [glyph == left or glyph == right for glyph in slot]
            independent.append(a ^ b ^ c)
    assert all(independent) == slot_pass
    return {
        "transport": result["compatible"],
        "slot_support": slot_pass,
        "pass": result["compatible"] and slot_pass,
        "moved_labels": result["moved_labels"],
        "pairs": result["distinct_nonfixed_pairs"],
        "slot_swap_visits": [(pair, n) for pair, n in sorted(support.items())],
    }


def packet_scan(bodies, short_starts, long_starts, brute=False, detailed=False):
    matches = prefix_join(bodies, short_starts, long_starts)
    assert matches == join_by_sort(bodies, short_starts, long_starts)
    by_short_body = Counter(pos[0] for pos in short_starts)
    by_long_body = Counter(pos[0] for pos in long_starts)
    nominal = len(short_starts) * len(long_starts) - sum(by_short_body[k] * by_long_body[k] for k in bodies)
    if brute:
        assert (nominal, matches) == brute_join(bodies, short_starts, long_starts)
    counts = Counter({"placements": nominal})
    rows = []
    for short, long in sorted(matches):
        (body, start) = long
        at = start + PREFIX
        slot = tuple(bodies[body][at:at + GAP])
        suffixes = ((short[0], short[1] + PREFIX), (body, at + GAP))
        continuation = transport.depth_pairs(bodies, suffixes, TAIL)
        result = grade(slot, continuation)
        counts["prefix"] += 1
        counts["prefix_below_25"] += short[1] + PREFIX <= PRESERVED and long[1] + PREFIX <= PRESERVED
        counts["transport"] += result["transport"]
        counts["pass"] += result["pass"]
        if detailed or result["pass"]:
            rows.append({"short": short, "long": long, "slot": slot, **result})
    return {"counts": dict(counts), "rows": rows}


def mismatch_depths(bodies):
    return [next((i for i, (a, b) in enumerate(zip(bodies[left], bodies[right])) if a != b), None)
            for i, left in enumerate(screen.BODIES) for right in screen.BODIES[i + 1:]]


def null_body(seq, rng):
    head = tuple(seq[:PRESERVED])
    tail = list(seq[PRESERVED:])
    for attempt in range(1, 4097):
        proposed = head + tuple(rng.sample(tail, len(tail)))
        if screen.clean(proposed):
            return proposed, attempt
    raise RuntimeError("An inventory-preserving control exceeded 4,096 attempts")


def null_packet(bodies, seed):
    rng = Random(seed)
    values, attempts = {}, {}
    for name in screen.BODIES:
        values[name], attempts[name] = null_body(bodies[name], rng)
    return values, attempts


def tiny_controls():
    tags = dict(zip(product("ABC", (0, 1)), range(6)))
    controls = 0
    swap_counts = Counter()
    for src in product("ABC", repeat=9):
        first, optional, continuation = src[:2], src[2:5], src[5:]
        short, long = first + continuation, first + optional + continuation
        encoded = [tuple(tags[(symbol, sequence[:i].count(symbol) % 2)] for i, symbol in enumerate(sequence))
                   for sequence in (short, long)]
        assert all(screen.clean(row) for row in encoded)
        assert encoded[0][:2] == encoded[1][:2]
        score = grade(encoded[1][2:5], list(zip(encoded[0][2:], encoded[1][5:])))
        assert score["pass"]
        swap_counts[score["pairs"]] += 1
        controls += 1
    assert controls == 19683
    impossible = grade((12, 13, 14), [(0, 1), (1, 0)] + [(i, i) for i in range(2, 12)])
    assert impossible["transport"] and not impossible["slot_support"] and not impossible["pass"]
    return {"tiny_cases": controls, "tiny_swaps": dict(swap_counts), "false_slot": impossible}


def verify_plants():
    import json

    plants = json.loads((screen.GENERATED / "plants.json").read_text())
    total_hits = 0
    for plant in plants:
        bodies = plant["bodies"]
        short = starts(bodies, screen.WIDTHS[0])
        long = starts(bodies, screen.WIDTHS[1])
        result = packet_scan(bodies, short, long)
        assert any([list(row["short"]), list(row["long"])] == plant["legs_short_long"] for row in result["rows"])
        total_hits += result["counts"]["pass"]
    return {"recovered_placements": len(plants), "all_hits": total_hits}


def main():
    started = time.monotonic()
    controls = tiny_controls()
    controls.update(verify_plants())
    bodies = replay.physical()
    short_starts = starts(bodies, screen.WIDTHS[0])
    long_starts = starts(bodies, screen.WIDTHS[1])
    result = packet_scan(bodies, short_starts, long_starts, brute=True, detailed=True)
    depths = mismatch_depths(bodies)
    inventory = {name: Counter(values) for name, values in bodies.items()}
    nulls = []
    for draw in range(DRAWS):
        seed = 258800 + draw
        packet, attempts = null_packet(bodies, seed)
        assert mismatch_depths(packet) == depths
        changed = 0
        for name, values in packet.items():
            assert Counter(values) == inventory[name] and screen.clean(values)
            assert values[:PRESERVED] == tuple(bodies[name][:PRESERVED])
            changed += sum(a != b for a, b in zip(values, bodies[name]))
        scored = packet_scan(packet, short_starts, long_starts)
        nulls.append({"seed": seed, "attempts": attempts, "changed_cells": changed, **scored})
    at_least_observed = sum(row["counts"].get("pass", 0) >= result["counts"].get("pass", 0) for row in nulls)
    screen.dump(screen.RESULTS / "all_pairs.json", {
        "observed": result,
        "controls": controls,
        "nulls": nulls,
        "tail_numerator": 1 + at_least_observed,
        "tail_denominator": 1 + len(nulls),
        "seconds": time.monotonic() - started,
    })


if __name__ == "__main__":
    main()
