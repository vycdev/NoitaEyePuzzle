"""W173 primary menu, with qualification before Eye access."""

from itertools import combinations, permutations
import random
import resource
import time

from placement import (BitOrbit, BULK, LENGTHS, MENU, LiteralOrbit, OUTPUT, eye_inputs,
                       inspect_membership, load_native, sha, stamp, write)
import screen as w157
import review
from hold_normalized_screen import physical_step

SEED = 17320261203
CPU_CAP = 600


def tiny_orders(ticks, length):
    groups = {arity: tuple(combinations(range(length), arity)) for arity in (3, 4)}
    literal = LiteralOrbit(ticks, length)
    minima = {chosen: length for choices in groups.values() for chosen in choices}
    for tail in permutations(range(1, length)):
        origins = (0, *tail)
        shifted = tuple(literal.placed[label][origin] for label, origin in enumerate(origins))
        for (a, b, c) in groups[3]:
            used = len(shifted[a] | shifted[b] | shifted[c])
            minima[a, b, c] = min(minima[a, b, c], used)
        for (a, b, c, d) in groups[4]:
            used = len(shifted[a] | shifted[b] | shifted[c] | shifted[d])
            minima[a, b, c, d] = min(minima[a, b, c, d], used)
    return minima


def tiny_controls(library):
    rng = random.Random(SEED - 1)
    totals = {"schedules": 0, "triple_minima": 0, "quartet_thresholds": 0,
              "strict_interval_cases": 0}
    for length in range(4, 9):
        menu = [[{0, 1}] * length, [set(range(length))] * length]
        menu += [[{t for t in range(length * 2) if rng.randrange(8) < density}
                  for _ in range(length)] for density in (1, 2, 4, 6, 7) for _ in range(2)]
        for index, ticks in enumerate(menu):
            totals["schedules"] += 1
            truth = tiny_orders(ticks, length)
            if index == 0:
                if truth[0, 1, 2] != 4 or truth[0, 1, 2, 3] != min(length, 5):
                    raise ValueError("Tiny consecutive interval fixture does not have its claimed minima")
                totals["strict_interval_cases"] += length >= 5
            literal = LiteralOrbit(ticks, length)
            with BitOrbit(ticks, length, library) as native:
                for chosen, required in truth.items():
                    if len(chosen) == 3:
                        if native.triple_min(chosen) != required:
                            raise ValueError("Exact triple minimum disagrees with complete tiny orders")
                        totals["triple_minima"] += 1
                        continue
                    for budget in range(length + 1):
                        proposed = native.fits(chosen, budget)
                        if (proposed is not None) != (required <= budget):
                            raise ValueError("Quartet threshold disagrees with complete tiny orders")
                        literal.replay(chosen, budget, proposed)
                        totals["quartet_thresholds"] += 1
    return totals


def physical_control(rng, index, library):
    budgets = MENU[index // 8]
    cards = list(range(83))
    rng.shuffle(cards)
    hold, short, long_a, long_b = cards[0], cards[1:11], cards[11:46], cards[46:]
    long = (long_a, long_b)
    base = list(range(len(cards)))
    for cycle in [short[i:i + 2] for i in range(0, 10, 2)] + list(long):
        for before, after in zip(cycle, cycle[1:] + cycle[:1]):
            base[before] = after
    inverse = [base.index(pos) for pos in range(len(base))]
    supports = [set(cycle[:budget]) for cycle, budget in zip(long, budgets)]
    support = set(short).union(*supports)
    targets = [cycle[:4] for cycle in long]
    target_set = set().union(*targets)
    ticks_by_label = {label: set() for label in cards if label != hold}
    use_by_position = {pos: 0 for pos in support}
    lead = rng.choice(sorted(support))
    plain = [[lead] for _ in w157.BODY_NAMES]
    moving = list(range(len(cards)))
    for tick in range(max(w157.SUFFIX_LENGTHS)):
        active = [i for i, size in enumerate(w157.SUFFIX_LENGTHS) if tick < size]
        rng.shuffle(active)
        required = [x for group, budget in zip(targets, budgets) if tick < budget - 3 for x in group]
        fillers = [x for x in sorted(ticks_by_label) if x not in target_set and moving[x] in support]
        rng.shuffle(fillers)
        fillers.sort(key=lambda x: (use_by_position[moving[x]] != 0, len(ticks_by_label[x])))
        choices = required + fillers[:len(active) - len(required)]
        if len(choices) != len(active):
            raise ValueError("Control could not fill its active physical positions")
        for body, label in zip(active, choices):
            position = moving[label]
            use_by_position[position] += 1
            ticks_by_label[label].add(tick)
            plain[body].append(position)
        moving = [base[pos] for pos in moving]
    if not all(use_by_position.values()) or not all(ticks_by_label.values()):
        raise ValueError("Control did not exercise the whole support and membership")
    for group, budget in zip(targets, budgets):
        if any(ticks_by_label[x] != set(range(budget - 3)) for x in group):
            raise ValueError("Control target interval is wrong")

    initial = base.copy()
    initial[lead], initial[hold] = initial[hold], initial[lead]
    packets = []
    for name, actions in zip(w157.BODY_NAMES, plain):
        deck = initial.copy()
        emitted = []
        for position in actions:
            if position not in support:
                raise ValueError("Physical control left the legal support")
            emitted.append(deck[position])
            deck[position], deck[hold] = deck[hold], deck[position]
            deck = [deck[j] for j in inverse]
        packets.append([name, emitted])
        deck = initial.copy()
        for position, expected in zip(actions, emitted):
            actual, deck = physical_step(deck, position, base, hold)
            if actual != expected:
                raise ValueError("Independent physical deck replay differs")
    confirmed_hold, confirmed_ticks, frames = review.frame(packets, len(cards))
    if confirmed_hold != hold or confirmed_ticks != ticks_by_label:
        raise ValueError("Independent moving-frame normalization differs")
    for (_, selected), actions in zip(frames, plain):
        for tick, (label, position) in enumerate(zip(selected, actions[1:])):
            current = label
            for _ in range(tick):
                current = base[current]
            if current != position:
                raise ValueError("Replayed address disagrees with planted physical selector")
    for i in range(0, len(short), 2):
        cycle = short[i:i + 2]
        if {(j + tick) % 2 for j, x in enumerate(cycle) for tick in confirmed_ticks[x]} != {0, 1}:
            raise ValueError("Planted short cycle failed the two-position replay")

    long_rows = []
    for cycle, target, budget in zip(long, targets, budgets):
        length = len(cycle)
        by_origin = [confirmed_ticks[label] for label in cycle]
        literal = LiteralOrbit(by_origin, length)
        if literal.measure(tuple(range(length)), tuple(range(length))) != budget:
            raise ValueError("Planted whole-cycle support mismatch")
        target_indices = tuple(cycle.index(x) for x in target)
        subsets = rng.sample(list(combinations(range(length), 4)), 128)
        with BitOrbit(by_origin, length, library) as native:
            for chosen in subsets:
                if literal.measure(chosen, chosen) > budget:
                    raise ValueError("Sampled control subset violates supplied offsets")
                proposed = native.fits(chosen, budget)
                if proposed is None:
                    raise ValueError("Quartet solver rejected supplied control offsets")
                literal.replay(chosen, budget, proposed)
            tight = native.fits(target_indices, budget)
            if tight is None or tight[0] != budget or native.fits(target_indices, budget - 1) is not None:
                raise ValueError("Planted tight quartet did not have its predicted exact minimum")
            if any(native.triple_min(triple) != budget - 1 for triple in combinations(target_indices, 3)):
                raise ValueError("Adjacent-budget control lacks its strict quartet-only conflict")
            literal.replay(target_indices, budget, tight)
            literal.replay(target_indices, budget - 1, None)
        long_rows.append({"length": length, "budget": budget, "target_labels": target,
                          "quartet_minimum": tight[0], "triple_minimum": budget - 1,
                          "sampled_quartets": len(subsets)})
    return {"case": index, "hold": hold, "physical_events": sum(map(len, plain)), "long": long_rows}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP + 5, CPU_CAP + 5))
    started, wall = time.process_time(), time.monotonic()
    write(OUTPUT / "primary_started.json", {"utc": stamp(), "cpu_cap": CPU_CAP, "seed": SEED,
                                           "menu": MENU, "source_sha256": sha(__file__),
                                           "kernel_sha256": sha(BULK / "offsets.dylib")})
    library = load_native()
    tiny = tiny_controls(library)
    rng = random.Random(SEED)
    physical = [physical_control(rng, i, library) for i in range(16)]
    write(OUTPUT / "controls.json", {"utc": stamp(), "tiny": tiny, "physical": physical,
                                      "cpu_seconds": time.process_time() - started})
    print("qualification passed", tiny, flush=True)
    standard, times, cases = eye_inputs()
    slots = sorted(times)
    series = [times[label] for label in slots]
    rows = []
    for budgets, groups, old_checks in cases:
        verified = []
        for length, group, budget in zip(LENGTHS, groups, budgets):
            indices = tuple(slots.index(x) for x in group)
            literal = LiteralOrbit(series, length)
            with BitOrbit(series, length, library) as native:
                row = inspect_membership(native, literal, indices, budget, started + CPU_CAP)
                conflicts = row.pop("conflicts")
                row["conflicts"] = [[slots[i] for i in chosen] for chosen in conflicts]
                first = conflicts[0] if conflicts else None
                if first:
                    row["first_conflict_maximum_triple_minimum"] = max(
                        native.triple_min(triple) for triple in combinations(first, 3))
            verified.append({"length": length, "budget": budget, "membership": group, **row})
            print("cell", (10, *budgets), length, row["quartets"], len(row["conflicts"]), flush=True)
        rows.append({"budgets": (10, *budgets), "old_pair_and_triple_checks": old_checks,
                     "blocked": any(row["conflicts"] for row in verified), "groups": verified})
    write(OUTPUT / "primary.json", {"utc": stamp(), "frames": standard["suffix_lengths"],
                                    "hold": standard["hold"], "frames_sha256": standard["time_sets_sha256"],
                                    "rows": rows, "cpu_seconds": time.process_time() - started,
                                    "wall_seconds": time.monotonic() - wall})


if __name__ == "__main__":
    main()
