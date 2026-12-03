"""Threshold decisions for five injective origins and an independent literal replay."""

from collections import Counter
from contextlib import ExitStack
import heapq
from itertools import combinations, permutations
from math import comb
import random
import resource
import sys
import time

from common import LENGTHS, MENU, SEED, digest, guard, load_native, placement, read, write

from audit import csv_times
from placement import BitOrbit, LiteralOrbit


class FiveOrbit:
    def __init__(self, ticks, length):
        self.length = length
        self.sizes = tuple(len({tick % length for tick in row}) for row in ticks)
        mask = (1 << length) - 1
        sets = [sum(1 << r for r in {tick % length for tick in row}) for row in ticks]
        self.rotated = [tuple(((bits << s) | (bits >> (length - s))) & mask
                              for s in range(length)) for bits in sets]

    def fits(self, labels, ceiling, deadline, leading=None):
        if leading is None:
            order = sorted(labels, key=lambda x: (-self.sizes[x], x))
        else:
            order = sorted(leading, key=lambda x: (-self.sizes[x], x))
            order.extend(x for x in labels if x not in leading)
        rotations = [self.rotated[x] for x in order]
        visits = 0

        def place(level, used, occupied):
            nonlocal visits
            visits += 1
            if visits % 1024 == 0:
                guard(deadline, "five-label bitset search CPU cap")
            if level == len(order):
                return ()
            for shift, placed in enumerate(rotations[level]):
                bit = 1 << shift
                if not occupied & bit and (used | placed).bit_count() <= ceiling:
                    suffix = place(level + 1, used | placed, occupied | bit)
                    if suffix is not None:
                        return (shift, *suffix)
            return None

        anchor = rotations[0][0]
        suffix = place(1, anchor, 1) if anchor.bit_count() <= ceiling else None
        if suffix is None:
            return None
        positions = dict(zip(order, (0, *suffix), strict=True))
        return tuple(positions[label] for label in labels)


def literal_five(orbit, labels, ceiling, deadline):
    """Anchor the highest label and form unions of actual residue sets."""
    order = labels[::-1]
    shifted = orbit.placed
    visits = 0

    def visit(level, occupied, sites):
        nonlocal visits
        visits += 1
        if visits % 1024 == 0:
            guard(deadline, "five-label literal replay CPU cap")
        if level == len(order):
            return occupied
        row = shifted[order[level]]
        for origin in range(1, orbit.length):
            if origin not in occupied:
                combined = sites.union(row[origin])
                if len(combined) <= ceiling:
                    result = visit(level + 1, (*occupied, origin), combined)
                    if result is not None:
                        return result
        return None

    anchor = shifted[order[0]][0]
    result = visit(1, (0,), anchor) if len(anchor) <= ceiling else None
    return None if result is None else result[::-1]


def control_packet(length, rng):
    hold = length
    physical = list(range(length))
    reset = list(range(length + 1))
    rng.shuffle(physical)
    rng.shuffle(reset)
    if reset[hold] != hold:
        where = reset.index(hold)
        reset[hold], reset[where] = reset[where], reset[hold]
    origins = {reset[site]: offset for offset, site in enumerate(physical)}
    origin_start, tick_start = rng.randrange(length), rng.randrange(length)
    targets = tuple(reset[physical[(origin_start + i) % length]] for i in range(5))
    filler = sorted(set(range(length)) - set(targets))
    support = {(origin_start + tick_start + i) % length for i in range(6)}
    expected = [set() for _ in physical]
    messages = []
    for wanted in targets:
        deck = reset.copy()
        frame = list(range(length + 1))
        ciphertext = []
        for t in range(length + 2):
            if t % length in {tick_start, (tick_start + 1) % length}:
                identity = wanted
            else:
                legal = [label for label in filler if (origins[label] + t) % length in support]
                identity = rng.choice(legal)
            offset = (origins[identity] + t) % length
            site = physical[offset]
            if offset not in support or deck[site] != frame[identity]:
                raise ValueError("Physical plant is outside the supplied schedule")
            ciphertext.append(deck[site])
            expected[identity].add(t)
            frame[identity], frame[hold] = frame[hold], frame[identity]
            deck[site], deck[hold] = deck[hold], deck[site]
            after = deck.copy()
            for src, dst in zip(physical, physical[1:] + physical[:1], strict=True):
                after[dst] = deck[src]
            deck = after
        messages.append(ciphertext)

    observed = [set() for _ in physical]
    for ciphertext in messages:
        frame = list(range(length + 1))
        for tick, card in enumerate(ciphertext):
            index = frame.index(card)
            if index == hold or (origins[index] + tick) % length not in support:
                raise ValueError("Independent rotating-frame replay found an illegal read")
            observed[index].add(tick)
            frame[index], frame[hold] = frame[hold], frame[index]
    if observed != expected:
        raise ValueError("Supplied-order physical and rotating-frame traces differ")
    return observed, tuple(sorted(targets)), origins, support, sum(map(len, messages))


def exact_by_permutations(literal, labels):
    return min(literal.measure(labels, (0, *rest))
               for rest in permutations(range(1, literal.length), len(labels) - 1))


def controls(library, deadline):
    rng = random.Random(SEED)
    result = []
    for length in (7, 8):
        events = comparisons = 0
        for _ in range(8):
            ticks, targets, origins, support, count = control_packet(length, rng)
            events += count
            literal = LiteralOrbit(ticks, length)
            bit_probe = FiveOrbit(ticks, length)
            supplied = tuple(origins[x] for x in targets)
            use = set().union(*(literal.placed[x][a] for x, a in zip(targets, supplied, strict=True)))
            if use != support or exact_by_permutations(literal, targets) != 6:
                raise ValueError("Supplied-order control has the wrong five-label minimum")
            with BitOrbit(ticks, length, library) as native:
                for quartet in combinations(targets, 4):
                    if native.fits(quartet, 5) is None or literal.exhaust(quartet, 5) is None:
                        raise ValueError("Capacity-tight negative is already broken by a quartet")
            mixed = [set(rng.sample(range(2 * length), rng.randrange(1, length)))
                     for _ in range(length)]
            for series, picks in ((ticks, [targets]),
                                  (mixed, list(combinations(range(length), 5))[:4])):
                literal = LiteralOrbit(series, length)
                bit_probe = FiveOrbit(series, length)
                for labels in picks:
                    minimum = exact_by_permutations(literal, labels)
                    for ceiling in (minimum - 1, minimum):
                        guard(deadline, "five-label control CPU cap")
                        main = bit_probe.fits(labels, ceiling, deadline)
                        replay = literal_five(literal, labels, ceiling, deadline)
                        for offsets in (main, replay):
                            if (offsets is not None) != (ceiling >= minimum):
                                raise ValueError("Five-label threshold differs from complete enumeration")
                            if offsets is not None and literal.measure(labels, offsets) > ceiling:
                                raise ValueError("Five-label control returned an invalid positive")
                        comparisons += 1
        result.append({"length": length, "physical_packets": 8, "physical_events": events,
                       "quartets_at_ceiling_5": 40, "exact_threshold_comparisons": comparisons})
    return result


def ranked_subsets(ticks, length, ceiling, deadline, library):
    all_labels = tuple(range(length))
    quartet_minima = {}
    with BitOrbit(ticks, length, library) as native:
        for i, labels in enumerate(combinations(all_labels, 4)):
            if i % 512 == 0:
                guard(deadline, "quartet ranking CPU cap")
            low = max(native.triple_min(part) for part in combinations(labels, 3))
            high = ceiling
            while low < high:
                mid = (low + high) // 2
                if native.fits(labels, mid) is not None:
                    high = mid
                else:
                    low = mid + 1
            quartet_minima[labels] = low

    def scored():
        for i, labels in enumerate(combinations(all_labels, 5)):
            if i % 512 == 0:
                guard(deadline, "five-menu sorting CPU cap")
            score = max(quartet_minima[q] for q in combinations(labels, 4))
            yield (-score, labels)

    selected = heapq.nsmallest(64, scored())
    return selected, quartet_minima


def replay_ranking(literal, selected, ceiling, deadline):
    """Build the decisive ranked prefix from literal high-quartet thresholds."""
    boundary = -selected[-1][0]
    scores = {}
    labels = set(range(literal.length))
    for i, quartet in enumerate(combinations(range(literal.length), 4)):
        if i % 128 == 0:
            guard(deadline, "literal rank reconstruction CPU cap")
        if literal.exhaust(quartet, boundary - 1) is not None:
            continue
        score = boundary
        while score < ceiling and literal.exhaust(quartet, score) is None:
            score += 1
        for extra in labels.difference(quartet):
            subset = tuple(sorted((*quartet, extra)))
            scores[subset] = max(score, scores.get(subset, 0))
    ranked = heapq.nsmallest(64, ((-score, subset) for subset, score in scores.items()))
    if ranked != selected:
        raise ValueError("Independent rank reconstruction changed selected five-label subsets")
    return boundary, len(scores)


def run():
    started, wall = time.process_time(), time.monotonic()
    qualification = read("qualification")
    deadline = started + 900 - qualification["five_cpu_seconds"]
    resource.setrlimit(resource.RLIMIT_CPU, (900, 900))
    survivors = [row for i in range(len(MENU)) if
                 (row := read(f"split_{i}"))["status"] == "FEASIBLE_QUARTET_PROJECTION"]
    if not survivors:
        return
    first = survivors[0]
    budgets = first["ceilings"][1:]
    _, times, _ = csv_times()
    results = []
    library = load_native()
    for members, length, ceiling in zip(first["witness"], LENGTHS, budgets, strict=True):
        series = [times[x] for x in members]
        literal = LiteralOrbit(series, length)
        native = FiveOrbit(series, length)
        group = {"length": length, "ceiling": ceiling, "rows": [],
                 "full_menu": comb(length, 5), "status": "UNKNOWN"}
        results.append(group)
        try:
            selected, minima = ranked_subsets(series, length, ceiling, deadline, library)
            boundary, checked = replay_ranking(literal, selected, ceiling, deadline)
            group.update(rank_boundary=boundary, scored_at_least_boundary=checked,
                         rank_quartets=len(minima), selected=[[members[x] for x in labels]
                                                             for _, labels in selected],
                         scoring_sha256=digest(selected))
            for neg_score, labels in selected:
                guard(deadline)
                leading = next(part for part in combinations(labels, 4) if minima[part] == -neg_score)
                main = native.fits(labels, ceiling, deadline, leading)
                if main is None:
                    if literal_five(literal, labels, ceiling, deadline) is not None:
                        raise ValueError("Literal replay found a five-label placement")
                    used = None
                else:
                    used = literal.measure(labels, main)
                    if used > ceiling:
                        raise ValueError("Five-label witness violates capacity")
                group["rows"].append({"labels": [members[x] for x in labels], "score": -neg_score,
                                      "origins": main, "union": used})
            guard(deadline)
            group.update(status="COMPLETE", failures=sum(row["origins"] is None for row in group["rows"]))
        except TimeoutError as error:
            group["reason"] = str(error)
    write("five", {"utc": placement.stamp(), "ceilings": first["ceilings"], "selected_split": first["split"],
                   "witness_sha256": digest(first["witness"]), "groups": results,
                   "cpu_seconds": time.process_time() - started, "wall_seconds": time.monotonic() - wall})


if __name__ == "__main__":
    if sys.argv[1:]:
        raise SystemExit("Run without arguments after the quartet split receipts exist")
    run()
