"""Census complete row crossings before imposing any shared delimiter."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import prod
import time

from replay import physical_bodies
from screen import plants, save, utc


BOUNDS = (32, 48, 64)


def partitions(packet, bound):
    results = {}
    for stop in range(4, bound + 1):
        for width in range(2, 6):
            start = stop - width
            if start < 2:
                continue
            groups = defaultdict(list)
            for i, row in enumerate(packet):
                groups[row[start:stop]].append(i)
            results[start, stop] = tuple(tuple(g) for g in groups.values() if len(g) >= 2)
    return results


def delimiter_ceiling(packet, layout, corners):
    a, b, c, d = layout
    highest = 0
    for repeated, options in enumerate(corners):
        if len(options) < 2:
            continue
        memberships = [tuple(combinations(group, 2)) if i == repeated else tuple((x,) for x in group)
                       for i, group in enumerate(corners)]
        for chosen in product(*memberships):
            rows = tuple(i for group in chosen for i in group)
            count = sum(len({packet[i][pos] for i in rows}) == 1 for pos in (a - 1, b, c - 1, d))
            highest = max(highest, count)
    return highest


def census(packet):
    catalogue = partitions(packet, BOUNDS[-1])
    results = {bound: Counter() for bound in BOUNDS}
    witnesses = defaultdict(list)
    by_layout = Counter()
    for (a, b), left in sorted(catalogue.items()):
        for (c, d), right in sorted(catalogue.items()):
            if c < b + 3:
                continue
            layout = a, b, c, d
            counts = {bound: results[bound] for bound in BOUNDS if d <= bound}
            for tally in counts.values():
                tally["layouts"] += 1
                tally["two_repeated_values_both"] += len(left) >= 2 and len(right) >= 2
                tally["three_in_group_both"] += any(len(x) >= 3 for x in left) and any(len(x) >= 3 for x in right)
            if min(len(left), len(right)) < 2:
                continue
            for (A, B), (C, D) in product(combinations(left, 2), combinations(right, 2)):
                corners = tuple(tuple(sorted(set(x) & set(y))) for x, y in ((A, C), (A, D), (B, C), (B, D)))
                if not all(corners):
                    continue
                quartets = prod(map(len, corners))
                by_layout[layout] += quartets
                replicated = max(map(len, corners)) > 1
                for bound, tally in counts.items():
                    tally["bare_rectangles"] += 1
                    tally["quartets"] += quartets
                    tally["replicated_rectangles"] += replicated
                    if replicated:
                        delimiter_count = delimiter_ceiling(packet, layout, corners)
                        tally[f"replicated_flank_ceiling_{delimiter_count}"] += 1
                    if len(witnesses[bound]) < 8:
                        witnesses[bound].append({"layout": layout, "corner_rows": corners,
                                                 "flank_ceiling": delimiter_count if replicated else None})
    for bound in BOUNDS:
        signals = [layout for layout in by_layout if layout[3] <= bound]
        results[bound]["rectangle_layouts"] = len(signals)
        shapes = [groups for (a, b), groups in catalogue.items() if b <= bound]
        results[bound]["windows"] = len(shapes)
        results[bound]["windows_two_repeated_values"] = sum(len(groups) >= 2 for groups in shapes)
    return dict(results), witnesses, by_layout


def quartet_replay(packet):
    matchings = (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2)))
    result = Counter()
    for panels in combinations(packet, 4):
        compatible = []
        for a in range(2, BOUNDS[-1] - 1):
            for b in range(a + 2, min(a + 5, BOUNDS[-1]) + 1):
                values = [row[a:b] for row in panels]
                for index, ((i, j), (k, m)) in enumerate(matchings):
                    if values[i] == values[j] and values[k] == values[m] and values[i] != values[k]:
                        compatible.append((a, b, index))
        for (a, b, l), (c, d, r) in combinations(compatible, 2):
            if c - b >= 3 and l != r:
                result[a, b, c, d] += 1
    return result


def main():
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    packet = physical_bodies()
    summary, examples, details = census(packet)
    assert quartet_replay(packet) == details
    controls = []
    for case in range(24):
        layout, arms = plants(case)
        a, w, c, v = layout
        literal_layout = a, a + w, c, c + v
        for arm in ("two_slot", "locked"):
            result, _, detail = census(arms[arm])
            assert quartet_replay(arms[arm]) == detail
            truth = detail[literal_layout] > 0
            assert truth == (arm == "two_slot")
            controls.append({"case": case, "arm": arm, "planted_layout": literal_layout,
                             "own_layout_has_rectangle": truth, "bound_counts": result})
    receipt = {"eye": summary, "first_eye_examples": examples, "plant_controls": controls,
               "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                       "cpu_seconds": time.process_time() - cpu}}
    save("partitions", receipt)
    print({"eye": summary, "run": receipt["run"]})


if __name__ == "__main__":
    main()
