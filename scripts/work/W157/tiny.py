"""Finite permutation oracles for the capacity and overlap prunes."""

from collections import Counter, defaultdict
from itertools import permutations, product
import random

import hold_length_group_bound as grouped
from screen import Offsets, allocation_masks, match, matching, offsets_for_group


def cycle_decomposition(base):
    unused = set(range(len(base)))
    cycles = []
    while unused:
        start = min(unused)
        current = start
        cycle = []
        while current in unused:
            cycle.append(current)
            unused.remove(current)
            current = base[current]
        if current != start:
            raise ValueError("Nonpermutation in exact oracle")
        cycles.append(cycle)
    return cycles


def exact_profiles(times, designated, partitions):
    """Enumerate all bases once; record present support by true designation."""
    profiles = {partition: defaultdict(set) for partition in partitions}
    sizes = Counter()
    for base in permutations(times):
        cycles = cycle_decomposition(base)
        partition = tuple(sorted(map(len, cycles)))
        if partition not in profiles:
            continue
        sizes[partition] += 1
        length_groups = sorted(set(partition))
        support = dict.fromkeys(length_groups, 0)
        owner = {}
        for cycle in cycles:
            length = len(cycle)
            # Advance directly along the actual cycle, counting distinct literal code slots.
            code = {cycle[(pos + t) % length] for pos, label in enumerate(cycle) for t in times[label]}
            support[length] += len(code)
            owner.update((label, length_groups.index(length)) for label in cycle)
        profiles[partition][tuple(owner[x] for x in designated)].add(tuple(support.values()))
    return profiles, sizes


def audit_case(times, partitions):
    _, tables, meta = grouped.tables(times, 4)
    designated = meta["designated"]
    profiles, sizes = exact_profiles(times, designated, partitions)
    totals = Counter()
    for partition in partitions:
        length_counts = sorted(Counter(partition).items())
        capacities = [length * copies for length, copies in length_counts]
        # Corrected floors depend on the partition and assignment, not the tested ceilings.
        full_groups = [(length, copies, length * copies) for length, copies in length_counts]
        floors, _ = offsets_for_group(times, times, full_groups, tables, designated)
        exact = profiles[partition]
        for allocation in product(range(len(length_counts)), repeat=len(designated)):
            masks = allocation_masks(allocation, len(length_counts))
            predicted = [floors[i][mask] for i, mask in enumerate(masks)]
            fixed = dict(zip(designated, allocation))
            for budgets in product(*(range(capacity + 1) for capacity in capacities)):
                groups = [(length, copies, budget) for (length, copies), budget in zip(length_counts, budgets)]
                hall = matching(times, groups, fixed, times)
                possible = any(all(cost <= budget for cost, budget in zip(profile, budgets))
                               for profile in exact.get(allocation, ()))
                triple_ok = all(cost is not None and cost <= budget for cost, budget in zip(predicted, budgets))
                if possible and (hall["cut"] or not triple_ok):
                    raise ValueError("A tiny exact witness was pruned")
                totals["budget_allocation_rows"] += 1
                totals["exact_feasible_rows"] += possible
                totals["hall_rejections"] += hall["cut"] is not None
                totals["moment_rejections"] += not triple_ok
    return {"bases_by_partition": {str(key): sizes[key] for key in partitions}, **totals}


def controls():
    rng = random.Random(1576)
    rows = []
    partitions_by_size = {6: ((2, 4), (1, 2, 3)), 8: ((2, 6), (2, 2, 4))}
    for size, partitions in partitions_by_size.items():
        menus = [
            {x: {x % 4, (x + 2) % 7} if x % 3 else set() for x in range(size)},
            {x: {t for t in range(13) if (t + x) % 5} for x in range(size)},
            {x: {0, 1} if x < 3 else set() for x in range(size)},
            {x: {t for t in range(13) if rng.randrange(3) == 0} for x in range(size)},
        ]
        for index, times in enumerate(menus):
            rows.append({"nonheld_slots": size, "menu": index, **audit_case(times, partitions)})
    strict = []
    for length in (4, 6, 8):
        times = {0: {0, 1}, 1: {0, 1}, 2: {0, 1}}
        data = Offsets(times, times, length, (0, 1, 2)).joint((0, 1, 2))
        old = grouped.moment(6, data["pair_sum"])
        new = grouped.moment(6, data["joint_max"])
        if (old, new, data["minimum_union"]) != (3, 4, 4):
            raise ValueError("Strict joint-offset witness absent")
        strict.append({"length": length, "old_floor": old, "new_floor": new, **data})

    empty = match({0: set(), 1: {0, 1}}, [1, 1])
    bottleneck = match({x: ({0, 1} if x < 3 else {2}) for x in range(6)}, [2, 2, 2])
    if empty != (None, {"groups": [], "capacity": 0, "labels": [0]}):
        raise ValueError("Empty-neighborhood control failed")
    # Three labels are forced to group 2, despite all groups having enough neighbors.
    if bottleneck != (None, {"groups": [2], "capacity": 2, "labels": [3, 4, 5]}):
        raise ValueError("Proper-subset Hall control failed")
    return {"exhaustive": rows, "strict_triples": strict, "empty_neighborhood": empty[1],
            "proper_subset_bottleneck": bottleneck[1]}
