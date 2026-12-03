"""Find the exact fewest all-pool resets with the physical glyphs retained."""

import itertools
import resource
import struct
from collections import Counter
from hashlib import sha256
from time import process_time

from scripts.work.W158.axis_menu import ALL, BITS, LAYOUTS, Layout, diagonal_tables, digit_indices
from scripts.work.W158.pam5 import (
    COMMON, DIGITS, OUTPUT, RULES, distance_squared, parity, pool_name, read_csv,
    require, write_json,
)


def cover_intervals(events, counter):
    # A track consists of a last-cut position and the charts with that cut.
    tracks = [[0, ALL]]
    for left, right, conflicting in events:
        uncovered = 0
        for track in tracks:
            last_cut, charts = track
            if last_cut > left:
                break
            missed = charts & conflicting
            uncovered |= missed
            track[1] ^= missed
        if not uncovered:
            continue
        tracks.append([right, uncovered])
        digit = 0
        while uncovered:
            if digit == len(counter):
                counter.append(uncovered)
                break
            carries = counter[digit] & uncovered
            counter[digit] ^= uncovered
            uncovered = carries
            digit += 1


def layout_events(layout, body):
    previous_by_pool = [None] * 4
    x_table, y_table, z_table = layout.diagonals
    for right, label in enumerate(body):
        pool = layout.pools[label]
        previous = previous_by_pool[pool]
        if previous is not None:
            left, earlier = previous
            if earlier == label:
                yield left, right, ALL, 0
            elif layout.patterns[earlier] != layout.patterns[label]:
                x, y, z = digit_indices(earlier, label)
                conflicting = x_table[x] & y_table[y] & z_table[z]
                if conflicting:
                    yield left, right, conflicting, conflicting
        previous_by_pool[pool] = right, label


def decode_costs(counter):
    costs = [0] * len(BITS)
    for digit, plane in enumerate(counter):
        while plane:
            bit = plane & -plane
            costs[bit.bit_length() - 1] |= 1 << digit
            plane ^= bit
    return costs


def point_pair_events(body, points):
    previous = {}
    events = ([], [])
    for j, label in enumerate(body):
        point = points[label]
        pool = pool_name(point)
        if pool in previous:
            i, a = previous[pool]
            squared = distance_squared(a, point)
            if squared < 4:
                row = [i, j, squared]
                events[0].append(row)
                if parity(a) != parity(point):
                    events[1].append(row)
        previous[pool] = j, point
    return events


def reset_certificate(bodies, axes, rule):
    points = [tuple(chart[d] for chart, d in zip(axes, digits)) for digits in DIGITS]
    certificates = []
    for body in bodies:
        forced = []
        last_cut = 0
        for left, right, squared in point_pair_events(body, points)[rule]:
            if last_cut <= left:
                last_cut = right
                forced.append([left, right, squared])
        certificates.append({"cuts": [row[1] for row in forced], "forcing_intervals": forced})
    return certificates


def check_tiny():
    tiny = 0
    for levels in ((-1, 0, 1), (-2, -1, 1)):
        points = list(itertools.product(levels, repeat=2))
        pools = [pool_name(point) for point in points]
        signs = [parity(point) for point in points]
        distances = [[sum((a - b) ** 2 for a, b in zip(x, y)) for y in points] for x in points]
        for width in range(6):
            cut_subsets = [(0, *cuts, width) for size in range(width)
                           for cuts in itertools.combinations(range(1, width), size)]
            if width == 0:
                cut_subsets = [(0, 0)]
            for body in itertools.product(range(len(points)), repeat=width):
                events = ([], [])
                last = {}
                for j, label in enumerate(body):
                    pool = pools[label]
                    if pool in last:
                        i, other = last[pool]
                        if distances[label][other] < 4:
                            events[0].append((i, j, ALL))
                            if signs[label] != signs[other]:
                                events[1].append((i, j, ALL))
                    last[pool] = j, label
                for rule, stream in enumerate(events):
                    counter = []
                    cover_intervals(stream, counter)
                    greedy = sum(1 << digit for digit, plane in enumerate(counter) if plane & 1)
                    for cuts in cut_subsets:
                        allowed = True
                        for begin, end in zip(cuts, cuts[1:]):
                            previous = {}
                            for label in body[begin:end]:
                                pool = pools[label]
                                earlier = previous.get(pool, -1)
                                if earlier >= 0 and distances[label][earlier] < 4:
                                    if rule == 0 or signs[label] != signs[earlier]:
                                        allowed = False
                                        break
                                previous[pool] = label
                            if not allowed:
                                break
                        if allowed:
                            optimum = len(cuts) - 2
                            break
                    require(greedy == optimum, "Tiny exhaustive reset count differs")
                tiny += 1
    return tiny


def check_plants():
    import json
    from scripts.work.W158.pam5 import OUTPUT

    rows = json.loads((OUTPUT / "plants.json").read_text())["plants"]
    for row in rows:
        axes = (COMMON[row["chart_index"]],) * 3
        rule = RULES.index(row["rule"])
        require(not any(panel["cuts"] for panel in reset_certificate(row["bodies"], axes, rule)),
                "Plant unexpectedly requires a reset")
    return len(rows)


def run_menu(bodies):
    tables = diagonal_tables()
    histograms = [[Counter() for _ in RULES] for _ in range(2)]
    best_charts = [[None for _ in RULES] for _ in range(2)]
    best_costs = [[sum(map(len, bodies)) for _ in RULES] for _ in range(2)]
    rows = []
    for indices in LAYOUTS:
        layout = Layout(indices, tables)
        counters = ([], [])
        for body in bodies:
            events = list(layout_events(layout, body))
            for rule in range(2):
                applicable = [(i, j, row[rule]) for i, j, *row in events if row[rule]]
                cover_intervals(applicable, counters[rule])
        costs = [decode_costs(counter) for counter in counters]
        digests = [sha256(struct.pack("<216H", *values)).hexdigest() for values in costs]
        rows.append([indices, digests])
        for rule, values in enumerate(costs):
            for i, value in enumerate(values):
                axes = tuple(layout.charts[axis][c] for axis, c in enumerate(BITS[i]))
                common = axes[0] == axes[1] == axes[2]
                for menu, multiplier in ((0, 2 if common else 0), (1, 8)):
                    if multiplier == 0:
                        continue
                    histograms[menu][rule][value] += multiplier
                    if value < best_costs[menu][rule] or (
                        value == best_costs[menu][rule] and axes < best_charts[menu][rule]
                    ):
                        best_costs[menu][rule] = value
                        best_charts[menu][rule] = axes
    return histograms, best_charts, best_costs, rows


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    tiny = check_tiny()
    plants = check_plants()
    print(f"Checked {tiny:,} tiny reset sequences and {plants} legal plants", flush=True)
    bodies = read_csv()
    histograms, charts, costs, rows = run_menu(bodies)
    summaries = []
    for menu, name in enumerate(("common", "independent_axes")):
        result = {}
        for rule, rule_name in enumerate(RULES):
            axes = charts[menu][rule]
            certificates = reset_certificate(bodies, axes, rule)
            require(sum(len(panel["cuts"]) for panel in certificates) == costs[menu][rule],
                    "Selected reset count differs from the score")
            result[rule_name] = {
                "minimum_resets": costs[menu][rule],
                "charts_at_minimum": histograms[menu][rule][costs[menu][rule]],
                "first_representative": axes,
                "histogram": dict(sorted(histograms[menu][rule].items())),
                "certificate_by_panel": certificates,
            }
        summaries.append([name, result])
    write_json("resets.json", {
        "menus": dict(summaries), "layout_score_digests": rows,
        "exhaustive_tiny_sequences": tiny, "plants": plants,
        "cpu_seconds": process_time() - start,
    })
    for name, result in summaries:
        print(name, [(rule, row["minimum_resets"], row["charts_at_minimum"])
                     for rule, row in result.items()])


if __name__ == "__main__":
    main()
