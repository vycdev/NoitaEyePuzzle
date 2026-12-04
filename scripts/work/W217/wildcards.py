"""Check suffix certificates after discarding all reads of up to three ring sites."""

import json
import random
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from order_bound import signed_options
from trial import RESULTS, identity, load_inputs, protocol_hash
from walks import ARMS, SIGNS
from witnesses import allowed_cipher, combine, suffix_cells


LIMIT = 3


@lru_cache(None)
def deletions(total, limit=LIMIT):
    return tuple((sum(1 << position for position in group), size)
                 for size in range(limit + 1) for group in combinations(range(total), size))


def blockers(adjacency, options, opposite_size, neighbor_offset, center_bits, limit):
    """Return all minimal deletions that can undo one constraint group."""
    whole = ((1 << opposite_size) - 1,) * options
    neighbors = set().union(*(row.keys() for row in adjacency))
    by_neighbor = [(i, tuple(row.get(i, whole) for row in adjacency)) for i in sorted(neighbors)]
    repairs = set(center_bits)
    for ranks in product(range(options), repeat=len(adjacency)):
        failed = 0
        failures = 0
        for neighbor, allowed in by_neighbor:
            viable = whole[0]
            for table, rank in zip(allowed, ranks):
                viable &= table[rank]
            if not viable:
                failed |= 1 << (neighbor_offset + neighbor)
                failures += 1
                if failures > limit:
                    break
        else:
            if not failed:
                return (0,)
            repairs.add(failed)
    minimal = []
    for mask in sorted(repairs, key=lambda x: (bin(x).count("1"), x)):
        if not any(mask & prior == prior for prior in minimal):
            minimal.append(mask)
    return tuple(minimal)


def forward_tuple_masks(cells, ranks, signs, side, centers):
    by_neighbor = defaultdict(list)
    for cell in cells:
        center, neighbor = cell.slots(side)
        if center in centers:
            by_neighbor[neighbor].append((center, cell))
    choices = tuple(product(ranks[side], repeat=len(centers)))
    masks = {}
    for neighbor, constraints in by_neighbor.items():
        viable = 0
        for index, option in enumerate(choices):
            center_weights = dict(zip(centers, option))
            for other in ranks[1 - side]:
                for center, cell in constraints:
                    weight = center_weights[center]
                    a, b = signs if cell.lane == side else signs[::-1]
                    if cell.rank not in allowed_cipher(a * weight + b * other):
                        break
                else:
                    viable |= 1 << index
                    break
        masks[neighbor] = viable
    return masks, (1 << len(choices)) - 1


def remains_possible(mask, center_mask, neighbor_masks, full):
    if mask & center_mask:
        return True
    for neighbor_bit, still_viable in neighbor_masks:
        if not (mask & neighbor_bit):
            full &= still_viable
            if not full:
                return False
    return True


def check_mask_controls():
    rng = random.Random(217008)
    for test in range(96):
        sizes = (1 + test % 2, rng.randrange(1, 5))
        options = rng.randrange(2, 4)
        center_bits = tuple(1 << index for index in range(sizes[0]))
        full = (1 << options) - 1
        maps = tuple({i: tuple(rng.getrandbits(options) for _ in range(options))
                      for i in range(sizes[1])} for _ in range(sizes[0]))
        repairs = blockers(maps, options, options, sizes[0], center_bits, LIMIT)
        for mask, _ in deletions(sum(sizes)):
            brute = any(
                all(mask & (1 << j) or mask & (1 << (sizes[0] + i))
                    or maps[j][i][values[j]] & (1 << values[sizes[0] + i])
                    for j in range(sizes[0]) for i in range(sizes[1]))
                for values in product(range(options), repeat=sum(sizes))
            )
            expect = any(mask & bitset == bitset for bitset in repairs)
            center_mask = sum(center_bits)
            combinations_of_centers = tuple(product(range(options), repeat=sizes[0]))
            neighbors = [(1 << (sizes[0] + i), sum(
                1 << k for k, centers in enumerate(combinations_of_centers)
                if any(all(maps[j][i][center] & (1 << other) for j, center in enumerate(centers))
                       for other in range(options))
            )) for i in range(sizes[1])]
            # Deleting one of multiple centers invalidates that proof. Any remaining
            # single-center claim is tested separately in the main menu.
            if mask & center_mask:
                brute = True
            assert remains_possible(mask, center_mask, neighbors,
                                    (1 << len(combinations_of_centers)) - 1) == brute == expect
    unconstrained = blockers(({0: (full, full, full)[:options]},), options, options, 1, (1,), LIMIT)
    assert unconstrained == (0,)
    first = blockers(({0: (0, 0)},), 2, 2, 2, (1,), LIMIT)
    second = blockers(({1: (0, 0)},), 2, 2, 2, (2,), LIMIT)
    live = [(mask, count) for mask, count in deletions(4)
            if all(any(mask & repair == repair for repair in arm) for arm in (first, second))]
    assert min(count for _, count in live) == 2 and sum(count == 2 for _, count in live) == 4


def phases_for_arm(available, ranks, signs, lengths):
    proposals = []
    for side in (0, 1):
        centers = tuple(range(lengths[side]))
        maps = combine(available.values(), ranks, signs, side, centers)
        center_offset, neighbor_offset = (0, lengths[0]) if side == 0 else (lengths[0], 0)
        for width in (1, 2):
            for chosen in combinations(centers, width):
                center_bits = tuple(1 << (center_offset + site) for site in chosen)
                repairs = blockers(tuple(maps[site] for site in chosen), len(ranks[side]),
                                   len(ranks[1 - side]), neighbor_offset, center_bits, LIMIT)
                if repairs != (0,):
                    proposals.append((side, chosen, sum(center_bits), neighbor_offset, repairs))
    return sorted(proposals, key=lambda row: (len(row[4]), len(row[1]), row[0], row[1]))


def main():
    start = perf_counter()
    check_mask_controls()
    panels, chart = load_inputs()
    receipts, replayed_masks = [], 0
    for arm in ARMS:
        available = suffix_cells(panels, chart, arm)
        ranks, _ = signed_options(arm.words)
        lengths = tuple(map(len, arm.words))
        outer = ((1 << lengths[0]) - 1 if not arm.swapped
                 else ((1 << lengths[1]) - 1) << lengths[0])
        initial = deletions(sum(lengths))
        for signs in SIGNS:
            alive = initial
            groups = phases_for_arm(available, ranks, signs, lengths)
            used = []
            for side, centers, center_bits, neighbor_offset, repairs in groups:
                after = [(mask, size) for mask, size in alive if any(mask & r == r for r in repairs)]
                if len(after) < len(alive):
                    masks, full = forward_tuple_masks(available.values(), ranks, signs, side, centers)
                    by_neighbor = [(1 << (neighbor_offset + i), viable) for i, viable in masks.items()]
                    forward = [(mask, size) for mask, size in alive
                               if remains_possible(mask, center_bits, by_neighbor, full)]
                    assert after == forward
                    replayed_masks += len(alive)
                    used.append({"side": side, "centers": centers, "remaining": len(after)})
                alive = after
                if not alive:
                    break
            if alive:
                for side, centers, center_bits, neighbor_offset, _ in groups:
                    masks, full = forward_tuple_masks(available.values(), ranks, signs, side, centers)
                    by_neighbor = [(1 << (neighbor_offset + i), viable) for i, viable in masks.items()]
                    assert all(remains_possible(mask, center_bits, by_neighbor, full) for mask, _ in alive)
                    replayed_masks += len(alive)
            both = [sum(count == i for _, count in alive) for i in range(LIMIT + 1)]
            only_outer = [sum(count == i and mask & ~outer == 0 for mask, count in alive)
                          for i in range(LIMIT + 1)]
            receipts.append({"arm": arm.label, "signs": signs, "candidate_groups": len(groups),
                             "survivors": both, "outer_only": only_outer, "applied": used})
    payload = {"protocol_sha256": protocol_hash(
                   "### Follow-up 8 — Allow up to three misread ring positions"),
               "files": [identity(Path(__file__))], "control_cases": 96,
               "independently_replayed_masks": replayed_masks, "arms": receipts}
    path = RESULTS / "wildcards.json"
    path.write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    print(json.dumps({"wall_seconds": perf_counter() - start, "replayed_mask_checks": replayed_masks,
                      "arms_excluded": [sum(row["survivors"][i] == 0 for row in receipts)
                                        for i in range(LIMIT + 1)],
                      "outer_only_excluded": [sum(row["outer_only"][i] == 0 for row in receipts)
                                              for i in range(LIMIT + 1)]}))


if __name__ == "__main__":
    main()
