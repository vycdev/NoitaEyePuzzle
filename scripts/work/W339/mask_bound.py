"""Exact counterfactual atlas-restoration cost for the original W339 geometry."""

import argparse
import csv
import itertools
import json
import time
from collections import Counter

import replay
import stereo


NAMES = ("E5", "E4")
BAND_WIDTH = 12


def native_owners():
    original = json.loads(stereo.DATA.read_text())["messages"]
    grids = []
    for digit in (5, 4):
        message = original[f"east{digit}"]
        grid = [[None] * len(row) for row in message["rows"]]
        for trigram in message["trigrams"][25:]:
            for r, c in trigram["coordinates"]:
                grid[r][c] = trigram["index"]
        grids.append(grid)
    return grids


def pack(primary, atlas):
    indexed = sorted((name, body + 1) for name, cells in atlas.items() if name in NAMES for body in cells)
    bits = {item: 1 << i for i, item in enumerate(indexed)}
    left, right = primary
    rings = []
    for (r, c), options in stereo.plan(left, right).items():
        for d in options:
            if not d:
                continue
            width = BAND_WIDTH
            own = {(NAMES[0], left[y][x]) for y in range(r, r + 4) for x in range(c, c + width)}
            other = {(NAMES[1], right[y][x]) for y in range(r, r + 4)
                     for x in range(c - abs(d), c + width + abs(d))}
            needed = sum(bits.get(item, 0) for item in own | other)
            rings.append(((r, c, d), needed))
    return sorted(rings), indexed


def bits_count(mask):
    return bin(mask).count("1")


def geometry_from_rows():
    atlas = stereo.intervals_in_note()
    shapes = native_owners()
    candidates, indices = pack(shapes, atlas)
    single_counts = Counter(bits_count(need) for _, need in candidates)
    double_counts = Counter()
    best_cost = min(single_counts)
    best_one = next(((band,), need) for band, need in candidates if bits_count(need) == best_cost)
    best_two = ((), 0)
    best_cost = float("inf")
    for (a, a_need), (b, b_need) in itertools.combinations(candidates, 2):
        if a[2] == b[2] or not stereo.separate(a[:2], a[2], b[:2], b[2]):
            continue
        needed = a_need | b_need
        cost = bits_count(needed)
        double_counts[cost] += 1
        if cost < best_cost:
            best_two, best_cost = ((a, b), needed), cost
    trimmed_only = stereo.geometry(stereo.plan(*shapes))
    assert sum(single_counts.values()) == sum(trimmed_only["shifts_per_offset"].values()) - trimmed_only["bands"]
    assert sum(double_counts.values()) == trimmed_only["disjoint_band_shift_assignments"]
    return {"one": summarize(single_counts, best_one[0], [indices[i] for i in stereo.set_bits(best_one[1])]),
            "two": summarize(double_counts, best_two[0], [indices[i] for i in stereo.set_bits(best_two[1])])}


def summarize(counts, selected, needed):
    optimum = min(counts)
    return {"atlas_ignored_menu": sum(counts.values()), "restoration_count_histogram": dict(sorted(counts.items())),
            "minimum_restored_trigrams": optimum, "minimizing_placements": counts[optimum],
            "cost_zero_menu": counts[0], "placement": selected, "restored": sorted(needed)}


def csv_ownership():
    owners = {name: {} for name in NAMES}
    local = Counter()
    with (stereo.ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for line in csv.DictReader(handle):
            stem = line["message"]
            name = "E" + stem[-1]
            if not stem.startswith("east") or name not in NAMES:
                continue
            pair = int(line["row_pair"])
            pos = local[name, pair]
            local[name, pair] += 1
            index = int(line["index"])
            if index < 25:
                continue
            y, x = 2 * pair, 6 * (pos // 2)
            if line["type"] == "up":
                sites = ((y, x), (y, x + 2), (y + 1, x + 1))
            else:
                sites = ((y + 1, x + 5), (y + 1, x + 3), (y, x + 4))
            owners[name].update((site, (name, index)) for site in sites)
    return owners


def geometry_from_triangle_owners():
    owners = csv_ownership()
    atlas = replay.load("results/eye_passage_context_atlas_20261029/ATLAS.json")
    protected = {(name, body + 1) for passage in atlas["rows"]
                 for name, (start, end) in zip(passage["bodies"], passage["coordinates"])
                 for body in range(start, end)}
    left, right = (owners[name] for name in NAMES)
    placements = []
    for r, x in sorted(left.keys() & right.keys()):
        c = x // 2
        training = replay.locations(r, c, BAND_WIDTH)
        test = replay.locations(r + 2, c, BAND_WIDTH)
        support = training | test
        if not support <= left.keys() & right.keys():
            continue
        for d in replay.OFFSETS:
            if not d:
                continue
            compared = support | replay.move(support, d) | replay.move(support, -d)
            if compared <= right.keys():
                required = {left[site] for site in support} | {right[site] for site in compared}
                placements.append(((r, c, d), required & protected, test, replay.move(test, d)))
    ranked_single = sorted((len(need), band) for band, need, _, _ in placements)
    best_band = ranked_single[0][1]
    best_restoration = next(need for band, need, _, _ in placements if band == best_band)
    best = None
    counts = Counter()
    for (a, a_need, a_src, a_dst), (b, b_need, b_src, b_dst) in itertools.combinations(placements, 2):
        if a[2] != b[2] and not a_src & b_src and not a_dst & b_dst:
            required = a_need | b_need
            cost = len(required)
            counts[cost] += 1
            rank = (cost, a, b)
            if best is None or rank < best[0]:
                best = (rank, required)
    return {"one": summarize(Counter(cost for cost, _ in ranked_single), (best_band,), best_restoration),
            "two": summarize(counts, best[0][1:], best[1])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("estimate", "replay"))
    args = parser.parse_args()
    start, tick = stereo.now(), time.monotonic()
    if args.stage == "estimate":
        result = geometry_from_rows()
        assert result["one"]["cost_zero_menu"] == result["two"]["cost_zero_menu"] == 0
    else:
        fresh = geometry_from_triangle_owners()
        recorded = replay.load("results/work/W339/mask_bound_estimate.json")
        assert replay.json_form(fresh) == {key: recorded[key] for key in ("one", "two")}
        result = {"verified_menus": {scope: fresh[scope]["atlas_ignored_menu"] for scope in ("one", "two")},
                  "verified_minima": {scope: fresh[scope]["minimum_restored_trigrams"] for scope in ("one", "two")}}
    stereo.write(stereo.RESULT / f"mask_bound_{args.stage}.json", {
        "start_utc": start, "end_utc": stereo.now(), "seconds": time.monotonic() - tick, **result,
    })
