"""Extend the chart-capacity catalogue to all four-phase projections."""

import hashlib
import json
import time
from collections import Counter
from itertools import combinations, combinations_with_replacement, product

from footprint import INVENTORIES, partition, planted_packet
from framing import FRAMES
from phase_support import (
    admitted, by_membership, catalogue, label_histogram, match_all, upward_families,
)
from replay_copies import MESSAGES, as_clocks, reconstruct
from screen import ALPHABET, CSV_PATH, MODULUS, NOTE, RESULT, read_bodies, write_json

WIDTH = 4
PERIOD = 20
CAP_SECONDS = 480
PROFILE = "with_digits"
INVENTORY = {ALPHABET.index(letter) for letter in INVENTORIES[PROFILE]}
FAMILIES = upward_families(WIDTH)


def tiny_controls():
    supports = [frozenset(v) for size in (2, 3) for v in combinations(range(5), size)]
    base = catalogue((0, 1, 2), 5, WIDTH)
    checked = 0
    for example in combinations_with_replacement(supports, WIDTH):
        assert admitted(base, label_histogram(example)) == match_all(example, (0, 1, 2), 5)
        checked += 1
    for first in range(5):
        slab = catalogue((0, 1, 2), 5, WIDTH, first_relative=first)
        for (_, full), (_, clipped) in zip(base, slab):
            assert [(mask >> (first * 25)) & ((1 << 25) - 1) for mask in full] == clipped
    return checked


def full_controls():
    true_shift_catalogues = {}
    checked = 0
    for skip, carry in FRAMES.values():
        for rep in range(4):
            bodies = planted_packet(rep, INVENTORIES[PROFILE], skip, carry)
            groups = partition(bodies, skip, carry, by_body=False)
            for quad in combinations(sorted(groups), WIDTH):
                shifts = [(rep * (i + 1) + i * i + 19) % MODULUS for i in quad]
                second = (shifts[1] - shifts[0]) % MODULUS
                third = (shifts[2] - shifts[0]) % MODULUS
                fourth = (shifts[3] - shifts[0]) % MODULUS
                key = (second, third, fourth)
                if key not in true_shift_catalogues:
                    allowed = [set((rank + shift) % MODULUS for rank in INVENTORY)
                               for shift in (0, second, third, fourth)]
                    hist = by_membership(allowed)
                    true_shift_catalogues[key] = demand(hist)
                ciphertext = [set(groups[i]) for i in quad]
                if rep % 2:
                    ciphertext = [{(5 * glyph + 19) % MODULUS for glyph in phase}
                                  for phase in ciphertext]
                required = demand(label_histogram(ciphertext))
                assert all(a <= b for a, b in zip(required, true_shift_catalogues[key]))
                checked += 1
    return checked


def demand(hist):
    return tuple(sum(hist[pattern] for pattern in family) for family in FAMILIES)


def supported(required, thresholds):
    templates = thresholds[0][0]
    for count, bank in zip(required, thresholds):
        templates &= bank[count]
        if not templates:
            return False
    return True


def primary(phase_sets):
    all_quads = tuple(combinations(range(PERIOD), WIDTH))
    pending = {
        frame: {quad: demand(label_histogram([sets[i] for i in quad])) for quad in all_quads}
        for frame, sets in phase_sets.items()
    }
    trace = []
    start = time.perf_counter()
    for i in range(MODULUS):
        bank = catalogue(INVENTORY, MODULUS, WIDTH, first_relative=i)
        thresholds = [mask for _, mask in bank]
        for frame, projections in pending.items():
            pending[frame] = {quad: needs for quad, needs in projections.items()
                              if not supported(needs, thresholds)}
        trace.append({frame: len(projections) for frame, projections in pending.items()})
        if not any(pending.values()) or time.perf_counter() - start >= CAP_SECONDS:
            break
    return all_quads, pending, trace, time.perf_counter() - start


def reference_capacity(physical_sets, phases, deadline):
    observed = set().union(*(physical_sets[phase] for phase in phases))
    observed_counts = Counter(
        sum(1 << i for i, phase in enumerate(phases) if glyph in physical_sets[phase])
        for glyph in observed
    )
    requirements = sorted(
        ((tuple(pattern - 1 for pattern in family), sum(observed_counts[pattern] for pattern in family))
         for family in FAMILIES),
        key=lambda item: (len(item[0]), -item[1]),
    )
    by_translation = [
        sum(1 << rank for rank in range(MODULUS) if (rank - offset) % MODULUS in INVENTORY)
        for offset in range(MODULUS)
    ]
    full = (1 << MODULUS) - 1
    for n, (b, c, d) in enumerate(product(by_translation, repeat=3), 1):
        if n % 512 == 1 and time.perf_counter() >= deadline:
            return None
        pattern_sizes = []
        for membership in range(1, 1 << WIDTH):
            ranks = full
            for index, support in enumerate((by_translation[0], b, c, d)):
                ranks &= support if membership & (1 << index) else full ^ support
            pattern_sizes.append(bin(ranks).count("1"))
        if all(sum(pattern_sizes[pattern] for pattern in family) >= needed
               for family, needed in requirements):
            return True
    return False


def replay(all_quads, pending, complete, physical_sets):
    checked = {}
    begin = time.perf_counter()
    for frame, sets in physical_sets.items():
        admitted_quads = [quad for quad in all_quads if quad not in pending[frame]]
        to_check = {}
        if admitted_quads:
            to_check[admitted_quads[0]] = True
            to_check[admitted_quads[-1]] = True
        if complete and pending[frame]:
            to_check[min(pending[frame])] = False
        rows = []
        for quad, expected in to_check.items():
            result = reference_capacity(sets, quad, begin + CAP_SECONDS)
            assert result is None or result == expected, (frame, quad)
            rows.append({"phases": quad, "expected_admitted": expected,
                         "replayed_admitted": result})
        checked[frame] = rows
    return checked, time.perf_counter() - begin


def main():
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("## Follow-up 8 —", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    assert len(FAMILIES) == 166
    tiny = tiny_controls()
    positives = full_controls()
    _, bodies, _ = read_bodies(CSV_PATH.read_bytes())
    physical = reconstruct()
    phases = {}
    physical_phases = {}
    for frame, (skip, carry) in FRAMES.items():
        groups = partition(bodies, skip, carry, by_body=False)
        phases[frame] = {phase: set(labels) for phase, labels in groups.items()}
        alternative = {phase: set() for phase in range(PERIOD)}
        for glyph, phase in as_clocks(physical, frame).values():
            alternative[phase].add(glyph)
        assert phases[frame] == alternative
        physical_phases[frame] = alternative
    all_quads, pending, trace, primary_time = primary(phases)
    complete = len(trace) == MODULUS or not any(pending.values())
    verified, replay_time = replay(all_quads, pending, complete, physical_phases)
    tables = {}
    for frame, remaining in pending.items():
        witness_replayed = any(row["replayed_admitted"] is False for row in verified[frame])
        tables[frame] = {
            "admitted": len(all_quads) - len(remaining),
            "catalogue_rejected": len(remaining) if complete else 0,
            "unknown_after_cap": 0 if complete else len(remaining),
            "pending_phase_tuple_sha256": hashlib.sha256(json.dumps(list(remaining)).encode()).hexdigest(),
            "first_pending": next(iter(remaining), None),
            "frame_contradiction_independently_replayed": witness_replayed,
            "independent_replays": verified[frame],
        }
    receipt = {
        "command": "python3 -B scripts/work/W073/quartets.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "messages_sha256": hashlib.sha256(MESSAGES.read_bytes()).hexdigest(),
        "tiny_controls": tiny,
        "positive_packets": 16,
        "positive_projections": positives,
        "catalogue_slabs": len(trace),
        "still_pending_by_slab": trace,
        "primary_elapsed_seconds": primary_time,
        "replay_elapsed_seconds": replay_time,
        "frames": tables,
        "elapsed_seconds": time.perf_counter() - begin,
    }
    write_json(RESULT / "quartets.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "still_pending_by_slab"},
                     indent=2))


if __name__ == "__main__":
    main()
