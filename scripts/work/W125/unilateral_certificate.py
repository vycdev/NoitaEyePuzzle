"""Verify robustness against changing either whole pass while holding the other fixed."""

from bisect import bisect_right
from collections import Counter
from itertools import permutations
import json
from math import factorial
from pathlib import Path
import signal
from time import perf_counter

import competing_orders as competing
import prefix_and_grid as stencil
import rank_transfer as rank
import redundant_anchors as redundancy
import transposition_certificate as swaps


NOTE_SECTION = "## Follow-up 7 as fixed before running"
RESULT = rank.RESULT.with_name("unilateral_certificate.json")
MENU_SIZE = 3_303_181_200
STAGE_CAP = 360
PASS_NAMES = ("first", "second")


def frozen():
    text = rank.NOTE.read_text(encoding="utf-8").split(NOTE_SECTION + "\n", 1)[1]
    return {"protocol": rank.digest_json(text.split("\n## ", 1)[0].strip()),
            "script": rank.pin(Path(__file__)), "transposition_receipt": rank.pin(swaps.RESULT),
            "start_bitsets": rank.pin(Path(competing.__file__)),
            "hamming_states": rank.pin(Path(redundancy.__file__))}


def starts_after_subsets(width, lengths):
    tables = []
    for length in lengths:
        heights = [(length + width - 1 - c) // width for c in range(width)]
        offsets = [0] * (1 << width)
        for used in range(1, len(offsets)):
            bit = used & -used
            offsets[used] = offsets[used ^ bit] + heights[bit.bit_length() - 1]
        tables.append(offsets)
    return tables


def prefix_paths(order, lengths, sites, subset_starts, pass_index):
    width = len(order)
    full = (1 << width) - 1
    layouts = [rank.geometry(length, order) for length in lengths]
    counts = [[0] * width for _ in lengths]
    for positions, (_, ends), col_counts in zip(sites, layouts, counts):
        for position in positions:
            if pass_index == 0:
                position = rank.input_rank(position, order, ends)
            slot = bisect_right(ends, position)
            col_counts[order[slot]] += 1

    def visit(used, prefix, cost):
        if used == full:
            yield prefix, cost
            return
        left = full ^ used
        start_first = subset_starts[0][used]
        start_second = subset_starts[1][used]
        while left:
            bit = left & -left
            column = bit.bit_length() - 1
            penalty = (counts[0][column] * (start_first != layouts[0][0][column])
                       + counts[1][column] * (start_second != layouts[1][0][column]))
            if cost + penalty <= 2:
                yield from visit(used | bit, prefix + (column,), cost + penalty)
            left ^= bit

    return dict(visit(0, (), 0))


def bitset_replay(orders, reads, sites, tables, pass_index):
    width = len(orders[0])

    def constraints():
        for tape, positions, table in zip(reads, sites, tables):
            for position in positions:
                source = tape[position]
                if pass_index == 0:
                    position, source = source, tape[source]
                row, column = divmod(source, width)
                yield table.get((column, position - row), 0)

    universe = (1 << len(orders)) - 1
    return {orders[index] for index in redundancy.options_with_two_errors(constraints(), universe)}


def physical_distance(reads, replaced, sites, pass_index):
    differences = []
    for row, (read, edited, positions) in enumerate(zip(reads, replaced, sites)):
        first, second = (edited, read) if pass_index == 0 else (read, edited)
        differences.extend((row, pos) for pos in positions
                           if read[read[pos]] != first[second[pos]])
    return differences


def unilateral_menu(width, lengths, base, extra, tiny=False):
    orders = list(permutations(range(width)))
    maps = {order: [bytes(rank.literal_forward(length, (order,))) for length in lengths]
            for order in orders}
    starts = starts_after_subsets(width, lengths)
    index = competing.start_index(orders, lengths)
    totals = {name: Counter() for name in PASS_NAMES}
    witnesses = {}
    for planted in orders:
        planted_maps = maps[planted]
        for pass_index, name in enumerate(PASS_NAMES):
            neighbors = prefix_paths(planted, lengths, base, starts, pass_index)
            exact = bitset_replay(orders, planted_maps, base, index, pass_index)
            assert exact == neighbors.keys() and neighbors[planted] == 0
            if tiny:
                explicit = {other: len(physical_distance(planted_maps, reads, base, pass_index))
                            for other, reads in maps.items()}
                assert {order: cost for order, cost in explicit.items() if cost <= 2} == neighbors
            totals[name]["base_unprotected"] += len(neighbors) - 1
            totals[name]["menu"] += len(orders) - 1
            for altered, loss in neighbors.items():
                observed = physical_distance(planted_maps, maps[altered], base, pass_index)
                assert len(observed) == loss
                if altered == planted:
                    continue
                assert tiny or loss > 0
                additional = physical_distance(planted_maps, maps[altered], extra, pass_index)
                if loss + len(additional) <= 2:
                    totals[name]["augmented_unprotected"] += 1
                    if name not in witnesses:
                        witnesses[name] = {"reused_order": planted, "altered_order": altered,
                                           "differences": observed + additional}
    return {name: {
        "menu": totals[name]["menu"],
        "base_unprotected": totals[name]["base_unprotected"],
        "augmented_unprotected": totals[name]["augmented_unprotected"],
        "witness": witnesses.get(name),
    } for name in PASS_NAMES}


def run():
    transposition = rank.read(swaps.RESULT)
    assert transposition["certified"]
    extra = tuple(tuple(pos for row, pos in transposition["added_sites"] if row == length_index)
                  for length_index in range(2))
    tiny = {}
    for width in (2, 3, 4):
        lengths = (width**2, width**2 + 1)
        sites = tuple((0, 1, n // 2, n - 1) for n in lengths)
        tiny[width] = unilateral_menu(width, lengths, sites, ((), ()), tiny=True)
    counts = {}
    for width in rank.WIDTHS:
        started = perf_counter()
        counts[width] = unilateral_menu(width, rank.LENGTHS[:2], stencil.SITES, extra)
        print(f"width {width}: {perf_counter() - started:.6f} seconds", flush=True)
    assert sum(pass_counts["menu"] for widths in counts.values()
               for pass_counts in widths.values()) == MENU_SIZE
    assert MENU_SIZE == 2 * sum(factorial(width) * (factorial(width) - 1) for width in rank.WIDTHS)
    unprotected = {
        schedule: sum(pass_counts[schedule + "_unprotected"] for widths in counts.values()
                      for pass_counts in widths.values())
        for schedule in ("base", "augmented")
    }
    rank.write(RESULT, {"qualified": unprotected["augmented"] == 0, "menu": MENU_SIZE,
                        "unprotected": unprotected, "counts": counts, "oracle": tiny, "pins": frozen()})
    print(json.dumps({"unprotected": unprotected, "menu": MENU_SIZE}))


if __name__ == "__main__":
    signal.alarm(STAGE_CAP)
    started = perf_counter()
    run()
    print(f"unilateral certificate: {perf_counter() - started:.6f} seconds")
    signal.alarm(0)
