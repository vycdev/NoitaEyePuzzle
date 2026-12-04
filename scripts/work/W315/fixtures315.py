"""Exhaustive small objectives, literal full-size transfers, and tamper checks."""

from itertools import combinations, permutations
import random
import struct

from frames import (BULK, HOLD, LENGTHS, PARTITION, inverse_trace, make_cycles,
                    placement_report, transfer_report, w251)
from native import Catalog, Entry, INT, Join, Model, U64

SEED = 31520261204


def uses(order, times):
    return {(position + tick) % len(order)
            for position, label in enumerate(order) for tick in times[label]}


def reference(times, p, q):
    labels = sorted(times)
    costs = {}
    for period in (p, q):
        for members in combinations(labels, period):
            first, *others = members
            costs[members] = min(len(uses((first, *tail), times)) for tail in permutations(others))
    return [(costs[a], costs[b]) for a in combinations(labels, p)
            for b in combinations(sorted(set(labels) - set(a)), q)]


def tiny_catalog_truth(times, model, cap):
    expected = set()
    for rank in range(model.anchors):
        anchor = model.labels[model.order[rank]]
        later = [model.labels[i] for i in model.order[rank + 1:]]
        for order in permutations(later, model.period - 1):
            required = uses((anchor, *order), times)
            if len(required) > cap:
                continue
            for pad in combinations(set(range(model.period)) - required, cap - len(required)):
                expected.add((sum(1 << x for x in set(pad) | required), rank))
    return expected


def tiny(native):
    rng = random.Random(SEED)
    thresholds = marginal_checks = positives = 0
    exact = []
    for case in range(12):
        p, q = (3, 4)
        times = {label: {rng.randrange(1, 16, 2)} for label in range(9)}
        if case % 3 == 2:
            for label, ticks in times.items():
                ticks.update(rng.sample(range(16), rng.randrange(4)))
        else:
            order = rng.sample(range(9), 9)
            cycles = (order[:2], order[2:5], order[5:])
            supports = ({0, 1}, {0, 1}, {0, 1} if case % 3 == 0 else {0, 2, 3})
            for cycle, bank in zip(cycles, supports, strict=True):
                for position, label in enumerate(cycle):
                    options = [tick for tick in range(16) if (position + tick) % len(cycle) in bank]
                    times[label] = {rng.choice([tick for tick in options if tick % 2])}
                    times[label].update(rng.sample(options, rng.randrange(3)))
        truth = reference(times, p, q)
        target = 2 + min(x + y for x, y in truth)
        seen = p + q + 2
        models = [Model(times, period) for period in (p, q)]
        catalog = {}
        for model in models:
            for cap in range(1, model.period + 1):
                cell = Catalog(model, Model(times, model.period), cap,
                               f"tiny_{case}_{model.period}_{cap}")
                while not cell.complete():
                    if not cell.advance(native, 1):
                        raise ValueError("Tiny exact catalog unexpectedly capped")
                expected = tiny_catalog_truth(times, model, cap)
                if len(cell.supports) != len(expected) or set(cell.supports) != expected:
                    raise ValueError("Marginal enumeration differs from exhaustive origins")
                marginal_checks += 1
                catalog[model.period, cap] = cell
        for a in range(1, p + 1):
            for b in range(1, q + 1):
                first, second = catalog[p, a], catalog[q, b]
                joined = Join()
                order = (joined.advance(native, first, second, 2)
                         if first.supports and second.supports else None)
                expected = any(x <= a and y <= b for x, y in truth)
                if bool(order) != expected or (order is None and first.supports
                                                and second.supports and not joined.complete):
                    raise ValueError("Coupled exact count disagrees with permutations")
                if order:
                    positives += 1
                    if (len(set(order)) != p + q or len(uses(order[:p], times)) > a
                            or len(uses(order[p:], times)) > b):
                        raise ValueError("Tiny joint witness violates its caps")
                    seen = min(seen, 2 + len(uses(order[:p], times)) + len(uses(order[p:], times)))
                thresholds += 1
        if seen != target:
            raise ValueError("Tiny attained optimum differs from the independent one")
        exact.append(target)
    return {"exact_optima": exact, "marginal_catalogs": marginal_checks,
            "coupled_thresholds": thresholds, "positive_thresholds": positives}


def full_fixture(seed, conflict):
    rng = random.Random(seed)
    labels = [i for i in range(83) if i != HOLD]
    rng.shuffle(labels)
    cycles = make_cycles(labels[10:], PARTITION, labels)
    caps = (2, 2, 2, 2, 2, 6, 7)
    support = [set(rng.sample(cycle, cap)) for cycle, cap in zip(cycles, caps, strict=True)]
    allocated = set().union(*support)
    scripts = [[None] * length for length in LENGTHS]
    # At a given tick a normalized label corresponds to one physical address.
    def address(label, tick):
        cycle = next(cycle for cycle in cycles if label in cycle)
        return cycle[(cycle.index(label) + tick) % len(cycle)]

    for label in sorted(labels):
        available = [(panel, tick) for panel in range(8)
                     for tick in range(1, len(scripts[panel]), 2)
                     if scripts[panel][tick] is None and address(label, tick) in allocated]
        panel, tick = rng.choice(available)
        scripts[panel][tick] = address(label, tick)
    if conflict:
        for tick in range(88):
            scripts[-1][tick] = address(tick % 11 if HOLD > 11 else labels[tick % 11], tick)
    for tape in scripts:
        for tick, site in enumerate(tape):
            if site is None:
                tape[tick] = rng.choice(sorted(allocated))
    # Emit by tracking the physical address occupied by each card.
    destination = {a: b for cycle in cycles
                   for a, b in zip(cycle, cycle[1:] + cycle[:1], strict=True)}
    destination[HOLD] = HOLD
    panels = []
    for tape in scripts:
        places = list(range(83))
        body = []
        for site in tape:
            card = places.index(site)
            previous = places.index(HOLD)
            body.append(card)
            places[card], places[previous] = HOLD, site
            places = [destination[x] for x in places]
        panels.append(body)
    first = (*w251.literal_trace(panels, HOLD, 83), panels)
    second = inverse_trace(panels, HOLD, 83)
    if first != second or not all(any(t % 2 for t in values) for values in
                                  w251.literal_trace(panels[:-1], HOLD, 83)[0].values()):
        raise ValueError("Synthetic framed demand disagrees")
    return cycles, support, first, second


def seed_entries(cycles, banks, models):
    answer = []
    for period_index, model in enumerate(models, -2):
        cycle, bank = cycles[period_index], banks[period_index]
        rank = next(i for i, index in enumerate(model.order)
                    if model.labels[index] in cycle)
        anchor = cycle.index(model.anchor_label(rank))
        mask = sum(1 << ((offset - anchor) % len(cycle))
                   for offset, label in enumerate(cycle) if label in bank)
        answer.append((Entry * 1)(Entry(mask, rank)))
    return answer


def transfers(native):
    result = []
    for ordinal in range(4):
        conflict = ordinal % 2 == 1
        cycles, banks, first, second = full_fixture(SEED + ordinal, conflict)
        replay = transfer_report(cycles, first, second)
        old = replay["base"]["total"]
        used = replay["joint"]["total"]
        if (old, replay["base"]["events"], replay["appended"]["events"]) != (23, 906, 112):
            raise ValueError("Full-size transfer baseline differs")
        if conflict == (old == used):
            raise ValueError("Known compatible/conflicting extension disagrees")
        times = first[0]
        p, q = [Model(times, period) for period in PARTITION[-2:]]
        lb = [label for label, ticks in times.items()
              if len({t % p.period for t in ticks}) > 6 and
              len({t % q.period for t in ticks}) > 7]
        answer = None
        if not conflict:
            left, right = seed_entries(cycles, banks, (p, q))
            stats, order = (U64 * 5)(), (INT * 72)()
            answer = native.pair(p.period, q.period, len(p.labels), p.native_bits,
                                 q.native_bits, p.native_order, q.native_order,
                                 left, 1, right, 1, 3.0, stats, order)
            if answer != 1 or stats[0] != 1:
                raise ValueError("Full-size disjoint completion did not find its witness")
            matched = make_cycles([p.labels[i] for i in order], PARTITION, times)
            if placement_report(matched, first, second)["total"] != 23:
                raise ValueError("Full-size matched witness failed physical re-emission")
        elif len(lb) < 11:
            raise ValueError("Conflict fails the all-placement width certificate")
        result.append({"seed": SEED + ordinal, "conflict": conflict, "base": old,
                       "extended": used, "events": [906, 112],
                       "labels_forced_out_of_both_caps": lb, "pair_witness": answer == 1})
    return result


def tamper(native):
    period = 3
    later = 2
    cap = 2
    demands = (U64 * later)(1, 1)
    args = (period, later, cap, demands, 1)
    primary = BULK / "tamper.proof"
    output = BULK / "tamper.support"
    stats = (U64 * 5)()
    if native.make(*args, 0, 350000, 5, stats, bytes(primary)) != 0:
        raise ValueError("Tamper fixture census capped")
    original = primary.read_bytes()
    checks = {}
    for name, raw, expected in (
        ("correct", original, 0), ("missing_tail", original[:-16], -3),
        ("false_hall", struct.pack("<QQ", 1, 2) + original[16:], -4),
        ("duplicate", original[:16] + original, -3), ("truncated", original[:-1], -2),
    ):
        primary.write_bytes(raw)
        checked = (U64 * 3)()
        status = native.check(*args, 0, 1, 5, checked, bytes(primary), bytes(output))
        if status != expected:
            raise ValueError(f"{name} produced code {status}, expected {expected}")
        checks[name] = status
    recovered = bytearray()
    cursor = 0
    for _ in range(2):
        limited = native.make(*args, cursor, 1, 5, stats, bytes(primary))
        if limited != -1 or stats[2] != 1:
            raise ValueError("One-record proof chunk did not stop at a verified boundary")
        recovered.extend(primary.read_bytes())
        checked = (U64 * 3)()
        if native.check(*args, cursor, 0, 5, checked, bytes(primary), bytes(output)) != 0:
            raise ValueError("The audit could not resume a proof chunk")
        cursor = checked[0]
    if bytes(recovered) != original or cursor != 2:
        raise ValueError("Concatenating resumed chunks did not reproduce the original proof")
    checks["resume_exact_cover"] = cursor
    primary.unlink()
    output.unlink()
    return checks
