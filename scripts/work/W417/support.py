"""Bound the support of a fixed staircase with free affine column shifts."""

import itertools
import json
import random
import time
from collections import Counter

import trial


MOD = trial.MOD
WIDTH = trial.WIDTH
CAP = 300
SIZES = (27, 30, 35, 40)
TRANSLATE = tuple(bytes((value + offset) % MOD for value in range(256)) for offset in range(MOD))
EMISSIONS = ("identity", "left/top", "left/bottom", "right/top", "right/bottom")


def rotated(order, amount):
    return order[amount:] + order[:amount]


LAYOUTS = tuple(
    (f"{placement}/{rotation}/{emission}", rotated(order, rotation), emission)
    for placement, order in trial.ORDERS.items()
    for rotation in range(len(order))
    for emission in EMISSIONS
)


def tape(order, width, emission):
    occupied = [
        (orb, depth)
        for depth in range(1, max(order) + 2)
        for orb in order
        if depth <= orb + 1
    ][:width]
    if emission == "identity":
        return tuple(occupied)
    direction, vertical = emission.split("/")
    columns = order if direction == "left" else order[::-1]
    slices = {orb: [] for orb in order}
    for orb, depth in occupied:
        slices[orb].append(depth)
    return tuple((orb, depth) for orb in columns
                 for depth in (slices[orb] if vertical == "top" else reversed(slices[orb])))


def independent_tape(order, width, emission):
    slots = list(itertools.chain.from_iterable(
        ((orb, depth) for depth in range(orb + 1, 0, -1)) for orb in sorted(order)
    ))
    place = {orb: column for column, orb in enumerate(order)}
    row_filled = sorted(slots, key=lambda site: (site[1], place[site[0]]))[:width]
    if emission != "identity":
        horizontal_sign = -1 if emission.startswith("right") else 1
        vertical_sign = -1 if emission.endswith("bottom") else 1
        row_filled.sort(key=lambda site: (horizontal_sign * place[site[0]], vertical_sign * site[1]))
    return tuple(row_filled)


def block_slices(lengths):
    cursor = 0
    for length in lengths:
        for start in range(0, length, WIDTH):
            yield cursor + start, min(length - start, WIDTH)
        cursor += length


def layout_groups(order, emission, builder=tape, lengths=trial.LENGTHS):
    cells = [[[] for _ in range(orb + 1)] for orb in range(len(order))]
    for start, width in block_slices(lengths):
        for offset, (orb, depth) in enumerate(builder(order, width, emission)):
            cells[orb][depth - 1].append(start + offset)
    return tuple(tuple(tuple(row) for row in column) for column in cells)


def profile(column, packet):
    rows = [bytes(packet[position] for position in indices) for indices in column]
    lower_support = MOD
    lower_exceptions = [len(packet)] * len(SIZES)
    for slope in range(MOD if len(rows) > 1 else 1):
        adjusted = b"".join(row.translate(TRANSLATE[(-slope * depth) % MOD])
                            for depth, row in enumerate(rows, 1))
        counts = sorted(Counter(adjusted).values(), reverse=True)
        lower_support = min(lower_support, len(counts))
        for i, size in enumerate(SIZES):
            lower_exceptions[i] = min(lower_exceptions[i], sum(counts[size:]))
    return (lower_support, *lower_exceptions)


def profile_from_depth_histograms(column, packet):
    groups = [Counter(packet[position] for position in row) for row in column]
    bounds = [len(packet)] * (1 + len(SIZES))
    for slope in range(MOD):
        pooled = [0] * MOD
        for depth, counts in enumerate(groups, 1):
            offset = (-slope * depth) % MOD
            for value, count in counts.items():
                pooled[(value + offset) % MOD] += count
        by_frequency = sorted(pooled)
        # With ascending frequencies, the ranks not retained are the first MOD-k.
        lows = [MOD - pooled.count(0), *(sum(by_frequency[:MOD - size]) for size in SIZES)]
        for i, candidate in enumerate(lows):
            bounds[i] = min(bounds[i], candidate)
    return tuple(bounds)


def aggregate(columns):
    return (max(row[0] for row in columns), *(sum(row[i] for row in columns)
                                              for i in range(1, len(SIZES) + 1)))


def summarize(profiles):
    return {
        "support_lower_bound": profiles[0],
        "outside_lower_bounds": dict(zip(SIZES, profiles[1:])),
    }


def scan(packet, groups, audit=False, deadline=None):
    cache = {}
    output = {}
    for name, columns in groups.items():
        if deadline is not None and time.perf_counter() > deadline:
            raise TimeoutError("Affine support screen elapsed cap")
        for column in columns:
            if column not in cache:
                data = profile(column, packet)
                if audit:
                    assert data == profile_from_depth_histograms(column, packet)
                cache[column] = data
        output[name] = [cache[col] for col in columns]
    return output, len(cache)


def flatten(raw, ranks):
    return tuple(ranks[value] for panel in raw for value in panel[2:])


def tiny_controls():
    rng = random.Random(20261204417 ^ 5)
    modulus, size = 5, 2
    palettes = [set(values) for values in itertools.combinations(range(modulus), size)]
    gaps = []
    for _ in range(96):
        observations = [
            [(rng.randrange(1, 4), rng.randrange(modulus)) for _ in range(rng.randrange(2, 10))]
            for _ in range(2)
        ]
        costs = []
        histogram_bound = 0
        for column in observations:
            candidates = [
                [(value - slope * depth) % modulus for depth, value in column]
                for slope in range(modulus)
            ]
            histogram_bound += min(sum(sorted(Counter(row).values(), reverse=True)[size:])
                                   for row in candidates)
            costs.append([
                min(sum((rank - intercept) % modulus not in palette for rank in row)
                    for row in candidates for intercept in range(modulus))
                for palette in palettes
            ])
        separate = sum(map(min, costs))
        common = min(sum(pair) for pair in zip(*costs))
        assert histogram_bound == separate <= common
        gaps.append(common - separate)
    return {"cases": len(gaps), "common_repertoire_tight": gaps.count(0), "largest_gap": max(gaps)}


def planted_controls():
    rng = random.Random(20261204417)
    books = {language: trial.book_runes(language) for language in trial.SOURCES}
    plants = []
    for plant in range(8):
        name, order, emission = LAYOUTS[(13 * plant + 7) % len(LAYOUTS)]
        rune = 36 + plant
        cursors = {"EN": 0, "FI": 0}
        sources = []
        text = []
        for panel, length in enumerate(trial.LENGTHS):
            edition = ("EN", "FI")[(plant + panel) % 2]
            verse = books[edition][rune]
            start = cursors[edition]
            body = verse[start:start + length]
            assert len(body) == length and set(body) <= trial.PALETTE
            text.extend(trial.ALPHABET.index(letter) for letter in body)
            sources.append((edition, rune + 1, start, length))
            cursors[edition] = start + length
        slopes = [rng.randrange(MOD) for _ in order]
        intercepts = [rng.randrange(MOD) for _ in order]
        wire = []
        for start, width in block_slices(trial.LENGTHS):
            row_places = independent_tape(order, width, "identity")
            source = dict(zip(row_places, text[start:start + width]))
            wire.extend((source[(orb, depth)] + slopes[orb] * depth + intercepts[orb]) % MOD
                        for orb, depth in independent_tape(order, width, emission))
        recovered = []
        for start, width in block_slices(trial.LENGTHS):
            ranks = {(orb, depth): (wire[start + i] - slopes[orb] * depth - intercepts[orb]) % MOD
                     for i, (orb, depth) in enumerate(tape(order, width, emission))}
            recovered.extend(ranks[site] for site in tape(order, width, "identity"))
        assert recovered == text
        columns = layout_groups(order, emission)
        bound = aggregate(scan(wire, {name: columns}, audit=True)[0][name])
        assert bound[SIZES.index(30) + 1] == 0 and bound[0] <= 30
        plants.append({"layout": name, "windows": sources, "bounds": summarize(bound)})
    return plants


def main():
    start = time.perf_counter()
    layout_groups_by_name = {}
    for name, order, emission in LAYOUTS:
        for width in range(1, WIDTH + 1):
            assert tape(order, width, emission) == independent_tape(order, width, emission)
        layout_groups_by_name[name] = layout_groups(order, emission)
        assert layout_groups_by_name[name] == layout_groups(order, emission, independent_tape)
    unique_layouts = {}
    for name, columns in layout_groups_by_name.items():
        unique_layouts.setdefault(columns, name)
    groups = {name: columns for columns, name in unique_layouts.items()}

    tiny = tiny_controls()
    plants = planted_controls()
    eyes, chart, _, physical, _ = trial.load_eyes()
    ranks = {value: rank for rank, value in enumerate(chart)}
    eyes_physical = tuple(
        tuple(25 * a + 5 * b + c for a, b, c in panel.digits) for panel in physical
    )
    assert eyes_physical == eyes
    eye_counts, unique_columns = scan(flatten(eyes_physical, ranks), groups, audit=True,
                                      deadline=start + CAP)
    controls, _ = trial.sample_controls(eyes)
    nulls = {}
    for arm, packets in controls.items():
        nulls[arm] = []
        for replicate, packet in enumerate(packets, 1):
            bounds, _ = scan(flatten(packet, ranks), groups, audit=replicate <= 3,
                             deadline=start + CAP)
            rows = list(map(aggregate, bounds.values()))
            minima = tuple(map(min, zip(*rows)))
            nulls[arm].append(summarize(minima))
        print(f"Finished {arm}: {time.perf_counter() - start:.2f}s", flush=True)

    receipt = {
        "nominal_layouts": len(LAYOUTS),
        "unique_layouts": len(groups),
        "unique_column_schedules": unique_columns,
        "width_checks": len(LAYOUTS) * WIDTH,
        "audit_packets": 7,
        "source_plants": plants,
        "tiny_controls": tiny,
        "eye_by_layout": {name: summarize(aggregate(rows)) for name, rows in eye_counts.items()},
        "eye_by_layout_column": {name: [summarize(row) for row in rows] for name, rows in eye_counts.items()},
        "null_packetwise_best_bounds": nulls,
        "elapsed_seconds": time.perf_counter() - start,
    }
    (trial.RESULTS / "support.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"{len(groups)} layouts, {unique_columns} column schedules")


if __name__ == "__main__":
    main()
