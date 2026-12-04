"""Full-size physical positives and strict capacity-tight quartet controls."""

from collections import Counter
from itertools import combinations
from math import comb
import random

from projection import LENGTHS, MENU, finish, guard, library, limited, load, times_digest
from placement import BitOrbit, LiteralOrbit

SEED = 2112026120402
HOLD_SITE = 82
HOLD_LABEL = 66
PARTITION = (2, 2, 2, 2, 2, *LENGTHS)


def cyclic(start, length, size):
    return {(start + step) % length for step in range(size)}


def specification(budgets, designated, rng):
    sites = list(range(HOLD_SITE))
    rng.shuffle(sites)
    reset = list(range(HOLD_SITE + 1))
    rng.shuffle(reset)
    current = reset.index(HOLD_LABEL)
    reset[current], reset[HOLD_SITE] = reset[HOLD_SITE], reset[current]
    cycles = []
    position = 0
    for length in PARTITION:
        cycles.append(sites[position:position + length])
        position += length
    lengths = [2] * 5 + list(budgets)
    support = [cyclic(rng.randrange(len(cycle)), len(cycle), width)
               for cycle, width in zip(cycles, lengths, strict=True)]
    active = len(cycles) - 2 + designated
    cycle = cycles[active]
    first = rng.randrange(len(cycle))
    tick = rng.randrange(len(cycle))
    target = [reset[cycle[(first + step) % len(cycle)]] for step in range(4)]
    support[active] = cyclic(first + tick, len(cycle), lengths[active])
    residues = cyclic(tick, len(cycle), lengths[active] - 3)
    return reset, cycles, support, active, target, residues


def encode(spec, panel_lengths, rng):
    reset, cycles, support, active, target, residues = spec
    designated_length = len(cycles[active])
    permutation = list(range(HOLD_SITE + 1))
    origin = {}
    read_pairs = []
    for cycle, allowed in zip(cycles, support, strict=True):
        for i, site in enumerate(cycle):
            permutation[site] = cycle[(i + 1) % len(cycle)]
            origin[reset[site]] = (cycle, i)
            if i in allowed:
                read_pairs.append((cycle, i))
    odd_missing = set(origin)
    unused_sites = {cycle[slot] for cycle, slot in read_pairs}
    events = {label: set() for label in origin}
    panels = []
    for panel, length in enumerate(panel_lengths):
        deck = reset.copy()
        emissions = []
        addresses = []
        for tick in range(length):
            if panel < len(target) and tick % designated_length in residues:
                identity = target[panel]
                cycle, offset = origin[identity]
                site = cycle[(offset + tick) % len(cycle)]
            else:
                legal = []
                for cycle, slot in read_pairs:
                    initial_label = reset[cycle[(slot - tick) % len(cycle)]]
                    if initial_label not in target:
                        legal.append((initial_label, cycle[slot]))
                priorities = [pair for pair in legal if tick % 2 and pair[0] in odd_missing]
                fresh_sites = [pair for pair in legal if pair[1] in unused_sites]
                identity, site = rng.choice(priorities or fresh_sites or legal)
            events[identity].add(tick)
            unused_sites.discard(site)
            if tick % 2:
                odd_missing.discard(identity)
            emissions.append(deck[site])
            addresses.append(site)
            deck[site], deck[HOLD_SITE] = deck[HOLD_SITE], deck[site]
            moved = deck.copy()
            for source, destination in enumerate(permutation):
                moved[destination] = deck[source]
            deck = moved
        panels.append((emissions, addresses))
    if odd_missing or unused_sites:
        return None
    return panels, events


def invert(spec, panels):
    reset, cycles, support, _, _, _ = spec
    schedules = {}
    for cycle, read_positions in zip(cycles, support, strict=True):
        allowed = {cycle[slot] for slot in read_positions}
        for origin, physical in enumerate(cycle):
            clock = cycle[origin:] + cycle[:origin]
            schedules[reset[physical]] = (clock, allowed)
    observed = {label: set() for label in schedules}
    for outputs, addresses in panels:
        location = list(range(HOLD_SITE + 1))
        held = HOLD_LABEL
        for tick, (emitted, site) in enumerate(zip(outputs, addresses, strict=True)):
            label = location[emitted]
            if label == HOLD_LABEL:
                raise ValueError("Physical plant emitted the held card twice")
            clock, allowed = schedules[label]
            if clock[tick % len(clock)] != site or site not in allowed:
                raise ValueError("Inverse replay disagrees with a supplied read position")
            observed[label].add(tick)
            location[held], location[emitted] = label, HOLD_LABEL
            held = emitted
    return observed


def verify_cycle(reset, cycle, budget, times, target, residues, rng, lib, deadline):
    length = len(cycle)
    members = sorted(reset[site] for site in cycle)
    origins = {reset[site]: offset for offset, site in enumerate(cycle)}
    series = [times[label] for label in members]
    literal = LiteralOrbit(series, length)
    occupancy = Counter(residue for row in literal.residues for residue in row)
    occupied = set().union(*(literal.placed[i][origins[label]] for i, label in enumerate(members)))
    if max(occupancy.values()) > budget or len(occupied) != budget:
        raise ValueError("Supplied membership violates the clock row or exact support")
    checked = Counter()
    sampled = set(rng.sample(range(comb(length, 4)), 128))
    with BitOrbit(series, length, lib) as native:
        for arity in (2, 3, 4):
            for i, part in enumerate(combinations(range(length), arity)):
                if i % 512 == 0:
                    guard(deadline, "full-size supplied subset CPU cap")
                supplied = tuple(origins[members[x]] for x in part)
                if literal.measure(part, supplied) > budget:
                    raise ValueError("Supplied subset exceeds its read capacity")
                checked[arity] += 1
                if arity == 4 and i in sampled:
                    pick = native.fits(part, budget)
                    if pick is None:
                        raise ValueError("Native quartet oracle rejected a supplied positive")
                    literal.replay(part, budget, pick)
                    checked["native"] += 1
        if target:
            designated = tuple(sorted(members.index(label) for label in target))
            if any(literal.residues[index] != residues for index in designated):
                raise ValueError("Strict quartet demand did not reproduce from the physical packet")
            if any(literal.measure(triple, (0, 1, 2)) > budget - 1
                   or native.triple_min(triple) > budget - 1
                   for triple in combinations(designated, 3)):
                raise ValueError("A designated triple fails the tighter ceiling")
            if native.fits(designated, budget - 1) is not None or (
                    literal.exhaust(designated, budget - 1) is not None):
                raise ValueError("The matched strict quartet unexpectedly fits")
            positive = native.fits(designated, budget)
            if positive is None:
                raise ValueError("The planted strict quartet fails at its own ceiling")
            literal.replay(designated, budget, positive)
    return {"length": length, "ceiling": budget, "occupancy_max": max(occupancy.values()),
            "checks": dict(checked)}


def main():
    start, wall, deadline = limited(160)
    lengths = load("prepare")["frame"]["suffix_lengths"]
    lib = library()
    rng = random.Random(SEED)
    result = {"status": "UNKNOWN", "seed": SEED, "rows": []}
    try:
        for budgets in MENU:
            for designated in range(2):
                packet = None
                for draw in range(1, 17):
                    guard(deadline, "full-size physical control generation CPU cap")
                    spec = specification(budgets, designated, rng)
                    packet = encode(spec, lengths, rng)
                    if packet is not None:
                        break
                if packet is None:
                    raise ValueError("Fixed generation attempts did not produce the required coverage")
                panels, expected = packet
                times = invert(spec, panels)
                if times != expected or sum(len(data) for data, _ in panels) != 906:
                    raise ValueError("Independent rotating-frame event traces differ")
                reset, cycles, _, _, target, residues = spec
                if sorted(reset[site] for cycle in cycles for site in cycle) != sorted(times):
                    raise ValueError("Synthetic cycle memberships are non-disjoint or incomplete")
                groups = [verify_cycle(reset, cycle, budget, times, target if g == designated else [],
                                       residues, rng, lib, deadline)
                          for g, (cycle, budget) in enumerate(zip(cycles[-2:], budgets, strict=True))]
                result["rows"].append({"ceilings": [10, *budgets], "generation_draws": draw,
                                       "designated_length": LENGTHS[designated],
                                       "designated_labels": sorted(target), "time_sets_sha256": times_digest(times),
                                       "designated_triples_at_tighter_ceiling": 4,
                                       "quartet_exact_minimum": budgets[designated], "groups": groups})
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    finish("full_controls", result, start, wall)


if __name__ == "__main__":
    main()
