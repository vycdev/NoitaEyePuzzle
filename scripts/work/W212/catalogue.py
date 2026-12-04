"""Extend the four-cell geometry over the atlas and bound intact core coverage."""

import argparse
from collections import Counter
from itertools import combinations, product
from math import comb
import re
import time

from linked import LABELS, MODES, ORDER, PAIRS, ROOT, Leg, removed_blocks
from run import GEN, RESULTS, dump, load, no_double, rng_for, utc
from sensitivity import four_cell_rows
from verify import independent_mask, physical_bodies


ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
ROW = re.compile(
    r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
    r" \| [-\d]+ \| (\d+) \| (\d+)/(\d+) \|"
)


def atlas_rows():
    rows = {}
    for line in ATLAS.read_text(encoding="utf-8").splitlines():
        match = ROW.match(line)
        if match:
            name, a, lo_a, hi_a, b, lo_b, hi_b, width, distinct, repeats = match.groups()
            legs = ((a, int(lo_a), int(hi_a)), (b, int(lo_b), int(hi_b)))
            assert all(hi - lo == int(width) for _, lo, hi in legs)
            assert int(distinct) + int(repeats) == int(width)
            rows[name] = legs, int(distinct)
    assert tuple(rows) == tuple(f"P{i:02d}" for i in range(1, 19))
    for name in PAIRS:
        assert rows[name][0] == tuple((leg.body, *leg.core) for leg in PAIRS[name])
    return rows


def core_relation(panel, named_legs, distinct):
    a, b = [panel[body][lo:hi] for body, lo, hi in named_legs]
    arrows = set(zip(a, b))
    assert len(arrows) == len(set(a)) == len(set(b)) == distinct
    return dict(arrows), {j: i for i, j in arrows}


def side_legs(named_legs, side):
    return tuple(Leg(body, (lo, hi), (lo - 4, lo) if side == "left" else (hi, hi + 4))
                 for body, lo, hi in named_legs)


def footprint(legs):
    return {(leg.body, i) for leg in legs for zone in (leg.core, leg.halo) for i in range(*zone)}


def placements_for_pool(placements, forbidden_core):
    found = set()
    for required, forbidden in placements:
        eligible = set(LABELS) - (forbidden | forbidden_core)
        if not required <= eligible:
            continue
        found.update(tuple(sorted(required.union(extra)))
                     for extra in combinations(sorted(eligible - required), 3 - len(required)))
    return found


def kept_leg(body, leg, blocks):
    lo, hi = leg.core
    if blocks is None or any(a < hi and lo < b for a, b in blocks):
        return None
    lo, hi = leg.halo
    hits = [(a, b) for a, b in blocks if a < hi and lo < b]
    if len(hits) != 1 or hits[0][1] - hits[0][0] != 2 or hits[0][0] < lo or hits[0][1] > hi:
        return None
    positions = [i for i in range(lo, hi) if not hits[0][0] <= i < hits[0][1]]
    return {"positions": positions, "glyphs": [body[i] for i in positions], "block": list(hits[0])}


def greedy_screen(panel, rows):
    states = {}
    successes = {mode: {} for mode in MODES}
    checks = Counter()
    for name, (named_legs, distinct) in rows.items():
        maps = core_relation(panel, named_legs, distinct)
        banned = set(maps[0]) | set(maps[1])
        for side in ("left", "right"):
            key = f"{name}/{side}"
            legs = side_legs(named_legs, side)
            states[key] = {"physical_placements": 0, "core_placements": 0, "pool_shortlist": 0,
                           "linked": [], "constant": []}
            status = states[key]
            if any(not (0 <= leg.halo[0] <= leg.halo[1] <= len(panel[leg.body])) for leg in legs):
                continue
            status["physical_placements"] = 9
            halos = [panel[leg.body][slice(*leg.halo)] for leg in legs]
            placements = four_cell_rows(*halos, maps)
            status["core_placements"] = len(placements)
            shortlist = placements_for_pool(placements, banned)
            status["pool_shortlist"] = len(shortlist)
            for mode in MODES:
                for pool in sorted(shortlist):
                    kept = [kept_leg(panel[leg.body], leg, removed_blocks(panel[leg.body], pool, mode))
                            for leg in legs]
                    checks["body_parse_pair_calls"] += 1
                    if None in kept:
                        continue
                    arrows = sorted(set(zip(*(row["glyphs"] for row in kept))))
                    if len(arrows) == 2 and all(maps[0].get(a) == b and maps[1].get(b) == a for a, b in arrows):
                        status[mode].append({"pool": pool, "legs": kept, "arrows": arrows})
                        successes[mode].setdefault(pool, []).append((key, footprint(legs)))
    totals = {}
    for mode, pools in successes.items():
        totals[mode] = {"sides": sum(bool(row[mode]) for row in states.values()),
                        "distinct_pools": len(pools), "disjoint_side_pairs_max": 0,
                        "disjoint_witness": None}
        for pool, sides in sorted(pools.items()):
            independent = [(key_a, key_b) for (key_a, a), (key_b, b) in combinations(sides, 2)
                           if not a.intersection(b)]
            if len(independent) > totals[mode]["disjoint_side_pairs_max"]:
                totals[mode]["disjoint_side_pairs_max"] = len(independent)
                totals[mode]["disjoint_witness"] = {"pool": pool, "sides": independent}
    return {"states": states, "totals": totals, "counts": dict(checks)}


def mask_body(body, fixed, draw, name):
    rng = rng_for("catalogue-null", draw, name)
    free = [i for i in range(len(body)) if i not in fixed]
    material = [body[i] for i in free]
    candidate = body.copy()
    for attempt in range(1, 100_001):
        sample = rng.sample(material, len(material))
        for i, value in zip(free, sample):
            candidate[i] = value
        if no_double(candidate):
            return candidate, attempt
    raise RuntimeError(f"No acceptance for catalogue null {draw}, {name}")


def fixed_cells(rows):
    fixed = {body: set() for body in ORDER}
    for legs, _ in rows.values():
        for body, lo, hi in legs:
            fixed[body].update(range(lo, hi))
    return fixed


def select_masks(panel, rows, observed, count=399):
    fixed = fixed_cells(rows)
    counts = Counter()
    attempt_max = 0
    samples, stats = [], []
    for draw in range(1, count + 1):
        derived = {}
        for name in ORDER:
            derived[name], attempts = mask_body(panel[name], fixed[name], draw, name)
            counts["attempts"] += attempts
            attempt_max = max(attempt_max, attempts)
            assert Counter(derived[name]) == Counter(panel[name])
            assert all(derived[name][i] == panel[name][i] for i in fixed[name])
        result = greedy_screen(derived, rows)
        samples.append(derived)
        stats.append(result)
    observed_score = observed["totals"]["linked"]["disjoint_side_pairs_max"]
    extreme = sum(stat["totals"]["linked"]["disjoint_side_pairs_max"] >= observed_score for stat in stats)
    compact = {
        "draws": count, "max_attempt": attempt_max, "attempts": counts["attempts"], "extreme": extreme,
        "fixed_cells": {name: len(coords) for name, coords in fixed.items()},
        "inclusive_tail": (1 + extreme) / (count + 1),
        "side_scores": {mode: dict(Counter(stat["totals"][mode]["sides"] for stat in stats))
                        for mode in MODES},
        "disjoint_scores": {mode: dict(Counter(stat["totals"][mode]["disjoint_side_pairs_max"] for stat in stats))
                            for mode in MODES},
        "map_positive_sides": dict(Counter(sum(bool(s["core_placements"]) for s in stat["states"].values())
                                           for stat in stats)),
    }
    return samples, stats, compact


def intact_direct(panel, rows):
    maxima = {mode: {"intact": -1, "pool": None, "ties": 0} for mode in MODES}
    hist = {mode: Counter() for mode in MODES}
    complete = {mode: set() for mode in MODES}
    marker_only_maximum = 0
    row_labels = {
        name: {label for body, lo, hi in legs for label in panel[body][lo:hi]}
        for name, (legs, _) in rows.items()
    }
    for pool in combinations(LABELS, 3):
        pool = frozenset(pool)
        possible = [name for name, labels in row_labels.items() if not labels.intersection(pool)]
        marker_only_maximum = max(marker_only_maximum, len(possible))
        for mode in MODES:
            blocks = {}
            for body in ORDER:
                result = removed_blocks(panel[body], pool, mode)
                if result is None:
                    break
                blocks[body] = result
            if len(blocks) != len(ORDER):
                continue
            intact = [name for name in possible if all(
                not any(a < hi and lo < b for a, b in blocks[body]) for body, lo, hi in rows[name][0]
            )]
            score = len(intact)
            hist[mode][score] += 1
            if score == len(rows):
                complete[mode].add(tuple(sorted(pool)))
            if score > maxima[mode]["intact"]:
                maxima[mode] = {"intact": score, "pool": sorted(pool), "ties": 1,
                                "names": intact, "blocks": blocks}
            elif score == maxima[mode]["intact"]:
                maxima[mode]["ties"] += 1
    return maxima, hist, marker_only_maximum, complete


def bit_slots(panel):
    masks = {body: [0] * len(LABELS) for body in ORDER}
    for body, stream in panel.items():
        for i, label in enumerate(stream):
            masks[body][label] |= 1 << i
    return masks


def span_mask(lo, hi):
    return ((1 << (hi - lo)) - 1) << lo


def mask_runs(reserved):
    found = []
    remaining = reserved
    while remaining:
        first = (remaining & -remaining).bit_length() - 1
        stop = first + 1
        while remaining & (1 << stop):
            stop += 1
        if stop - first > 4:
            return None
        found.append((first, stop))
        remaining &= ~span_mask(first, stop)
    return found


def bit_deletions(reserved, length, mode):
    runs = mask_runs(reserved)
    if runs is None:
        return None
    widths = [b - a for a, b in runs]
    if widths and mode == "constant":
        short, extra = divmod(sum(widths), len(widths))
        widths = [short] * (len(widths) - extra) + [short + 1] * extra
    removal = reserved
    for (_, stop), width in zip(runs, widths):
        filler = span_mask(stop, stop + width)
        if filler & reserved or stop + width > length:
            return None
        removal |= filler
    return removal


def intact_mask_replay(panel, rows):
    label_at = bit_slots(panel)
    all_cores = [[(body, span_mask(lo, hi)) for body, lo, hi in legs]
                 for legs, _ in rows.values()]
    hist = {mode: Counter() for mode in MODES}
    marker_only_maximum = 0
    for a, b, c in combinations(LABELS, 3):
        chosen = {body: masks[a] | masks[b] | masks[c] for body, masks in label_at.items()}
        intact_markers = sum(not any(chosen[body] & mask for body, mask in row) for row in all_cores)
        marker_only_maximum = max(marker_only_maximum, intact_markers)
        for mode in MODES:
            removed = {}
            for body, bitmap in chosen.items():
                cut = bit_deletions(bitmap, len(panel[body]), mode)
                if cut is None:
                    break
                removed[body] = cut
            if len(removed) == len(ORDER):
                score = sum(not any(removed[body] & mask for body, mask in row) for row in all_cores)
                hist[mode][score] += 1
    return hist, marker_only_maximum


def validate_global(panel, rows, maxima, hist, marker_limit):
    replayed, marker_replay = intact_mask_replay(panel, rows)
    assert hist == replayed and marker_limit == marker_replay
    for mode in MODES:
        witness = maxima[mode]
        assert witness["intact"] == max(hist[mode]) and witness["ties"] == hist[mode][witness["intact"]]
        bits = {}
        for body in ORDER:
            cuts = independent_mask(panel[body], set(witness["pool"]), mode)
            assert cuts == witness["blocks"][body]
            bits[body] = {i for lo, hi in cuts for i in range(lo, hi)}
        actual = [name for name, (legs, _) in rows.items()
                  if all(not bits[body].intersection(range(lo, hi)) for body, lo, hi in legs)]
        assert actual == witness["names"]


def analyse_catalogue():
    rows = atlas_rows()
    observed, physical = physical_bodies()
    primary = load(GEN / "eye_and_null_panels.json")[0]
    assert primary == observed
    scored = greedy_screen(observed, rows)
    samples, stats, null = select_masks(observed, rows, scored)
    dump(GEN / "catalogue_samples_and_stats.json", {"samples": samples, "stats": stats})
    maxima, hist, marker_limit, complete = intact_direct(observed, rows)
    validate_global(observed, rows, maxima, hist, marker_limit)
    fixed = fixed_cells(rows)
    used = {observed[body][i] for body, coords in fixed.items() for i in coords}
    all_sides = {
        "protected_cells": sum(map(len, fixed.values())), "labels_used_in_cores": sorted(used),
        "unused_labels": sorted(set(LABELS) - used), "menu": comb(len(LABELS), 3),
        "marker_only_maximum": marker_limit, "modes": maxima,
        "intact_histogram": {mode: dict(sorted(values.items())) for mode, values in hist.items()},
        "all_cores_and_flanks": {mode: sorted({(name, hit["pool"]) for name, row in scored["states"].items()
                                               for hit in row[mode] if hit["pool"] in complete[mode]})
                                 for mode in MODES},
    }
    return {"physical": physical, "eye": scored, "null": null, "global_intact": all_sides}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.parse_args()
    start = time.perf_counter()
    cpu = time.process_time()
    report = analyse_catalogue()
    report.update(utc=utc(), seconds=time.perf_counter() - start, cpu_seconds=time.process_time() - cpu)
    dump(RESULTS / "catalogue.json", report)
    print({"side_scores": report["eye"]["totals"], "null": report["null"],
           "global_maximum": {mode: row["intact"] for mode, row in report["global_intact"]["modes"].items()},
           "unused": report["global_intact"]["unused_labels"], "seconds": report["seconds"]}, flush=True)
