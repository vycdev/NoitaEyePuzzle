"""Conditional two-depth test after supplying the observed zero-shift strip."""

import argparse
import itertools
import json
import random
import time
from collections import Counter
from functools import lru_cache

import stereo
import two_rows


WIDTHS = tuple(range(6, 13))
FROZEN = {"E4": {2, 3}, "E5": {2, 3}}
DRAWS = 399
SEEDS = {"rows": 339120506, "triangles": 339120507, "controls": 339120508}


def strips(left, right, width):
    result = {}
    for r in range(0, min(len(left), len(right)) - 1, 2):
        a = stereo.row_mask(left[r]) & stereo.row_mask(left[r + 1])
        b = stereo.row_mask(right[r]) & stereo.row_mask(right[r + 1])
        for c in range(len(left[r]) - width + 1):
            run = ((1 << width) - 1) << c
            if a & run != run:
                continue
            options = []
            for d in stereo.SHIFTS:
                if c + d >= 0:
                    shifted = ((1 << width) - 1) << (c + d)
                    if b & shifted == shifted:
                        options.append(d)
            if len(options) >= 1:
                result[r, c] = tuple(options)
    return result


def combined_plan(left, right):
    result = {}
    for width in WIDTHS:
        bands = strips(left, right, width)
        joint = []
        for a, b in itertools.combinations(bands, 2):
            if a[0] == b[0]:
                continue
            common = tuple(d for d in bands[a] if d in bands[b])
            if len(common) >= 2:
                joint.append((a, b, common))
        result[width] = joint
    return result


def count(left, right, width, row, col, d):
    return sum(a == b for a, b in zip(left[row][col:col + width], right[row][col + d:col + d + width]))


def scan(left, right, plan):
    @lru_cache(maxsize=None)
    def agreement(width, band, d, held):
        row, col = band
        return count(left, right, width, row + held, col, d)

    @lru_cache(maxsize=None)
    def learn(width, band, common):
        return max(common, key=lambda d: agreement(width, band, d, 0))

    settings = {}
    global_selection = None
    global_rank = None
    for width, combinations in plan.items():
        same = (2 * width + 2) // 3
        gain = (width + 5) // 6
        settings[width] = {"geometry": len(combinations), "different_learned": 0,
                           "calls": 0, "best": None, "rank": None}
        report = settings[width]
        for a, b, options in combinations:
            d, e = (learn(width, band, options) for band in (a, b))
            if d == e:
                continue
            report["different_learned"] += 1
            match_a, match_b = agreement(width, a, d, 1), agreement(width, b, e, 1)
            rival_a, rival_b = agreement(width, a, e, 1), agreement(width, b, d, 1)
            margin_a = min(match_a - same, match_a - rival_a - gain)
            margin_b = min(match_b - same, match_b - rival_b - gain)
            low, high = sorted((margin_a, margin_b))
            rank = (low, high, match_a + match_b, -a[0], -a[1], -d, -b[0], -b[1], -e, -width)
            report["calls"] += low >= 0
            if report["rank"] is None or rank > report["rank"]:
                selection = {"width": width, "eligible_shifts": options, "score": low, "secondary": high,
                             "bands": [[*a, d, agreement(width, a, d, 0), match_a, rival_a, margin_a],
                                       [*b, e, agreement(width, b, e, 0), match_b, rival_b, margin_b]]}
                report.update({"rank": rank, "best": selection})
                if global_rank is None or rank > global_rank:
                    global_rank, global_selection = rank, selection
    if global_rank is not None:
        assert global_selection["score"] == global_rank[0]
    for report in settings.values():
        report.pop("rank")
    return {"best": global_selection, "by_width": settings}


def upper_bound(left, right):
    out = []
    for width in WIDTHS:
        for (row, col), options in strips(left, right, width).items():
            if row == 8 and any(options):
                extend = [(count(left, right, width, row + 1, col, d), d) for d in options if d]
                best = max(match for match, _ in extend)
                out.append({"width": width, "band": [row, col], "max_nonzero_matches": best,
                            "offsets_at_maximum": [d for match, d in extend if match == best]})
    return out


def early_trace():
    original = json.loads(stereo.DATA.read_text())["messages"]
    owners = [{tuple(site): (t["index"], t["value"]) for t in original[f"east{n}"]["trigrams"]
               for site in t["coordinates"]} for n in (5, 4)]
    output = []
    for r in (2, 3):
        for c in range(8):
            a, b = [bank[r, c] for bank in owners]
            equal = original["east5"]["rows"][r][c] == original["east4"]["rows"][r][c]
            output.append({"row": r, "column": c, "raw_trigram_E5": a[0], "raw_trigram_E4": b[0],
                           "same_trigram": a[1] == b[1], "same_pupil": equal})
    return output


def permutation(name, grid, groups, rng, method):
    fixed_rows = FROZEN.get(name, set())
    if method == "triangles":
        return two_rows.shuffle_triangles(grid, [group for group in groups if group[0][0][0] not in fixed_rows], rng)
    randomized = []
    for r, line in enumerate(grid):
        randomized.append(line.copy() if r in fixed_rows else stereo.shuffle_grid([line], rng)[0])
    return randomized


def eye_test(grids):
    plans = {(a, b): combined_plan(grids[a], grids[b]) for a, b in stereo.MENU}
    groups = two_rows.triangle_groups(grids)
    observed = {"/".join(pair): scan(*(grids[n] for n in pair), plans[pair]) for pair in stereo.MENU}
    nulls = {}
    for method in ("rows", "triangles"):
        rng = random.Random(SEEDS[method])
        draws = []
        for _ in range(DRAWS):
            shuffled = {n: permutation(n, grids[n], groups[n], rng, method) for n in stereo.EAST}
            row = []
            for a, b in stereo.MENU:
                result = scan(shuffled[a], shuffled[b], plans[a, b])["by_width"]
                row.extend(report["best"]["score"] if report["best"] is not None else None
                           for report in result.values())
            draws.append(row)
        maxima = [max(row, key=stereo.score_value) for row in draws]
        nulls[method] = {"seed": SEEDS[method], "pair_width_scores": draws, "maxima": maxima}
        for report in observed.values():
            score = report["best"]["score"] if report["best"] is not None else None
            ties = sum(stereo.score_value(m) >= stereo.score_value(score) for m in maxima)
            report[f"{method}_exceedances"] = ties
            report[f"{method}_tail"] = (1 + ties) / (DRAWS + 1)
    return {"pair_menu": stereo.MENU, "widths": WIDTHS, "pairs": observed, "nulls": nulls,
            "target_late_upper_bound": upper_bound(*(grids[name] for name in stereo.TARGET)),
            "early_trace": early_trace()}


def planted_locations(left, right, plan):
    candidates = []
    for a, b, options in plan[8]:
        if a[0] != 2 or b[0] != 8 or 0 not in options:
            continue
        early = max(options, key=lambda d: count(left, right, 8, *a, d))
        aligned = count(left, right, 8, a[0] + 1, a[1], 0)
        if early != 0 or aligned < 6:
            continue
        candidates.extend((a, b, d) for d in options if d and aligned - count(left, right, 8, a[0] + 1, a[1], d) >= 2)
    return candidates


def random_background(grid, rng):
    return [line.copy() if r in (2, 3) else [None if v is None else rng.randrange(5) for v in line]
            for r, line in enumerate(grid)]


def plant_late(left, right, band, offset, rng):
    target = [line.copy() for line in right]
    row, col = band
    for r in (row, row + 1):
        for c in range(col, col + 8):
            target[r][c + offset] = left[r][c]
    changed = col + offset + rng.randrange(8)
    target[row + 1][changed] = (target[row + 1][changed] + rng.randrange(1, 5)) % 5
    return target


def control_test(grids):
    original_left, original_right = (grids[name] for name in stereo.TARGET)
    plan = combined_plan(original_left, original_right)
    candidates = planted_locations(original_left, original_right, plan)
    assert candidates
    rng = random.Random(SEEDS["controls"])
    reports, packets = [], []
    recoveries = 0
    calls = Counter()
    for index in range(24):
        early, late, d = rng.choice(candidates)
        left, right = (random_background(grid, rng) for grid in (original_left, original_right))
        arms = {"plant": plant_late(left, right, late, d, rng),
                "single_depth": plant_late(left, right, late, 0, rng), "early_only": right}
        result = {arm: scan(left, twin, plan)["best"] for arm, twin in arms.items()}
        for arm, choice in result.items():
            calls[arm] += choice is not None and choice["score"] >= 0
        best = result["plant"]
        correct = False
        if best is not None and best["score"] >= 0:
            first, second = best["bands"]
            overlap = min(late[1] + 8, second[1] + best["width"]) - max(late[1], second[1])
            correct = first[0] == early[0] and first[2] == 0 and second[0] == late[0] and second[2] == d and overlap >= 6
        recoveries += correct
        reports.append({"index": index, "planted": [early, late, d], "readout": result, "recovered": correct})
        packets.append({"left": left, "arms": arms})
    stereo.write(stereo.GENERATED / "anchored_packets.json", packets)
    return {"seed": SEEDS["controls"], "legal_plants": candidates, "controls": reports,
            "recoveries": recoveries, "calls": dict(calls),
            "qualified": recoveries >= 18 and calls["single_depth"] <= 2 and calls["early_only"] <= 2}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    started, tick = stereo.now(), time.monotonic()
    grids, _ = stereo.eye_grids()
    result = (control_test if args.stage == "controls" else eye_test)(grids)
    result.update({"start_utc": started, "end_utc": stereo.now(), "seconds": time.monotonic() - tick})
    compact = stereo.RESULT / f"anchored_{args.stage}.json"
    if args.stage == "eye":
        dense = {arm: values.pop("pair_width_scores") for arm, values in result["nulls"].items()}
        stereo.write(stereo.GENERATED / "anchored_null_pair_width_scores.json", dense)
    stereo.write(compact, result)
