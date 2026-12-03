"""Exact phase-alphabet capacity by two independent origin-search routes."""

from collections import Counter
import time


class BudgetExpired(Exception):
    """The search walked as far as the declared CPU budget allows."""


def literal_support(packet, period, origins):
    phases = [set() for _ in range(period)]
    for body, origin in zip(packet, origins):
        for index, label in enumerate(body):
            phases[(index + origin) % period].add(label)
    return tuple(map(len, phases))


def normalize(origins, period):
    return tuple((origin - origins[0]) % period for origin in origins)


def finish(start, stats, outcome, origins=None):
    return {
        "status": outcome,
        "origins": origins,
        "cpu_seconds": time.process_time() - start,
        **stats,
    }


def bit_search(masks, bound, deadline, popcount):
    """Anchor the first body and cache only exhausted partial assignments."""
    start = time.process_time()
    period = len(masks[0])
    stats = {"attempts": 0, "memo_hits": 0, "failed_states": 0}
    if start >= deadline:
        return finish(start, stats, "unknown")
    if any(popcount(mask) > bound for table in masks for mask in table):
        return finish(start, stats, "absent")

    order = sorted(range(1, len(masks)), key=lambda index: -sum(map(popcount, masks[index])))
    rotated = []
    for index in order:
        alternatives = {}
        for offset in range(period):
            table = masks[index]
            alternatives.setdefault(table[-offset:] + table[:-offset], offset)
        rotated.append(tuple((offset, rotation) for rotation, offset in alternatives.items()))

    failed = set()
    origins = [0] * len(masks)

    def visit(depth, occupied):
        if time.process_time() >= deadline:
            raise BudgetExpired
        if depth == len(order):
            return True
        state = (depth, occupied)
        if state in failed:
            stats["memo_hits"] += 1
            return False
        for offset, rotation in rotated[depth]:
            stats["attempts"] += 1
            grown = tuple(a | b for a, b in zip(occupied, rotation))
            if all(popcount(lane) <= bound for lane in grown):
                origins[order[depth]] = offset
                if visit(depth + 1, grown):
                    return True
        failed.add(state)
        return False

    try:
        witness = visit(0, masks[0])
        outcome = "feasible" if witness else "absent"
    except BudgetExpired:
        witness, outcome = False, "unknown"
    if time.process_time() >= deadline:
        witness, outcome = False, "unknown"
    stats["failed_states"] = len(failed)
    return finish(start, stats, outcome, tuple(origins) if witness else None)


def set_search(packet, period, bound, deadline):
    """Anchor the last body and traverse physical residues in reverse body order."""
    start = time.process_time()
    stats = {"attempts": 0, "leaves": 0}
    if start >= deadline:
        return finish(start, stats, "unknown")
    tables = [tuple(frozenset(body[r::period]) for r in range(period)) for body in packet]
    if any(len(channel) > bound for table in tables for channel in table):
        return finish(start, stats, "absent")

    origins = [0] * len(packet)

    def visit(index, occupied):
        if time.process_time() >= deadline:
            raise BudgetExpired
        if index < 0:
            stats["leaves"] += 1
            return True
        body = tables[index]
        for offset in reversed(range(period)):
            stats["attempts"] += 1
            channels = []
            for phase, lane in enumerate(occupied):
                merged = lane.union(body[(phase - offset) % period])
                if len(merged) > bound:
                    break
                channels.append(merged)
            else:
                origins[index] = offset
                if visit(index - 1, channels):
                    return True
        return False

    try:
        witness = visit(len(packet) - 2, tables[-1])
        outcome = "feasible" if witness else "absent"
    except BudgetExpired:
        witness, outcome = False, "unknown"
    if time.process_time() >= deadline:
        witness, outcome = False, "unknown"
    return finish(start, stats, outcome, normalize(origins, period) if witness else None)


def checked_pair(packet, period, bound, primary, replay):
    complete = {route["status"] for route in (primary, replay)} - {"unknown"}
    assert complete != {"feasible", "absent"}
    witnesses = []
    for route in (primary, replay):
        if route["status"] == "feasible":
            origins = route["origins"]
            assert len(origins) == len(packet) and origins[0] == 0
            assert all(0 <= origin < period for origin in origins)
            support = literal_support(packet, period, origins)
            assert max(support) <= bound
            witnesses.append({"origins": origins, "support": support})
    if witnesses:
        status = "feasible"
    elif primary["status"] == replay["status"] == "absent":
        status = "absent"
    else:
        status = "unknown"
    return {"status": status, "bit_search": primary, "set_search": replay, "witnesses": witnesses}


def period_screen(packet, period, bounds, body_masks, popcount, cpu_per_route=45):
    start = time.process_time()
    deadline = start + cpu_per_route
    masks = body_masks(packet, period)
    common_masks = [0] * period
    for table in masks:
        for phase, mask in enumerate(table):
            common_masks[phase] |= mask
    counts = tuple(map(popcount, common_masks))

    primary = {bound: bit_search(masks, bound, deadline, popcount) for bound in bounds}
    bit_seconds = time.process_time() - start
    second_start = time.process_time()
    deadline = second_start + cpu_per_route
    assert counts == literal_support(packet, period, (0,) * len(packet))
    replay = {bound: set_search(packet, period, bound, deadline) for bound in bounds}
    set_seconds = time.process_time() - second_start
    independent = {
        bound: checked_pair(packet, period, bound, primary[bound], replay[bound])
        for bound in bounds
    }
    return {
        "period": period,
        "common_support": counts,
        "common": {bound: "feasible" if max(counts) <= bound else "absent" for bound in bounds},
        "independent": independent,
        "bit_cpu_seconds": bit_seconds,
        "set_cpu_seconds": set_seconds,
        "total_cpu_seconds": time.process_time() - start,
    }


def census(rows):
    counts = Counter()
    for row in rows:
        counts.update(("common", bound, status) for bound, status in row["common"].items())
        counts.update(("independent", bound, cell["status"])
                      for bound, cell in row["independent"].items())
    return {f"{arm}/{bound}/{status}": count for (arm, bound, status), count in sorted(counts.items())}
