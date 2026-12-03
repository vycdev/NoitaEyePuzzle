"""Brute-force small charts and start phases to check the affine projections."""

from collections import Counter, defaultdict
from itertools import product
from random import Random
from time import perf_counter, process_time

import joint_copies
from run import CLOCKS, RESULT, dump, now

SEED = 2026120313809
CPU_CAP = 240
CALL_CAP = 1_000_000


def rows_for(width):
    stop = 2 * width
    rows = []
    for q in range(width):
        pairs = [(i, width + ((q - i) % width)) for i in range(width)]
        pairs += [(b, a) for a, b in pairs]
        rows.append(tuple(dict([*pairs, (stop, stop)])[rank] for rank in range(stop + 1)))
    return rows


def concrete_clock(body, stop, width, mode, initial):
    rows = []
    for i in range(len(body)):
        previous = body[:i]
        if mode == "advance":
            row = initial + i
        elif mode == "hold":
            row = initial + sum(g != stop for g in previous)
        else:
            assert mode == "reset"
            tail = next((k for k, g in enumerate(reversed(previous)) if g == stop), None)
            row = initial + i if tail is None else tail
        rows.append(row % width)
    return rows


def symbolic_clock(body, stop, width, mode):
    path = []
    row, active = 0, 1
    for glyph in body:
        path.append((row, active))
        if glyph != stop or mode == "advance":
            row = (row + 1) % width
        elif mode == "reset":
            row, active = 0, 0
    return path


def random_texts(rng, width):
    stop = 2 * width

    def follows(left, right):
        if stop in (left, right):
            return left != right
        return left // width != right // width or (right - left) % width != 1

    def next_in(allowed, neighbors):
        return rng.choice([rank for rank in allowed if neighbors(rank)])

    ordinary = range(stop)
    shared = [rng.randrange(stop), stop, rng.randrange(stop)]
    shared.append(next_in(ordinary, lambda rank: follows(shared[-1], rank)))
    shared.append(next_in(ordinary, lambda rank: follows(shared[-1], rank)))
    bases = []
    for number in range(3):
        prefix = [next_in(range(stop + 1), lambda rank: follows(rank, shared[0]))]
        for _ in range(number):
            prefix.insert(0, next_in(range(stop + 1), lambda rank: follows(rank, prefix[0])))
        suffix = [next_in(range(stop + 1), lambda rank: follows(shared[-1], rank))]
        bases.append(tuple(prefix + shared + suffix))
    return bases


def comparisons(window_length=5):
    return tuple(((a, a + 1 + i), (b, b + 1 + i))
                 for a, b in ((0, 1), (0, 2), (1, 2)) for i in range(window_length))


def exact_possible(packet, checked, divider, width, clock, free, begun):
    calls = 0
    rows = rows_for(width)
    ordinary = [pair for pair in checked if packet[pair[0][0]][pair[0][1]] != divider]
    neighborhood = defaultdict(list)
    for (a, i), (b, j) in ordinary:
        x, y = packet[a][i], packet[b][j]
        neighborhood[x].append((y, a, i, b, j))
        if x != y:
            neighborhood[y].append((x, b, j, a, i))
    order = sorted(neighborhood, key=lambda x: (-len(neighborhood[x]), x))

    for initial in product(range(width) if free else (0,), repeat=len(packet)):
        paths = [concrete_clock(body, divider, width, clock, q) for body, q in zip(packet, initial)]
        slots = {}

        def visit(index, available):
            nonlocal calls
            calls += 1
            if calls > CALL_CAP or process_time() - begun > CPU_CAP:
                raise TimeoutError
            if index == len(order):
                return True
            glyph = order[index]
            for slot in available:
                slots[glyph] = slot
                if all(rows[paths[a][i]][slot] == rows[paths[b][j]][slots[other]]
                       for other, a, i, b, j in neighborhood[glyph] if other in slots):
                    if visit(index + 1, available - {slot}):
                        return True
                del slots[glyph]
            return False

        if visit(0, set(range(2 * width))):
            return True, calls
    return False, calls


def scan_case(packet, pairs, divider, width, clock, free, edits, begun):
    assert width == joint_copies.FIELD
    allowed = []
    n_wrong = 0
    for source, target in pairs:
        a, i = source
        b, j = target
        if (packet[a][i] == divider) != (packet[b][j] == divider):
            n_wrong += 1
        else:
            allowed.append((source, target))
    if n_wrong > edits:
        return False, False, 0

    paths = [symbolic_clock(body, divider, width, clock) for body in packet]
    eqs = set()
    for (a, i), (b, j) in allowed:
        x, y = packet[a][i], packet[b][j]
        if x == divider:
            assert y == divider
            continue
        qa, da = paths[a][i]
        qb, db = paths[b][j]
        vector = [0] * len(packet) if free else []
        if free:
            vector[a] -= da
            vector[b] += db
        vector.append(qb - qa)
        eqs.add((x, y, tuple(coefficient % width for coefficient in vector)))
    eqs = frozenset(eqs)
    projected = joint_copies.forward_necessary(eqs)
    assert projected == joint_copies.reverse_necessary(eqs)
    try:
        actual, visited = exact_possible(packet, allowed, divider, width, clock, free, begun)
    except TimeoutError:
        return projected, None, CALL_CAP
    assert projected or not actual
    return projected, actual, visited


def main():
    start, begun = now(), process_time()
    wall = perf_counter()
    rng = Random(SEED)
    aligned = comparisons()
    summaries = []
    for width in (3, 5):
        original_width = joint_copies.FIELD
        joint_copies.FIELD = width
        joint_copies.forward_necessary.cache_clear()
        joint_copies.reverse_necessary.cache_clear()
        counts = defaultdict(Counter)
        most_visits = 0
        for trial in range(96):
            clock = CLOCKS[trial % len(CLOCKS)]
            free = bool(trial % 2)
            stop = 2 * width
            rows = rows_for(width)
            display = rng.sample(range(stop + 1), stop + 1)
            divider = display[-1]
            initial = [rng.randrange(width) if free else 0 for _ in range(3)]
            source = random_texts(rng, width)
            edited = source.copy()
            at = 2 + 1 + 3
            edited[2] = source[2][:at] + (stop,) + source[2][at + 1:]

            def encode(texts):
                glyphs = []
                for text, first in zip(texts, initial):
                    path = concrete_clock(text, stop, width, clock, first)
                    panel = tuple(display[rows[q][rank]] for rank, q in zip(text, path))
                    assert all(a != b for a, b in zip(panel, panel[1:]))
                    assert tuple(rows[q][display.index(g)] for g, q in zip(panel, path)) == text
                    glyphs.append(panel)
                return glyphs

            supplied = encode(source)
            changed = encode(edited)
            sham = supplied[:1]
            for panel in supplied[1:]:
                ordinary = [g for g in display if g != divider]
                mapping = dict(zip(ordinary, rng.sample(ordinary, len(ordinary))))
                mapping[divider] = divider
                sham.append(tuple(mapping[value] for value in panel))
            for arm, packet, max_edits in (
                ("exact", supplied, 0), ("one_edit", changed, 2), ("relabel", sham, 0)
            ):
                cap = process_time() - begun > CPU_CAP
                if cap:
                    counts[clock, free, arm]["cap"] += 1
                    continue
                projected, exact, visited = scan_case(packet, aligned, divider, width, clock,
                                                      free, max_edits, begun)
                if arm != "relabel":
                    assert projected
                    if exact is not None:
                        assert exact
                most_visits = max(most_visits, visited)
                counts[clock, free, arm]["passes"] += projected
                counts[clock, free, arm]["exact"] += exact is True
                counts[clock, free, arm]["relaxation_only"] += projected and exact is False
                counts[clock, free, arm]["cap"] += exact is None
                counts[clock, free, arm]["tested"] += 1
        joint_copies.FIELD = original_width
        joint_copies.forward_necessary.cache_clear()
        joint_copies.reverse_necessary.cache_clear()
        summaries.append({
            "bank_width": width, "maximum_search_calls": most_visits,
            "counts": {f"{clock}/{free}/{arm}": dict(counter)
                       for (clock, free, arm), counter in counts.items()},
        })
    dump(RESULT / "tiny_charts.json", {
        "start_utc": start, "end_utc": now(), "seconds": perf_counter() - wall,
        "cpu_seconds": process_time() - begun,
        "seed": SEED, "widths": summaries,
    })


if __name__ == "__main__":
    main()
