"""Find exactly how many missing draws can make the supplied circuits possible."""

import random
from bisect import bisect_left
from collections import Counter
from itertools import product
from time import perf_counter, process_time

from case_data import (
    CUTOFF, NAMES, SEEDS, check_deadline, control_pair, csv_suffixes, json_digest,
    load_witness, physical_suffixes, write_receipt,
)
from explicit import OrderMenu, cycle_window


def distance_table(body, menu, last_offset):
    """Charge each intervening draw to the left endpoint of its observed gap."""
    table = []
    for pool, orders in zip(menu.pools, menu.orders):
        positions = [(i, label) for i, label in enumerate(body) if label in pool]
        curves = []
        for order in orders:
            rank = {label: i for i, label in enumerate(order)}
            charges = [0] * len(body)
            for (left, first), (_, second) in zip(positions, positions[1:]):
                charges[left] = (rank[second] - rank[first] - 1) % len(order)
            for i in reversed(range(len(charges) - 1)):
                charges[i] += charges[i + 1]
            curves.append(tuple(charges[:last_offset + 1]))
        table.append(tuple(curves))
    return tuple(table)


def walk_between(left, right, order):
    cursor = order.index(left)
    hidden = []
    while True:
        cursor = (cursor + 1) % len(order)
        if order[cursor] == right:
            return hidden
        hidden.append(order[cursor])


def walking_table(body, menu, last_offset):
    """Independently advance a pool cursor until each next observed glyph."""
    events = [[] for _ in menu.pools]
    for position, glyph in enumerate(body):
        events[menu.owner[glyph]].append((position, glyph))
    table = []
    for pool, orders in enumerate(menu.orders):
        curves = []
        for order in orders:
            starts = []
            losses = []
            for (left, first), (_, second) in zip(events[pool], events[pool][1:]):
                starts.append(left)
                losses.append(len(walk_between(first, second, order)))
            curves.append(tuple(
                sum(losses[bisect_left(starts, offset):])
                for offset in range(last_offset + 1)
            ))
        table.append(tuple(curves))
    return tuple(table)


def body_cost(row, assignment, offset):
    return sum(curves[index][offset] for curves, index in zip(row, assignment))


def local_cost(row, offset):
    return sum(min(curve[offset] for curve in curves) for curves in row)


def first_eligible(score, last_offset):
    if score(last_offset) > 1:
        return None
    left, right = 0, last_offset
    while left < right:
        middle = (left + right) // 2
        if score(middle) <= 1:
            right = middle
        else:
            left = middle + 1
    assert score(left) <= 1 and (left == 0 or score(left - 1) > 1)
    return left


def replay_completed_stream(body, menu, assignment):
    """Emit every missing draw; deleting marked emissions must restore the body."""
    orders = menu.full_orders(assignment)
    previous = [None] * len(orders)
    emitted, deleted = [], []
    for glyph in body:
        pool = menu.owner[glyph]
        if previous[pool] is not None:
            for hidden in walk_between(previous[pool], glyph, orders[pool]):
                deleted.append(len(emitted))
                emitted.append(hidden)
        emitted.append(glyph)
        previous[pool] = glyph
    delete_set = set(deleted)
    assert tuple(glyph for i, glyph in enumerate(emitted) if i not in delete_set) == body
    projected = menu.project(emitted)
    assert all(cycle_window(order, word) for order, word in zip(orders, projected))
    return {"draws": len(emitted), "deleted": len(deleted), "deletion_sha256": json_digest(deleted),
            "repaired_stream_sha256": json_digest(emitted)}


def blocked_fragments(bodies, cells, menu, tables):
    proofs = []
    for name, body, triangles, row in zip(NAMES, bodies, cells, tables):
        fragments = []
        for index, (pool, curves) in enumerate(zip(menu.pools, row)):
            if not min(curve[0] for curve in curves):
                continue
            indices = [position for position, label in enumerate(body) if label in pool]
            for width in range(2, len(indices) + 1):
                for start in range(len(indices) + 1 - width):
                    fragment = indices[start:start + width]
                    observed = tuple(body[position] for position in fragment)
                    if not any(cycle_window(order, observed) for order in menu.orders[index]):
                        physical = [triangles[position] for position in fragment]
                        assert [value["value"] for value in physical] == list(observed)
                        assert [value["index"] for value in physical] == [CUTOFF + pos + 1 for pos in fragment]
                        fragments.append({
                            "pool_index": index, "pool": pool, "projection": observed,
                            "body_offsets": [CUTOFF + pos for pos in fragment],
                            "physical_cells": [value["coordinates"] for value in physical],
                        })
                        break
                else:
                    continue
                break
            if len(fragments) == 2:
                break
        assert len(fragments) == 2
        proofs.append({"body": name, "disjoint_bad_fragments": fragments})
    return proofs


def evaluate(tables, menu, last_offset, deadline):
    local_min = [local_cost(row, 0) for row in tables]
    best_local_trim = first_eligible(lambda offset: max(local_cost(row, offset) for row in tables), last_offset)
    maxima, totals, eligible = Counter(), Counter(), Counter()
    costs = []
    for assignment in menu.products:
        check_deadline(deadline)
        values = tuple(body_cost(row, assignment, 0) for row in tables)
        first = first_eligible(
            lambda offset: max(body_cost(row, assignment, offset) for row in tables),
            last_offset,
        )
        maxima[max(values)] += 1
        totals[sum(values)] += 1
        if first is not None:
            eligible[first] += 1
        costs.append((values, first))
    minimax_id = min(range(len(costs)), key=lambda index: (max(costs[index][0]), index))
    total_id = min(range(len(costs)), key=lambda index: (sum(costs[index][0]), index))
    if eligible:
        earliest = min(eligible)
        earliest_id = next(index for index, (_, offset) in enumerate(costs) if offset == earliest)
    else:
        earliest, earliest_id = None, None
    return {
        "body_minima": local_min,
        "shared_max_loss": {"minimum": min(maxima), "minimizers": maxima[min(maxima)], "order_id": minimax_id},
        "shared_total_loss": {"minimum": min(totals), "minimizers": totals[min(totals)], "order_id": total_id},
        "shared_one_loss_cutoff": {
            "earliest": None if earliest is None else CUTOFF + earliest,
            "order_id": earliest_id, "minimizers": 0 if earliest is None else eligible[earliest],
        },
        "body_specific_one_loss_cutoff": None if best_local_trim is None else CUTOFF + best_local_trim,
        "first_compatible_orders_by_cutoff": {CUTOFF + offset: eligible[offset] for offset in sorted(eligible)},
        "max_loss_histogram": dict(sorted(maxima.items())),
        "total_loss_histogram": dict(sorted(totals.items())),
        "order_cost_sha256": json_digest(costs),
    }


def paired_controls(menu, deadline):
    packets = []
    for seed in SEEDS:
        for arm, packet in control_pair(menu.pools, seed).items():
            bodies, _, orders = zip(*packet)
            tables = [distance_table(body, menu, 0) for body in bodies]
            assert tables == [walking_table(body, menu, 0) for body in bodies]
            true_cost = [body_cost(row, tuple(options.index(order) for options, order in zip(menu.orders, actual)), 0)
                         for row, actual in zip(tables, orders)]
            assert max(true_cost) <= 1
            score = evaluate(tables, menu, 0, deadline)
            if arm == "shared":
                assert score["shared_max_loss"]["minimum"] <= 1
            packets.append({"seed": seed, "arm": arm, "true_order_cost": true_cost,
                            "body_minima": score["body_minima"], "min_max": score["shared_max_loss"]["minimum"],
                            "min_total": score["shared_total_loss"]["minimum"]})
    return packets


def tiny_controls():
    menu = OrderMenu(((0, 1, 2),))
    tested = 0
    for length in range(5):
        for word in product(range(3), repeat=length):
            curve = distance_table(word, menu, 0)[0] if word else ((0,), (0,))
            for index, order in enumerate(menu.orders[0]):
                found = None
                for count in range(length, 3 * length + 1):
                    for phase in range(len(order)):
                        emitted = (order * (count + 1))[phase:phase + count]
                        stream = iter(emitted)
                        if all(any(glyph == wanted for glyph in stream) for wanted in word):
                            found = count - length
                            break
                    if found is not None:
                        break
                assert found == curve[index][0]
                tested += 1
    return tested


def null_penalties(bodies, menu, tables, observed, deadline):
    rng = random.Random(100201)
    results = []
    baseline = sum(local_cost(row, 0) for row in tables)
    for sample in range(399):
        check_deadline(deadline)
        totals = [[0] * len(orders) for orders in menu.orders]
        for body, row in zip(bodies, tables):
            mapping = {}
            for pool, orders, curves, acc in zip(menu.pools, menu.orders, row, totals):
                mapping.update(zip(pool, rng.sample(pool, len(pool))))
                for source, curve in zip(orders, curves):
                    target = tuple(mapping[label] for label in source)
                    anchor = target.index(min(target))
                    canonical = target[anchor:] + target[:anchor]
                    acc[orders.index(canonical)] += curve[0]
                if sample < 8:
                    renamed_values = iter(tuple(mapping[label] for label in order) for order in orders)
                    for renamed, curve in zip(renamed_values, curves):
                        renamed_row = tuple(mapping[label] for label in body if label in pool)
                        worked = sum(
                            len(walk_between(first, second, renamed))
                            for first, second in zip(renamed_row, renamed_row[1:])
                        )
                        assert worked == curve[0]
            if sample < 8:
                renamed = tuple(mapping[label] for label in body)
                assert tuple(menu.owner[label] for label in renamed) == tuple(menu.owner[label] for label in body)
                assert local_cost(distance_table(renamed, menu, 0), 0) == local_cost(row, 0)
        results.append(sum(map(min, totals)) - baseline)
    at_most = sum(value <= observed for value in results)
    return {"seed": 100201, "controls": len(results), "first_packets_replayed": 8,
            "observed_penalty": observed, "at_most_observed": at_most,
            "inclusive_lower_rank": (1 + at_most) / (1 + len(results)),
            "penalty_histogram": dict(sorted(Counter(results).items()))}


def main():
    start, wall = process_time(), perf_counter()
    cap = 40
    deadline = start + cap
    try:
        pools, _ = load_witness()
        menu = OrderMenu(pools)
        tiny = tiny_controls()
        packets = paired_controls(menu, deadline)
        bodies, _ = csv_suffixes()
        physical, cells, _ = physical_suffixes()
        assert bodies == physical
        last_offset = min(map(len, bodies)) - 1
        tables = [distance_table(body, menu, last_offset) for body in bodies]
        replay = [walking_table(body, menu, last_offset) for body in physical]
        assert tables == replay
        result = evaluate(tables, menu, last_offset, deadline)
        for name in ("shared_max_loss", "shared_total_loss", "shared_one_loss_cutoff"):
            record = result[name]
            if record["order_id"] is None:
                continue
            offset = record.get("earliest", CUTOFF) - CUTOFF
            index = record["order_id"]
            record["body_emission_replays"] = [
                replay_completed_stream(body[offset:], menu, index) for body in physical
            ]
            assert [row["deleted"] for row in record["body_emission_replays"]] == [
                body_cost(row, menu.products[index], offset) for row in tables
            ]
        penalty = result["shared_total_loss"]["minimum"] - sum(result["body_minima"])
        result.update(
            status="complete", controls={"tiny_emitted_runs": tiny, "packets": packets},
            cutoffs=[CUTOFF, CUTOFF + last_offset], order_menu=len(menu.products),
            replayed_cost_cells=sum(len(pool) * (last_offset + 1) for row in tables for pool in row),
            physical_proofs=blocked_fragments(physical, cells, menu, replay),
            matched_null=null_penalties(physical, menu, tables, penalty, deadline),
        )
    except TimeoutError:
        result = {"status": "capped"}
    result.update(cpu_cap=cap, cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    write_receipt("loss_budget.json", result)
    print(result["status"], {key: result[key] for key in ("body_minima", "shared_max_loss") if key in result})


if __name__ == "__main__":
    main()
