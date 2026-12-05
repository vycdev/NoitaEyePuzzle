"""W339 geometry frontier and reciprocal two-row holdout."""

import argparse
import itertools
import json
import random
import time
from collections import defaultdict
from functools import lru_cache

import stereo


ROW_SEED = 339120503
TRIANGLE_SEED = 339120504
CONTROL_SEED = 339120505
DRAWS = 999


def two_row_plan(left, right, width):
    bands = {}
    for row in range(0, min(len(left), len(right)) - 1, 2):
        source = stereo.row_mask(left[row]) & stereo.row_mask(left[row + 1])
        target = stereo.row_mask(right[row]) & stereo.row_mask(right[row + 1])
        for col in range(max(len(left[row]), len(left[row + 1])) - width + 1):
            run = ((1 << width) - 1) << col
            if source & target & run != run:
                continue
            bands[row, col] = [d for d in stereo.SHIFTS if col >= abs(d)
                               and target & (run << abs(d)) == run << abs(d)
                               and target & (run >> abs(d)) == run >> abs(d)]
    return bands


@lru_cache(maxsize=None)
def shift_pair_count(a_shifts, b_shifts, delta, width):
    if delta is None:
        return len(a_shifts) * len(b_shifts) - len(set(a_shifts) & set(b_shifts))
    if abs(delta) < width:
        return 0
    return sum(d != e and abs(delta + e - d) >= width for d in a_shifts for e in b_shifts)


def geometry(bands, width, row_overlap):
    active = {band: tuple(d for d in offsets if d) for band, offsets in bands.items() if any(offsets)}
    counts = [shift_pair_count(a_shifts, b_shifts, b[1] - a[1] if b[0] - a[0] < row_overlap else None,
                               width) for (a, a_shifts), (b, b_shifts) in itertools.combinations(active.items(), 2)]
    return [len(bands), len(active), sum(count > 0 for count in counts), sum(counts)]


def longest_run(mask):
    length = 0
    while mask:
        length += 1
        mask &= mask >> 1
    return length


def frontier(grids):
    single = {}
    for name in stereo.EAST:
        masks = list(map(stereo.row_mask, grids[name]))
        single[name] = [longest_run(stereo.common_mask(masks, r)) for r in range(len(masks) - 3)]
    pairs = {}
    for pair in stereo.MENU:
        left, right = (grids[name] for name in pair)
        pairs["/".join(pair)] = {
            "four_rows": {w: geometry(stereo.plan(left, right, w), w, 2) for w in range(1, 13)},
            "two_rows": {w: geometry(two_row_plan(left, right, w), w, 2) for w in range(1, 13)},
        }
    nominated = pairs["/".join(stereo.TARGET)]["two_rows"]
    width = max((w for w in range(6, 13) if nominated[w][2] > 0), default=None)
    return {"width": width, "panel_four_row_longest_runs": single, "pairs": pairs,
            "geometry_fields": ["bands", "bands_with_nonzero", "disjoint_band_pairs", "disjoint_shift_assignments"]}


def compare_row(a, b, col, d, width):
    return sum(left == right for left, right in zip(a[col:col + width], b[col + d:col + d + width]))


def scan(left, right, bands, width):
    regions, eligible = [], []
    for (row, col), shifts in bands.items():
        scores = [{d: compare_row(left[r], right[r], col, d, width) for d in shifts} for r in (row, row + 1)]
        shifts_learned = [max(row_scores, key=row_scores.get) for row_scores in scores]
        record = {"band": [row, col], "learned": shifts_learned,
                  "eligible_shifts": shifts, "scores": [[side[d] for d in shifts] for side in scores]}
        regions.append(record)
        if shifts_learned[0] != shifts_learned[1] or shifts_learned[0] == 0:
            continue
        d = shifts_learned[0]
        held = [[side[d], side[0], side[-d]] for side in scores]
        margin = min(min(m - (2 * width + 2) // 3, m - z - (width + 5) // 6, m - r - (width + 5) // 6)
                     for m, z, r in held)
        record.update({"held_matches": held, "margin": margin})
        eligible.append(record)
    best_rank = None
    best = None
    evaluated = qualified = 0
    for a, b in itertools.combinations(eligible, 2):
        d, e = a["learned"][0], b["learned"][0]
        if d == e or not stereo.separate(a["band"], d, b["band"], e, width):
            continue
        evaluated += 1
        low, high = sorted((a["margin"], b["margin"]))
        qualified += low >= 0
        total = sum(row[0] for record in (a, b) for row in record["held_matches"])
        rank = (low, high, total)
        if best_rank is None or rank > best_rank:
            best_rank, best = rank, [a, b]
    return {"score": None if best_rank is None else best_rank[0], "best_two": best,
            "reciprocal_regions": len(eligible), "reciprocal_pairs": evaluated,
            "qualifying_pairs": qualified, "regions": regions}


def triangle_groups(grids):
    original = json.loads(stereo.DATA.read_text())["messages"]
    panel_groups = {}
    for name, grid in grids.items():
        source = f"{'east' if name[0] == 'E' else 'west'}{name[1]}"
        groups = defaultdict(list)
        for triangle in original[source]["trigrams"]:
            sites = triangle["coordinates"]
            eligible = [grid[r][c] is not None for r, c in sites]
            assert all(eligible) or not any(eligible)
            if all(eligible):
                groups[triangle["row_pair"], triangle["type"] != "up"].append(sites)
        panel_groups[name] = [groups[key] for key in sorted(groups)]
    return panel_groups


def shuffle_triangles(grid, groups, rng):
    shuffled = [row.copy() for row in grid]
    for group in groups:
        digits = [tuple(grid[r][c] for r, c in sites) for sites in group]
        rng.shuffle(digits)
        for sites, values in zip(group, digits):
            for (r, c), value in zip(sites, values):
                shuffled[r][c] = value
    return shuffled


def eye_test(grids, width, groups):
    plans = {pair: two_row_plan(*(grids[name] for name in pair), width) for pair in stereo.MENU}
    reports = {"/".join(pair): scan(*(grids[name] for name in pair), plans[pair], width) for pair in stereo.MENU}
    null_reports = {}
    for arm, seed in (("rows", ROW_SEED), ("triangles", TRIANGLE_SEED)):
        rng = random.Random(seed)
        draws = []
        for _ in range(DRAWS):
            if arm == "rows":
                shuffled = {n: stereo.shuffle_grid(grids[n], rng) for n in stereo.EAST}
            else:
                shuffled = {n: shuffle_triangles(grids[n], groups[n], rng) for n in stereo.EAST}
            draws.append([scan(shuffled[a], shuffled[b], plans[a, b], width)["score"] for a, b in stereo.MENU])
        maxima = [max(row, key=stereo.score_value) for row in draws]
        null_reports[arm] = {"seed": seed, "maxima": maxima, "pair_scores": draws}
        for report in reports.values():
            exceed = sum(stereo.score_value(value) >= stereo.score_value(report["score"]) for value in maxima)
            report[f"{arm}_exceedances"] = exceed
            report[f"{arm}_tail"] = (1 + exceed) / (DRAWS + 1)
    return {"pair_menu": stereo.MENU, "pairs": reports, "nulls": null_reports}


def control_test(grids, width, groups):
    name_a, name_b = stereo.TARGET
    mask_a, mask_b = [[list(map(lambda pupil: pupil is not None, row)) for row in grids[name]]
                      for name in stereo.TARGET]
    bands = two_row_plan(grids[name_a], grids[name_b], width)
    known = [(a, d, b, e) for a, b in itertools.combinations(bands, 2) for d in bands[a] for e in bands[b]
             if d and e and d != e and stereo.separate(a, d, b, e, width)]
    rng = random.Random(CONTROL_SEED)
    cases, packets = [], []
    calls = defaultdict(int)
    recovered_by_dose = [0] * 4
    for dose in range(4):
        for case in range(24):
            a, d, b, e = rng.choice(known)
            source, background = [[[rng.randrange(5) if allowed else None for allowed in row]
                                   for row in mask] for mask in (mask_a, mask_b)]
            target = [line.copy() for line in background]
            for (row, col), shift in ((a, d), (b, e)):
                for r in (row, row + 1):
                    errors = rng.sample(range(width), dose)
                    for j in range(width):
                        change = rng.randrange(1, 5) if j in errors else 0
                        target[r][col + shift + j] = (source[r][col + j] + change) % 5
            alternatives = {"plant": target}
            if dose == 0:
                common = next((s for s in stereo.SHIFTS if s and s in bands[a] and s in bands[b]), 1)
                alternatives["constant"] = constant_image(source, background, common)
                alternatives["rows"] = stereo.shuffle_grid(target, rng)
                alternatives["triangles"] = shuffle_triangles(target, groups[name_b], rng)
            results = {arm: scan(source, twin, bands, width) for arm, twin in alternatives.items()}
            plant = results["plant"]
            found = plant["qualifying_pairs"] > 0 and all(
                region["learned"][0] == shift and region["band"][0] == row and abs(region["band"][1] - col) <= 1
                for region, ((row, col), shift) in zip(plant["best_two"], ((a, d), (b, e))))
            recovered_by_dose[dose] += found
            for arm, result in results.items():
                calls[arm] += result["qualifying_pairs"] > 0
            cases.append({"case": case, "dose": dose, "truth": [[*a, d], [*b, e]], "recovered": found,
                          "arms": {arm: {k: v for k, v in report.items() if k != "regions"}
                                   for arm, report in results.items()}})
            packets.append({"source": source, "alternatives": alternatives})
    stereo.write(stereo.GENERATED / "two_row_control_packets.json", packets)
    return {"width": width, "seed": CONTROL_SEED, "geometry_assignments": len(known),
            "recovered_by_dose": recovered_by_dose, "calls": dict(calls), "cases": cases,
            "qualified": min(recovered_by_dose[:2]) >= 18 and all(calls[arm] <= 2 for arm in
                                                               ("constant", "rows", "triangles"))}


def constant_image(source, background, shift):
    target = [line.copy() for line in background]
    for r, line in enumerate(source):
        for c, pupil in enumerate(line):
            if pupil is not None and 0 <= c + shift < len(target[r]) and target[r][c + shift] is not None:
                target[r][c + shift] = pupil
    return target


def main(stage):
    start, tick = stereo.now(), time.monotonic()
    grids, _ = stereo.eye_grids()
    if stage == "geometry":
        result = frontier(grids)
    else:
        width = json.loads((stereo.RESULT / "frontier.json").read_text())["width"]
        assert width is not None
        groups = triangle_groups(grids)
        result = (control_test if stage == "controls" else eye_test)(grids, width, groups)
    result.update({"start_utc": start, "end_utc": stereo.now(), "seconds": time.monotonic() - tick})
    stereo.write(stereo.RESULT / ("frontier.json" if stage == "geometry" else f"two_row_{stage}.json"), result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("geometry", "controls", "eye"))
    main(parser.parse_args().stage)
