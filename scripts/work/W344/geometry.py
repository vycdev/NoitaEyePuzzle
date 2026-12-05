"""Packing certificates for fully post-opening registered interval exposure."""

import json
import time

from replay import physical_bodies
from screen import EAST, NAMES, PREFIX, RESULTS, write_result


def gaps(start, stop, spans):
    free = []
    cursor = start
    for lo, hi in spans:
        if hi <= start or lo >= stop:
            continue
        if lo > cursor:
            free.append((cursor, lo))
        cursor = max(cursor, min(hi, stop))
    if cursor < stop:
        free.append((cursor, stop))
    return free


def packing(intervals, width):
    return [[x, x + width] for a, b in intervals for x in range(a, b - width + 1, width)]


def placement_oracle(start, stop, occupied, width):
    """Optimize by placing a free window at the current cell or skipping that cell."""
    optimum = {stop: 0}
    for cell in range(stop - 1, start - 1, -1):
        optimum[cell] = optimum[cell + 1]
        end = cell + width
        if end <= stop and not any(pos in occupied for pos in range(cell, end)):
            optimum[cell] = max(optimum[cell], 1 + optimum[end])
    return optimum[start]


def optimistic_capacity(flanks, components, width):
    fitting = [[c["span"] for c in components if a <= c["span"][0] and c["span"][1] <= b]
               for a, b in flanks]
    keepout = [tuple(c["span"]) for c in components]
    occupied = {i for a, b in keepout for i in range(a, b)}
    new = [packing(gaps(a, b, keepout), width) for a, b in flanks]
    for (a, b), witness in zip(flanks, new):
        assert len(witness) == placement_oracle(a, b, occupied, width)
        used = [i for lo, hi in witness for i in range(lo, hi)]
        assert all(a <= i < b and i not in occupied for i in used)
        assert len(used) == len(set(used)) == width * len(witness)
    return [len(a) + len(b) for a, b in zip(fitting, new)], new


def opposite_at(groups, cut):
    flank_signs = [set(), set()]
    for group in groups:
        start, stop = group["span"]
        kinds = {EAST[donor] for donor in group["donors"]}
        if len(kinds) != 1:
            continue
        if stop <= cut:
            flank_signs[0].update(kinds)
        if start >= cut:
            flank_signs[1].update(kinds)
    return any(-sign in flank_signs[1] for sign in flank_signs[0])


def main():
    begin = time.perf_counter()
    words, cuts, _ = physical_bodies()
    fitted = json.loads((RESULTS / "eye.json").read_text())["components"]
    docs = {}
    audit = 0
    for panel in NAMES:
        length = len(words[panel])
        rows = []
        components = fitted[panel]
        for cut in cuts[panel]:
            flanks = (PREFIX, cut), (cut, length)
            append, witness = optimistic_capacity(flanks, components, 25)
            fresh = [(b - a) // 25 for a, b in flanks]
            assert fresh == [placement_oracle(a, b, set(), 25) for a, b in flanks]
            append_width = {}
            for floor in (2, 3):
                maximum = None
                for width in range(3, length - PREFIX + 1):
                    capacity, _ = optimistic_capacity(flanks, components, width)
                    audit += 1
                    if min(capacity) >= floor:
                        maximum = width
                append_width[str(floor)] = maximum
            rows.append({"cut": cut, "fresh25": fresh, "append25": append, "additional25": witness,
                         "fresh_width": {str(n): min(b - a for a, b in flanks) // n for n in (2, 3)},
                         "append_width": append_width})
        relaxed = [(cut, opposite_at(components, cut))
                   for cut in range(PREFIX, length)
                   if cut not in cuts[panel]
                   and any(hi <= cut for _, hi in (c["span"] for c in components))
                   and any(lo >= cut for lo, _ in (c["span"] for c in components))]
        docs[panel] = {"body_length": length, "native": rows, "non_native_separated": relaxed}
    print("full-width cuts with at least two or three components per flank:")
    for arm in ("fresh25", "append25"):
        print(arm, [sum(min(r[arm]) >= n for p in NAMES for r in docs[p]["native"]) for n in (2, 3)])
    write_result("geometry", {"width_checks": audit, "panels": docs}, begin)


if __name__ == "__main__":
    main()
