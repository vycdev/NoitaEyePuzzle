"""Pair menus and two traversals of the anchored start tree."""

from collections import Counter
from itertools import combinations
import time

from roles import bits


class Capped(Exception):
    """CPU deadline reached."""


def grade_common(engine):
    placement = engine.tables[0][0]
    for table in engine.tables[1:]:
        placement = engine.merge(placement, table[0])
    return engine.check(placement)


def pair_menu(engine, deadline):
    pair_rows = []
    for left, right in combinations(range(len(engine.tables)), 2):
        labels = []
        for origin, second in enumerate(engine.tables[right]):
            if time.process_time() >= deadline:
                raise Capped
            labels.append(engine.check(engine.merge(engine.tables[left][0], second)))
        pair_rows.append({
            "bodies": [left, right],
            "passed": [origin for origin, status in enumerate(labels) if status == "passes"],
            "counts": dict(Counter(labels)),
        })
    return pair_rows


def primary(engine, pairs, deadline, limit=10):
    period = engine.period
    body_count = len(engine.tables)
    all_offsets = (1 << period) - 1
    pair_masks = {
        tuple(row["bodies"]): sum(1 << offset for offset in row["passed"])
        for row in pairs
    }
    compatible = {}
    for (left, right), mask in pair_masks.items():
        compatible[left, right] = [
            ((mask << shift) | (mask >> (period - shift))) & all_offsets
            for shift in range(period)
        ]
    counters = [Counter() for _ in engine.tables]
    ancestors = [0] * body_count
    survivors = []
    last_checked = None

    def visit(depth, occupied, pending):
        nonlocal last_checked
        if depth == body_count:
            survivors.append(list(ancestors))
            return len(survivors) == limit
        counter = counters[depth]
        counter["nodes"] += 1
        for bit in bits(pending[0]):
            if time.process_time() >= deadline:
                raise Capped
            origin = bit.bit_length() - 1
            ancestors[depth] = origin
            last_checked = ancestors[:depth + 1]
            merged = engine.merge(occupied, engine.tables[depth][origin])
            status = engine.check(merged)
            counter[status] += 1
            if status != "passes":
                continue
            future = tuple(
                mask & compatible[depth, body][origin]
                for body, mask in enumerate(pending[1:], depth + 1)
            )
            if 0 in future:
                counter["empty_domain"] += 1
                continue
            if visit(depth + 1, merged, future):
                return True
        return False

    try:
        root = engine.tables[0][0]
        root_status = engine.check(root)
        counters[0][root_status] += 1
        stopped = root_status == "passes" and visit(
            1, root, tuple(pair_masks[0, body] for body in range(1, body_count))
        )
        status = "limit" if stopped else "exhausted"
    except Capped:
        status = "capped"
    return {
        "status": status, "survivors": survivors, "counts_by_depth": list(map(dict, counters)),
        "last_checked": last_checked,
    }


def independent(engine, pairs, deadline, limit=10):
    period = engine.period
    number = len(engine.tables)
    neighbors = {tuple(row["bodies"]): set(row["passed"]) for row in pairs}
    counters = [Counter() for _ in engine.tables]
    survivors = []
    last_checked = None
    root = engine.tables[0][0]
    root_status = engine.check(root)
    counters[0][root_status] += 1
    options = [iter(range(period))]
    placements = [(0,)]
    supports = [root]
    status = "exhausted"
    while placements and root_status == "passes":
        if time.process_time() >= deadline:
            status = "capped"
            break
        lineage = placements[-1]
        depth = len(lineage)
        if depth == number:
            survivors.append(list(lineage))
            if len(survivors) == limit:
                status = "limit"
                break
            placements.pop()
            options.pop()
            supports.pop()
            continue
        origin = next(options[-1], None)
        if origin is None:
            placements.pop()
            options.pop()
            supports.pop()
            continue
        counter = counters[depth]
        if any((origin - previous) % period not in neighbors[index, depth]
               for index, previous in enumerate(lineage)):
            counter["pair"] += 1
            continue
        last_checked = [*lineage, origin]
        occupied = engine.merge(supports[-1], engine.tables[depth][origin])
        grade = engine.check(occupied)
        counter[grade] += 1
        if grade == "passes":
            placements.append((*lineage, origin))
            supports.append(occupied)
            options.append(iter(range(period)))
    return {
        "status": status, "survivors": survivors, "counts_by_depth": list(map(dict, counters)),
        "last_checked": last_checked,
    }
