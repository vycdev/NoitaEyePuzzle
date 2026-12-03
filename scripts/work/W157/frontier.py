"""Same-partition capacity frontier with an exact short-cycle projection."""

from collections import Counter
import hashlib
from itertools import permutations, product
import json
from pathlib import Path
import random
import resource
import time

import screen
from screen import BODY_NAMES, GROUPS, Offsets, OUTPUT, SUFFIX_LENGTHS, grouped, match, normalize, physical_step
from tiny import cycle_decomposition
import review

CPU_CAP = 300
SEED = 15720261204


def group_hall(capacities, candidates, labels):
    """Count restricted labels and independently check the reverse Hall condition."""
    full = (1 << len(candidates)) - 1
    neighborhoods = Counter(
        sum(1 << i for i, group in enumerate(candidates) if label in group)
        for label in labels
    )
    left_cut = None
    right_cut = None
    for side in range(full + 1):
        cap = sum(cap for i, cap in enumerate(capacities) if side >> i & 1)
        confined = sum(count for mask, count in neighborhoods.items() if mask & ~side == 0)
        if confined > cap and left_cut is None:
            left_cut = (side, confined, cap)

        union = set()
        for i, group in enumerate(candidates):
            if side >> i & 1:
                union.update(group)
        if len(union) < cap and right_cut is None:
            right_cut = (side, len(union), cap)
    if (left_cut is None) != (right_cut is None):
        raise ValueError("Forward and reverse Hall checks differ")
    return left_cut, right_cut


class Geometry:
    def __init__(self, times, lengths, short_copies):
        self.labels = tuple(sorted(times))
        self.lengths = lengths
        self.short_copies = short_copies
        self.even = {label for label, ticks in times.items() if ticks and all(t % 2 == 0 for t in ticks)}
        self.odd = {label for label, ticks in times.items() if ticks and all(t % 2 == 1 for t in ticks)}
        self.allowed = {}
        for length in (2, *lengths):
            sizes = {label: len({t % length for t in ticks}) for label, ticks in times.items()}
            self.allowed[length] = [
                {label for label, size in sizes.items() if size <= threshold}
                for threshold in range(length + 1)
            ]
        if not all(times.values()):
            raise ValueError("Exact parity projection requires every label to be observed")

    def graph(self, budgets, parity):
        short, *long = budgets
        long_edges = [self.allowed[length][ceiling] for length, ceiling in zip(self.lengths, long)]
        short_slots = 2 * self.short_copies
        if not parity:
            return [short_slots, *self.lengths], [self.allowed[2][min(short, 2)], *long_edges]
        need = short_slots - short
        if not 0 <= need <= self.short_copies:
            raise ValueError("Short ceiling outside exact parity domain")
        return [need, need, short_slots - 2 * need, *self.lengths], [
            self.even, self.odd, set(self.labels), *long_edges,
        ]

    def grade(self, budgets, parity):
        capacities, candidates = self.graph(budgets, parity)
        return group_hall(capacities, candidates, self.labels)

    def verify_witness(self, budgets, parity):
        capacities, candidates = self.graph(budgets, parity)
        allowed = {label: {i for i, group in enumerate(candidates) if label in group} for label in self.labels}
        assignment, cut = match(allowed, capacities)
        if cut is not None or not assignment:
            raise ValueError("Minimum ceiling lacks a matching")
        counts = Counter(assignment.values())
        if set(assignment) != set(self.labels) or any(
            counts[i] != cap for i, cap in enumerate(capacities)
        ) or any(label not in candidates[group] for label, group in assignment.items()):
            raise ValueError("Invalid minimum-ceiling assignment")
        if parity:
            paired = [sorted(label for label, g in assignment.items() if g == i) for i in (0, 1)]
            for a, b in zip(*paired):
                if a not in self.even or b not in self.odd:
                    raise ValueError("Parity witness cannot form the reserved pairs")
        return assignment


def scan(geometry, parity):
    short_copies = geometry.short_copies
    ranges = [
        range(short_copies if parity else 0, 2 * short_copies + 1),
        *(range(length + 1) for length in geometry.lengths),
    ]
    good, bad = [], []
    per_short = {}
    for budgets in product(*ranges):
        cut, reverse = geometry.grade(budgets, parity)
        row = per_short.setdefault(budgets[0], {"feasible": 0, "minimum_total": None, "minimum_budgets": []})
        if cut is not None:
            bad.append((budgets, cut, reverse))
            continue
        row["feasible"] += 1
        total = sum(budgets)
        if row["minimum_total"] is None or total < row["minimum_total"]:
            row.update(minimum_total=total, minimum_budgets=[budgets])
        elif total == row["minimum_total"]:
            row["minimum_budgets"].append(budgets)
        good.append(budgets)
    minimum = min(map(sum, good))
    witnesses = [(budgets, geometry.verify_witness(budgets, parity)) for budgets in good if sum(budgets) == minimum]
    return {
        "menu": len(good) + len(bad), "feasible": len(good), "minimum_total": minimum, "minimum_witnesses": witnesses,
        "ceilings_at_most_25": sum(sum(b) <= 25 for b in good),
        "frontier_by_short_ceiling": per_short,
        "independently_checked_cuts_below_minimum": [row for row in bad if sum(row[0]) < minimum],
    }


def tiny_parity():
    results = []
    rng = random.Random(SEED + 99)
    for count, copies in ((6, 1), (8, 2)):
        menus = [
            {x: {0, 2} if x < count - 2 else {1, 3} for x in range(count)},
            {x: {x, x + 1, x + 3} for x in range(count)},
            {x: set(rng.sample(range(11), 1 + x % 4)) for x in range(count)},
        ]
        for index, times in enumerate(menus):
            profiles = set()
            checked, selected = 0, 0
            partition = (2,) * copies + (4,)
            for base in permutations(times):
                cycles = cycle_decomposition(base)
                checked += 1
                if tuple(sorted(map(len, cycles))) != partition:
                    continue
                selected += 1
                short = 0
                long = None
                for cycle in cycles:
                    length = len(cycle)
                    if length == 4:
                        long = max(len(set(t % length for t in times[x])) for x in cycle)
                    else:
                        short += len({
                            cycle[(address + t) % length]
                            for address, x in enumerate(cycle) for t in times[x]
                        })
                profiles.add((short, long))
            geometry = Geometry(times, (4,), copies)
            rows = 0
            for budgets in product(range(copies, 2 * copies + 1), range(5)):
                possible = any(a <= budgets[0] and b <= budgets[1] for a, b in profiles)
                cut, _ = geometry.grade(budgets, True)
                if possible != (cut is None):
                    raise ValueError("Exact small parity projection disagrees")
                rows += 1
            results.append({
                "nonheld_slots": count, "case": index, "permutations": checked, "matching_partition": selected,
                "budget_rows": rows, "exact_projection_profiles": sorted(profiles),
            })
    return results


def targeted_sources(base, supports, targets, lead, rng):
    """Force the planted long-cycle triple route at supplied legal read sites."""
    support = set().union(*supports)
    target_codes = {label: set(rng.sample(sorted(supports[group]), 6)) for group, label in targets}
    power = list(range(len(base)))
    observed = [set() for _ in base]
    sources = [[lead] for _ in BODY_NAMES]
    for tick in range(max(SUFFIX_LENGTHS)):
        active_bodies = [i for i, length in enumerate(SUFFIX_LENGTHS) if tick < length]
        rng.shuffle(active_bodies)
        reserved = [label for label, codes in target_codes.items() if power[label] in codes]
        rng.shuffle(reserved)
        fillers = [label for label, code in enumerate(power) if code in support and label not in target_codes]
        rng.shuffle(fillers)
        fillers.sort(key=lambda label: len(observed[label]))
        selected = (reserved + fillers)[:len(active_bodies)]
        if len(selected) != len(active_bodies):
            raise ValueError("Insufficient planted support")
        for body, label in zip(active_bodies, selected):
            sources[body].append(power[label])
            observed[label].add(tick)
        power = [base[x] for x in power]
    return sources, observed


def calibrated_plant(rng, trial):
    size = 83
    hold = rng.randrange(size)
    ordered = [label for label in range(size) if label != hold]
    rng.shuffle(ordered)
    owner = {}
    base = list(range(size))
    supports, targets = [], []
    cursor = 0
    for group, (length, copies, budget) in enumerate(GROUPS):
        used = set()
        for copy in range(copies):
            cycle = ordered[cursor:cursor + length]
            cursor += length
            for x, y in zip(cycle, cycle[1:] + cycle[:1]):
                owner[x] = group
                base[x] = y
            count = length if copies > 1 and copy < copies - 1 else budget - len(used)
            used.update(rng.sample(cycle, count))
            if length > 2:
                targets.extend((group, x) for x in rng.sample(cycle, 3))
        supports.append(used)

    lead = rng.choice(sorted(set().union(*supports)))
    initial = base.copy()
    initial[lead], initial[hold] = initial[hold], initial[lead]
    sources, observed = targeted_sources(base, supports, targets, lead, rng)

    def encrypt(source):
        deck = initial
        encrypted = []
        for pos in source:
            card, deck = physical_step(deck, pos, base, hold)
            encrypted.append(card)
        return encrypted

    bodies = [[name, encrypt(source)] for name, source in zip(BODY_NAMES, sources)]
    first, post = physical_step(initial, lead, base, hold)
    if first != hold or post != list(range(size)):
        raise ValueError("Prefix reverse failed")
    replay_hold, times, frames = review.frame(bodies, size)
    if replay_hold != hold or times != {x: observed[x] for x in ordered} or not all(times.values()):
        raise ValueError("Targeted time sets failed independent frame replay")
    primary = normalize(bodies, size)
    if primary["frames"] != frames or primary["status"] != "APPLICABLE":
        raise ValueError("Inverse-position replay differs")
    inverse = [base.index(pos) for pos in range(size)]
    replays = 0
    for source, (_, encrypted), (_, frame) in zip(sources, bodies, frames):
        deck = initial.copy()
        for pos, card in zip(source, encrypted):
            if deck[pos] != card:
                raise ValueError("Independent pull-permutation encryption mismatch")
            deck[pos], deck[hold] = deck[hold], deck[pos]
            deck = [deck[j] for j in inverse]
            replays += 1
        for t, frame_label in enumerate(frame):
            pos = frame_label
            for _ in range(t):
                pos = base[pos]
            if pos != source[t + 1]:
                raise ValueError("Targeted supplied code recurrence failed")

    _, cells, meta = grouped.tables(times, 8)
    designated = meta["designated"]
    allocation = [owner[label] for label in designated]
    if min(allocation.count(i) for i in (1, 2)) < 3:
        raise ValueError("Targeted plant missed at least one triple")
    frozen = dict(zip(designated, allocation))
    if screen.matching(times, GROUPS, frozen, times)["cut"] is not None:
        raise ValueError("Targeted plant failed Hall")
    if Geometry(times, (35, 37), 5).grade((9, 8, 8), True)[0] is not None:
        raise ValueError("Targeted plant failed parity capacity")
    masks = screen.allocation_masks(allocation, 3)
    triples = []
    for group in (1, 2):
        length, _, budget = GROUPS[group]
        members = tuple(x for x in designated if owner[x] == group)
        correction = Offsets(times, times, length, designated).correction(members)
        old = cells[length][1][masks[group]]
        new = max(old, correction["corrected_moment"])
        if new > budget or any(row["minimum_union"] > budget for row in correction["triples"]):
            raise ValueError("Targeted plant rejected by same-cycle triple")
        triples.append({"length": length, "old_floor": old, "new_floor": new, **correction})
    return {"case": trial, "designated": designated, "allocation": allocation, "triples": triples, "replays": replays}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP, CPU_CAP))
    start_cpu, start_wall = time.process_time(), time.monotonic()
    screen.write("frontier_started", {
        "utc": screen.stamp(), "process_cpu_cap_seconds": CPU_CAP, "seed": SEED,
        "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    })
    tiny = tiny_parity()
    rng = random.Random(SEED)
    plants = [calibrated_plant(rng, trial) for trial in range(8)]
    screen.write("frontier_controls", {"utc": screen.stamp(), "tiny": tiny, "plants": plants})
    primary, times, _ = screen.eye_inputs()
    pinned = json.loads((OUTPUT / "primary.json").read_text())["normalization"]["time_sets_sha256"]
    if primary["time_sets_sha256"] != pinned:
        raise ValueError("Follow-up used different time sets")
    geometry = Geometry(times, (35, 37), 5)
    result = {
        "even_only": sorted(geometry.even), "odd_only": sorted(geometry.odd),
        "plain": scan(geometry, False), "parity": scan(geometry, True),
    }
    result.update(utc=screen.stamp(), cpu_seconds=time.process_time() - start_cpu,
                  wall_seconds=time.monotonic() - start_wall)
    screen.write("frontier", result)
    print(json.dumps({arm: {k: result[arm][k] for k in ("minimum_total", "menu", "feasible", "ceilings_at_most_25")}
                      for arm in ("plain", "parity")}))
    print("parity singleton counts", len(geometry.even), len(geometry.odd))


if __name__ == "__main__":
    main()
