"""Audit shared-donor feasibility and title-order specificity on held-out text."""

import math
import random
import time
from dataclasses import replace

from work.W440 import literal, source_windows, trial


GROUPS = {
    "all_nine": tuple(range(9)),
    "E1_W1_E2": (0, 1, 2),
    "E4_W4_E5": (6, 7, 8),
}
DISPLACEMENTS = (0, 2, 8, 24)


def compact_bits(spaced, size):
    flags = spaced.to_bytes(size, "little")
    packed = 0
    for offset in range(8):
        packed |= int.from_bytes(flags[offset::8], "little") << offset
    return packed


def route_mask(path, lag_masks, windows):
    collisions = 0
    for start, lag in source_windows.edges(path):
        collisions |= lag_masks[lag] >> start
    return ((1 << windows) - 1) & ~collisions


def arithmetic_all_starts(shape, declaration, lags, cached_internal, windows):
    internal = 0
    offset = 0
    previous = None
    identity = tuple(range(trial.MOD))
    for width in shape:
        phase = declaration.phase + (offset if declaration.carry else 0)
        path = literal.forward(trial.ALPHABET[:width], (width,), declaration.counts,
                               declaration.direction, False, identity, (),
                               declaration.inverse, phase)
        if path not in cached_internal:
            cached_internal[path] = sum(lags[lag] >> (8 * start) for start, lag in source_windows.edges(path))
        internal += cached_internal[path] >> (8 * offset)
        if previous is not None:
            first = offset + path[0]
            start = min(previous, first)
            internal += lags[abs(previous - first)] >> (8 * start)
        previous = offset + path[-1]
        offset += width
    return (internal & ((1 << (8 * windows)) - 1)).to_bytes(windows, "little")


def inclusive_neighbourhood(mask, distance):
    expanded = mask
    for shift in range(1, distance + 1):
        expanded |= (mask << shift) | (mask >> shift)
    return expanded


def mask_intersection(masks, limit, distance):
    possible = (1 << limit) - 1
    for mask in masks:
        possible &= inclusive_neighbourhood(mask, distance)
    return possible


def merged_intervals(starts, limit, distance):
    merged = []
    for start in starts:
        left, right = max(0, start - distance), min(limit, start + distance + 1)
        if left >= right:
            continue
        if merged and left <= merged[-1][1]:
            merged[-1] = merged[-1][0], max(merged[-1][1], right)
        else:
            merged.append((left, right))
    return merged


def intersect_intervals(left, right):
    i = j = 0
    common = []
    while i < len(left) and j < len(right):
        start, stop = max(left[i][0], right[j][0]), min(left[i][1], right[j][1])
        if start < stop:
            common.append((start, stop))
        if left[i][1] <= right[j][1]:
            i += 1
        else:
            j += 1
    return common


def explicit_shared_root(lists, limit, distance):
    common = [(0, limit)]
    for starts in lists:
        common = intersect_intervals(common, merged_intervals(starts, limit, distance))
    return common


def popcount(value):
    return bin(value).count("1")


def verify_shared(masks, starts, limit, distance):
    admitted = mask_intersection(masks, limit, distance)
    replay = explicit_shared_root(starts, limit, distance)
    assert admitted == sum(((1 << (stop - first)) - 1) << first for first, stop in replay)
    return popcount(admitted)


def tiny_preflight():
    rng = random.Random(20261213440)
    for _ in range(96):
        limit = rng.randint(1, 25)
        distance = rng.randint(0, 7)
        starts = [sorted(rng.sample(range(32), rng.randint(0, 20))) for _ in range(rng.randint(2, 6))]
        expected = sum(all(any(abs(candidate - root) <= distance for candidate in options)
                           for options in starts) for root in range(limit))
        assert expected == verify_shared([sum(1 << start for start in options) for options in starts],
                                         starts, limit, distance)
    return 96


def controls():
    rng = random.Random(20261212440)
    seen = {trial.COUNTS}
    for attempt in range(1, 1001):
        order = list(trial.COUNTS)
        rng.shuffle(order)
        order = tuple(order)
        if order not in seen:
            seen.add(order)
            yield order, attempt
            if len(seen) == 40:
                return
    raise RuntimeError("Title shuffle cap reached")


def prepare_sources(shapes):
    max_lag = max(x + y - 1 for widths in shapes for x, y in zip(widths, widths[1:]))
    prepared = {}
    for language in trial.w060.EDITIONS:
        data = trial.w060.halves(language)[1]
        sums, bits = source_windows.equality_arrays(data, max_lag)
        packed = {lag: compact_bits(spaced, len(data) - lag) for lag, spaced in bits.items()}
        prepared[language] = (len(data), sums, packed)
    return prepared


def inspect_bank(bank, shapes, sources, detailed):
    menu = source_windows.MENU if detailed else source_windows.MENU[:8]
    whole_scores, groups = {}, {}
    for setting in (replace(setting, counts=bank) if setting in source_windows.MENU[:8] else setting
                    for setting in menu):
        hits = {}
        groups[setting.name] = {}
        for language, (length, arithmetic, lag_masks) in sources.items():
            cached_internal = {}
            masks, starts = [], []
            hits[language] = []
            for shape in shapes:
                window_count = length - sum(shape) + 1
                path = source_windows.path_indexed(shape, setting)
                mask = route_mask(path, lag_masks, window_count)
                operations = arithmetic_all_starts(shape, setting, arithmetic, cached_internal, window_count)
                successful = popcount(mask)
                assert successful == operations.count(0)
                hits[language].append(successful)
                if detailed:
                    masks.append(mask)
                    starts.append([i for i, value in enumerate(operations) if value == 0])
            if detailed:
                groups[setting.name][language] = {}
                for name, members in GROUPS.items():
                    limit = length - max(sum(shapes[i]) for i in members) + 1
                    groups[setting.name][language][name] = {
                        "roots": limit,
                        "feasible": {distance: verify_shared([masks[i] for i in members],
                                                             [starts[i] for i in members],
                                                             limit, distance)
                                     for distance in DISPLACEMENTS},
                    }
        whole_scores[setting.name] = {"hits": hits, "product": math.prod(
            hits[language][panel] for language in hits for panel in range(len(shapes)))}
    best = max(whole_scores[setting.name]["product"] for setting in menu[:8])
    return {"bank": bank, "settings": whole_scores, "largest_title_product": best, "coupled_donor": groups}


def main():
    started, start = trial.utc(), time.perf_counter()
    tiny_tests = tiny_preflight()
    panels, _ = trial.load_eyes()
    shapes = tuple(panel.widths for panel in panels)
    sources = prepare_sources(shapes)
    printed = inspect_bank(trial.COUNTS, shapes, sources, detailed=True)
    frozen = trial.json.loads((trial.RESULTS / "source_windows.json").read_text(encoding="utf-8"))["results"]
    for setting, details in printed["settings"].items():
        for language, counts in details["hits"].items():
            assert counts == [row["groups"]["whole"]["counts"][0] for row in frozen[language][setting]["panels"]]
    shuffled = []
    for order, attempts in controls():
        result = inspect_bank(order, shapes, sources, detailed=False)
        shuffled.append({**result, "proposal_number": attempts})
    exceed = sum(record["largest_title_product"] >= printed["largest_title_product"] for record in shuffled)
    receipt = {"start_utc": started, "end_utc": trial.utc(), "elapsed_seconds": time.perf_counter() - start,
               "tiny_checks": tiny_tests, "printed": printed, "shuffled": shuffled,
               "inclusive_upper_tail": {"numerator": exceed + 1, "denominator": len(shuffled) + 1}}
    print(trial.write_json(trial.RESULTS / "conditioned_sources.json", receipt), receipt["elapsed_seconds"])


if __name__ == "__main__":
    main()
