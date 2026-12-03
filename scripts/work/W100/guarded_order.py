"""Isolate shared orientation while retaining W061's observed-member guard."""

import argparse
from bisect import bisect_left
from itertools import combinations, product
from time import perf_counter, process_time

from case_data import (
    NAMES, SEEDS, check_deadline, control_pair, csv_suffixes, json_digest, load_witness,
    physical_suffixes, repairs, restore, w061_modules, write_receipt,
)
from explicit import OrderMenu, cycle_window

W061_SCREEN = w061_modules()[1].screen


def rotated_first(order):
    if not order:
        return ()
    start = order.index(min(order))
    return order[start:] + order[:start]


def restricted(menu, index, active):
    return [tuple(label for label in order if label in active) for order in menu.orders[index]]


def and_masks(masks, full):
    for mask in masks:
        full &= mask
    return full


def with_w061(body, menu, deadline, cached=True):
    labels = sorted(menu.owner)
    rules = W061_SCREEN.BodyRules(body, labels, 0)
    pairs = W061_SCREEN.partition_pairs(menu.pools)
    repair_menu = [
        tuple(repair) if repair else None
        for repair in rules.candidates(rules.intersect(pairs, literal=True))
    ]
    repair_menu.sort(key=lambda option: option if option is not None else (-1, -1))
    active = set(body)
    restrictions = [restricted(menu, i, active) for i in range(len(menu.pools))]
    projections = menu.project(body)
    positions = [tuple(i for i, label in enumerate(body) if label in pool) for pool in menu.pools]

    def window_mask(pool, row):
        return union(
            column for column, order in zip(menu.columns[pool], restrictions[pool])
            if cycle_window(order, row)
        )

    if not cached:
        legal = {}
        for repair in repair_menu:
            check_deadline(deadline)
            rows = menu.project(tuple(label for label in restore(body, repair) if label in active))
            allowed = and_masks((window_mask(i, row) for i, row in enumerate(rows)), menu.every_order)
            assert allowed
            legal[repair] = allowed
        return legal

    unchanged = [window_mask(i, row) for i, row in enumerate(projections)]
    outside = [
        and_masks((*unchanged[:i], *unchanged[i + 1:]), menu.every_order)
        for i in range(len(menu.pools))
    ]
    legal = {}
    cache = {}
    for repair in repair_menu:
        check_deadline(deadline)
        if repair is None or repair[0] not in active:
            allowed = and_masks(unchanged, menu.every_order)
        else:
            label, gap = repair
            pool = menu.owner[label]
            row = projections[pool]
            rank = bisect_left(positions[pool], gap)
            key = (label, rank)
            if key not in cache:
                cache[key] = window_mask(pool, (*row[:rank], label, *row[rank:]))
            allowed = outside[pool] & cache[key]
        assert allowed
        legal[repair] = allowed
    return legal


def pairwise_signature(row, projected_orders, columns):
    for pair in combinations(sorted(set(row)), 2):
        tagged = [label for label in row if label in pair]
        if any(left == right for left, right in zip(tagged, tagged[1:])):
            return 0
    appearance = rotated_first(tuple(dict.fromkeys(row)))
    support = 0
    for order, column in zip(projected_orders, columns):
        if rotated_first(order) == appearance:
            support |= column
    assert support
    return support


def with_physical_pairs(body, menu, deadline):
    projected = menu.project(body)
    restrictions = [restricted(menu, i, set(row)) for i, row in enumerate(projected)]
    base = [
        pairwise_signature(row, restrictions[i], menu.columns[i])
        for i, row in enumerate(projected)
    ]
    outside = [and_masks((*base[:i], *base[i + 1:]), menu.every_order) for i in range(len(base))]
    legal, cached = {}, {}
    # Each rank counts observed occurrences in that pool strictly before the next glyph.
    ranks = [0] * len(base)
    rank_by_gap = [tuple(ranks)]
    for label in body:
        ranks[menu.owner[label]] += 1
        rank_by_gap.append(tuple(ranks))
    for repair in repairs(sorted(menu.owner), len(body)):
        check_deadline(deadline)
        if repair is None:
            mask = and_masks(base, menu.every_order)
        else:
            label, gap = repair
            pool = menu.owner[label]
            row = projected[pool]
            mask = outside[pool]
            if mask:
                if label not in row:
                    mask &= base[pool]
                else:
                    rank = rank_by_gap[gap][pool]
                    key = (label, rank)
                    if key not in cached:
                        added = (*row[:rank], label, *row[rank:])
                        cached[key] = pairwise_signature(added, restrictions[pool], menu.columns[pool])
                    mask &= cached[key]
        if mask:
            legal[repair] = mask
    return legal


def union(masks):
    result = 0
    for mask in masks:
        result |= mask
    return result


def count(mask):
    return bin(mask).count("1")


def replay_guarded(body, menu, repair, orders):
    active = set(body)
    observed = restore(body, repair)
    rotations = [tuple(label for label in order if label in active) for order in orders]
    emitted = []
    phase = [None] * len(rotations)
    for label in observed:
        if label not in active:
            continue
        index = menu.owner[label]
        order = rotations[index]
        if phase[index] is None:
            phase[index] = order.index(label)
        emitted.append(order[phase[index]])
        phase[index] = (phase[index] + 1) % len(order)
    assert tuple(emitted) == tuple(label for label in observed if label in active)
    if repair is not None and repair[0] in active:
        assert emitted.pop(repair[1]) == repair[0]
    assert tuple(emitted) == body
    return len(emitted)


def solve(bodies, menu, clamped, deadline, cached=True):
    primary = [with_w061(body, menu, deadline, cached) for body in bodies]
    replay = [with_physical_pairs(body, menu, deadline) for body in bodies]
    assert primary == replay
    support = [union(local.values()) for local in primary]
    fixed = [local.get(repair, 0) for local, repair in zip(primary, clamped)]
    result = {"local": [
        {
            "legal_repairs": len(local), "local_shared_orders": count(mask), "clamped_orders": count(fixed_mask),
            "repair_order_sha256": json_digest([(repair, hex(value)) for repair, value in local.items()]),
        }
        for local, mask, fixed_mask in zip(primary, support, fixed)
    ]}
    for mode, masks in (("free", support), ("clamped", fixed)):
        common = and_masks(masks, menu.every_order)
        result[mode] = {"shared_orders": count(common), "witnesses_replayed": 0}
        while common:
            check_deadline(deadline)
            bit = common & -common
            common ^= bit
            orders = menu.full_orders(bit.bit_length() - 1)
            for body, local, repair in zip(bodies, primary, clamped):
                chosen = repair if mode == "clamped" else next(key for key, mask in local.items() if mask & bit)
                replay_guarded(body, menu, chosen, orders)
            result[mode]["witnesses_replayed"] += 1
    return result, support, fixed


def minimal_conflicts(support, full):
    first = []
    tested = 0
    for size in range(1, len(support) + 1):
        for subset in combinations(range(len(support)), size):
            tested += 1
            if not and_masks((support[i] for i in subset), full):
                if not first or size == len(first[0]):
                    first.append(subset)
    return {"tested_subsets": tested, "smallest_conflicts": [[NAMES[i] for i in row] for row in first]}


def per_pool_conflicts(support, menu):
    result = []
    for index, (pool, columns) in enumerate(zip(menu.pools, menu.columns)):
        possible = [sum(1 << i for i, column in enumerate(columns) if mask & column) for mask in support]
        full = (1 << len(columns)) - 1
        if not and_masks(possible, full):
            result.append({
                "index": index, "pool": pool, "orders": menu.orders[index],
                "per_body_order_indices": [[i for i in range(len(columns)) if mask & (1 << i)] for mask in possible],
                **minimal_conflicts(possible, full),
            })
    return result


def control_checks(menu, deadline, cached):
    tiny_menu = OrderMenu(((0, 1, 2),))
    words = [word for length in range(6) for word in product(range(3), repeat=length)]
    supports = {}
    cells = 0
    for word in words:
        primary = with_w061(word, tiny_menu, deadline, cached)
        assert primary == with_physical_pairs(word, tiny_menu, deadline)
        supports[word] = union(primary.values())
        for repair in repairs(range(3), len(word)):
            active = set(word)
            repaired = tuple(label for label in restore(word, repair) if label in active)
            exact = tuple(
                number for number, order in enumerate(tiny_menu.orders[0])
                if cycle_window(tuple(label for label in order if label in active), repaired)
            )
            range_mask = sum(1 << index for index in exact)
            assert primary.get(repair, 0) == range_mask
            cells += 1
    pairs_checked = 0
    small = [word for word in words if len(word) <= 3]
    for a, b in product(small, repeat=2):
        common = supports[a] & supports[b]
        for index in range(len(tiny_menu.products)):
            bit = 1 << index
            assert bool(common & bit) == all(
                any(
                    cycle_window(
                        tuple(label for label in tiny_menu.full_orders(index)[0] if label in set(word)),
                        tuple(label for label in restore(word, option) if label in set(word)),
                    )
                    for option in repairs(range(3), len(word))
                )
                for word in (a, b)
            )
        pairs_checked += 1

    hand = (
        (((0, 1, 2, 0, 1, 2), (1, 2, 3, 1, 2, 3)), True),
        (((0, 1, 2, 0, 1, 2), (0, 2, 1, 0, 2, 1)), False),
        (((0, 1, 2, 0, 1, 2), (0, 1, 0, 1)), True),
        (((0, 2, 0, 2), (1, 3, 1, 3)), True),
    )
    for words, expected in hand:
        result, _, _ = solve(words, OrderMenu(((0, 1, 2, 3),)), (None, None), deadline, cached)
        assert bool(result["free"]["shared_orders"]) == expected

    packets = []
    for seed in SEEDS:
        for arm, packet in control_pair(menu.pools, seed).items():
            bodies, clamped, truth = zip(*packet)
            truth_cells = sum(replay_guarded(body, menu, repair, orders) for body, repair, orders in packet)
            result, _, _ = solve(bodies, menu, clamped, deadline, cached)
            assert all(local["clamped_orders"] for local in result["local"])
            if arm == "shared":
                assert result["free"]["shared_orders"] and result["clamped"]["shared_orders"]
            packets.append({"seed": seed, "arm": arm, "truth_cells": truth_cells, **result})
    return {"tiny_repairs": cells, "tiny_ordered_pairs": pairs_checked, "hand_cases": len(hand), "packets": packets}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", action="store_true", help="reproduce the initial uncached attempt")
    cached = not parser.parse_args().direct
    start, wall = process_time(), perf_counter()
    cap = 35 if cached else 45
    try:
        pools, clamped = load_witness()
        menu = OrderMenu(pools)
        controls = control_checks(menu, start + cap, cached)
        bodies, _ = csv_suffixes()
        physical, _, _ = physical_suffixes()
        assert bodies == physical
        result, free, fixed = solve(bodies, menu, clamped, start + cap, cached)
        result.update(status="complete", controls=controls, order_menu=len(menu.products), modes={
            name: {
                **minimal_conflicts(support, menu.every_order),
                "single_pool_conflicts": per_pool_conflicts(support, menu),
            }
            for name, support in (("free", free), ("clamped", fixed))
        })
    except TimeoutError:
        result = {"status": "capped"}
    result.update(cpu_cap=cap, cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    write_receipt("guarded_order_replay.json" if cached else "guarded_order.json", result)
    print(result["status"], {key: result[key] for key in ("free", "clamped") if key in result})


if __name__ == "__main__":
    main()
