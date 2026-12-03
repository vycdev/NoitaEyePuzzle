"""Verify the exact phase-reset cost for the fixed 42-pool partition."""

import random
from bisect import bisect_right
from itertools import product
from time import perf_counter, process_time

from case_data import (
    LENGTHS, SEEDS, check_deadline, control_pair, csv_suffixes, json_digest, load_witness,
    physical_suffixes, pool_index, repairs, restore, write_receipt,
)
from explicit import OrderMenu, cycle_window
from loss_budget import walk_between


def transition_intervals(body, menu, stepwise):
    observed = [[] for _ in menu.pools]
    if stepwise:
        for i, label in enumerate(body):
            observed[menu.owner[label]].append((i, label))
    else:
        observed = [[(i, label) for i, label in enumerate(body) if label in pool] for pool in menu.pools]
    table = []
    for entries, orders in zip(observed, menu.orders):
        order_intervals = []
        for order in orders:
            rank = {label: i for i, label in enumerate(order)}
            failures = []
            for (left, first), (right, second) in zip(entries, entries[1:]):
                if stepwise:
                    loss = len(walk_between(first, second, order))
                else:
                    loss = (rank[second] - rank[first] - 1) % len(order)
                if loss:
                    failures.append((left + 1, right, loss))
            order_intervals.append(tuple(failures))
        table.append(tuple(order_intervals))
    return tuple(table)


def greedy_resets(intervals, allow_omission):
    ordered = sorted(intervals, key=lambda gap: gap[1])
    best = None
    omissions = (None, *(item for item in ordered if item[2] == 1)) if allow_omission else (None,)
    for omission in omissions:
        cuts = []
        for left, right, loss in ordered:
            if (left, right, loss) == omission:
                continue
            if not cuts or cuts[-1] < left:
                cuts.append(right)
        if best is None or len(cuts) < len(best[0]):
            best = (cuts, omission)
    return best


def disjoint_bound(intervals):
    ordered = sorted(intervals)
    starts = [item[0] for item in ordered]
    following = [bisect_right(starts, item[1]) for item in ordered]
    counts = []
    for ignored in (None, *(i for i, item in enumerate(ordered) if item[2] == 1)):
        dp = [0] * (len(ordered) + 1)
        for i in reversed(range(len(ordered))):
            dp[i] = dp[i + 1] if i == ignored else max(dp[i + 1], 1 + dp[following[i]])
        counts.append(dp[0])
    return counts[0], min(counts)


def intervals_at(table, key):
    return [edge for choices, order in zip(table, key) for edge in choices[order]]


def replay_resets(body, menu, orders, cuts, ignored):
    cursors = [None] * len(orders)
    boundaries = set(cuts)
    segments, output, removed = [0], [], None
    for position, glyph in enumerate(body):
        pool = menu.owner[glyph]
        order = orders[pool]
        if position in boundaries:
            cursors = [None] * len(orders)
            segments.append(len(output))
        if cursors[pool] is None:
            cursors[pool] = order.index(glyph)
        cursor = cursors[pool]
        if order[cursor] != glyph:
            assert ignored and ignored[1] == position and removed is None
            removed = (len(output), order[cursor])
            output.append(order[cursor])
            cursor = (cursor + 1) % len(order)
        assert order[cursor] == glyph
        output.append(order[cursor])
        cursors[pool] = (cursor + 1) % len(order)
    for left, right in zip(segments, segments[1:] + [len(output)]):
        projections = menu.project(output[left:right])
        assert all(cycle_window(order, word) for order, word in zip(orders, projections))
    if removed:
        index, label = removed
        assert output[index] == label
        del output[index]
    assert tuple(output) == body
    return {"cuts": cuts, "omitted_draw": removed, "observed_glyphs": len(output)}


def tiny_brute(body, menu, orders):
    def legal(segment, edit):
        restored = restore(segment, edit)
        projected = menu.project(restored)
        return all(cycle_window(order, word) for order, word in zip(orders, projected))

    segments = {}
    for start in range(len(body) + 1):
        for end in range(start, len(body) + 1):
            part = body[start:end]
            if legal(part, None):
                segments[(start, end)] = 0
            else:
                segments[(start, end)] = 1 if any(
                    legal(part, repair) for repair in repairs(sorted(menu.owner), len(part))
                ) else 2
    minima = [len(body), len(body)]
    for choices in product(range(2), repeat=max(len(body) - 1, 0)):
        cuts = [i for i, cut in enumerate(choices, start=1) if cut]
        bounds = [0, *cuts, len(body)]
        loss = sum(segments[gap] for gap in zip(bounds, bounds[1:]))
        for allowed in (0, 1):
            if loss <= allowed:
                minima[allowed] = min(minima[allowed], len(cuts))
    return tuple(minima)


def reset_plant(menu, seed):
    rng = random.Random(seed)
    orders = menu.full_orders(rng.randrange(len(menu.products)))
    tickets = tuple(pool_index(menu.pools).values())
    for length in LENGTHS:
        scheduled = rng.choices(tickets, k=length + 1)
        cut = rng.randrange(1, length + 1)
        deleted = rng.randrange(length + 1)
        emitted = []
        for start, end in ((0, cut), (cut, length + 1)):
            cursor = [rng.randrange(len(order)) for order in orders]
            for index in scheduled[start:end]:
                emitted.append(orders[index][cursor[index]])
                cursor[index] = (cursor[index] + 1) % len(orders[index])
            projections = menu.project(emitted[start:end])
            assert all(cycle_window(order, row) for order, row in zip(orders, projections))
        missing = emitted[deleted]
        body = tuple(emitted[:deleted] + emitted[deleted + 1:])
        yield body, orders, cut, (missing, deleted)


def control_checks(menu, deadline):
    tiny = 0
    for pools in (((0, 1, 2),), ((0, 1), (2,))):
        small = OrderMenu(pools)
        for length in range(6):
            for body in product(range(3), repeat=length):
                check_deadline(deadline)
                tables = transition_intervals(body, small, False)
                for index, key in enumerate(small.products):
                    intervals = intervals_at(tables, key)
                    upper = tuple(len(greedy_resets(intervals, option)[0]) for option in (False, True))
                    assert upper == disjoint_bound(intervals) == tiny_brute(body, small, small.full_orders(index))
                    tiny += 1
    plants = []
    plant_menu = [(seed, 0) for seed in SEEDS] + [(seed, 1) for seed in range(100301, 100305)]
    for seed, reset_count in plant_menu:
        if reset_count:
            packet = tuple(reset_plant(menu, seed))
        else:
            packet = tuple((body, orders, None, repair)
                           for body, repair, orders in control_pair(menu.pools, seed)["shared"])
        cases = []
        for body, orders, cut, omitted in packet:
            key = tuple(options.index(order) for options, order in zip(menu.orders, orders))
            a = intervals_at(transition_intervals(body, menu, False), key)
            b = intervals_at(transition_intervals(body, menu, True), key)
            cuts, ignored = greedy_resets(a, True)
            assert a == b and len(cuts) == disjoint_bound(b)[1] <= reset_count
            record = replay_resets(body, menu, orders, cuts, ignored)
            cases.append({"planted_cut_before_omission": cut, "planted_omission": omitted, **record})
        plants.append({"seed": seed, "planted_resets": reset_count, "body_replays": cases})
    return {"tiny_segmentation_settings": tiny, "packets": plants}


def summarize(vectors):
    maxima, totals = [max(row) for row in vectors], [sum(row) for row in vectors]
    return {
        "body_minima": list(map(min, zip(*vectors))),
        "shared_max_resets": {"minimum": min(maxima), "minimizers": maxima.count(min(maxima)),
                              "order_id": maxima.index(min(maxima))},
        "shared_total_resets": {"minimum": min(totals), "minimizers": totals.count(min(totals)),
                                "order_id": totals.index(min(totals))},
        "cost_vectors_sha256": json_digest(vectors),
    }


def main():
    start, wall = process_time(), perf_counter()
    cap = 30
    deadline = start + cap
    try:
        pools, _ = load_witness()
        menu = OrderMenu(pools)
        controls = control_checks(menu, deadline)
        csv, _ = csv_suffixes()
        bodies, _, _ = physical_suffixes()
        original = [transition_intervals(body, menu, False) for body in csv]
        replay = [transition_intervals(body, menu, True) for body in bodies]
        assert original == replay
        no_omission, one_omission = [], []
        for key in menu.products:
            check_deadline(deadline)
            zero, one = [], []
            for a, b in zip(original, replay):
                intervals = intervals_at(a, key)
                upper = tuple(len(greedy_resets(intervals, option)[0]) for option in (False, True))
                assert upper == disjoint_bound(intervals_at(b, key))
                zero.append(upper[0])
                one.append(upper[1])
            no_omission.append(zero)
            one_omission.append(one)

        result = {"status": "complete", "controls": controls, "order_menu": len(menu.products)}
        for mode, vectors in (("reset_only", no_omission), ("reset_and_one_omission", one_omission)):
            summary = summarize(vectors)
            for objective in ("shared_max_resets", "shared_total_resets"):
                index = summary[objective]["order_id"]
                key = menu.products[index]
                orders = menu.full_orders(index)
                witnesses = []
                for body, row, expected in zip(bodies, replay, vectors[index]):
                    intervals = intervals_at(row, key)
                    cuts, ignored = greedy_resets(intervals, mode == "reset_and_one_omission")
                    assert len(cuts) == expected
                    witnesses.append(replay_resets(body, menu, orders, cuts, ignored))
                summary[objective]["body_replays"] = witnesses
            result[mode] = summary
    except TimeoutError:
        result = {"status": "capped"}
    result.update(cpu_cap=cap, cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    write_receipt("reset_budget.json", result)
    print(result["status"], {key: result[key]["body_minima"] for key in ("reset_only", "reset_and_one_omission")
                             if key in result})


if __name__ == "__main__":
    main()
