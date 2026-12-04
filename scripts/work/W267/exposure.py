"""W267 follow-up B: exact atlas split exposure by two counting routes."""

import json
import time
from array import array
from collections import Counter, defaultdict

from replay import ATLAS, OUT, PERIODS, eye_records, geometry, physical_bodies, sha, utc


FULL = (1 << 18) - 1
ORIGINAL = (1 << 9) - 1
FLOOR = 8


def size(mask):
    # Python 3.9 on the worker has no int.bit_count.
    return bin(mask).count("1")


def leg_bit(name):
    return 1 << (int(name[1:]) - 1)


def chart_key(p, left, right, glyph):
    return left[1] % p, right[1] % p, glyph


def substrata(histogram):
    """For each leg set, sum the weights of all of its subsets."""
    totals = array("H", [0]) * (FULL + 1)
    for key, weight in histogram.items():
        totals[key] = weight
    stride = 1
    while stride <= FULL:
        for start in range(0, FULL + 1, 2 * stride):
            for target in range(start + stride, start + 2 * stride):
                totals[target] += totals[target - stride]
        stride *= 2
    return totals


def zeta_route(records, frames, period):
    incidence = defaultdict(int)
    pair_rows = defaultdict(int)
    source_key_rows = defaultdict(int)
    for name, a, b in records:
        bit = leg_bit(name)
        incidence[a] |= bit
        incidence[b] |= bit
        pair_rows[a, b] |= bit
        x, y = frames[a[0]][a[1]], frames[b[0]][b[1]]
        if x < 25 and y < 25:
            source_key_rows[chart_key(period, a, b, x)] |= bit
    assert len({frozenset(pair) for pair in pair_rows}) == len(pair_rows)

    all_equal = Counter()
    center_equal = Counter()
    mapped_delta = Counter()
    for a, b in pair_rows:
        dependency = incidence[a] | incidence[b]
        equal = (b[1] - a[1]) % period == 0
        if equal:
            all_equal[dependency] += 1
        x, y = frames[a[0]][a[1]], frames[b[0]][b[1]]
        if x < 25 and y < 25:
            if equal:
                center_equal[dependency] += 1
            same_key = source_key_rows[chart_key(period, a, b, x)]
            mapped_delta[dependency] += 1
            mapped_delta[dependency | same_key] -= 1

    # The transform is linear but initial signed coefficients may be negative.
    # Transform the positive and negative parts separately with unsigned counts.
    all_counts = substrata(all_equal)
    center_counts = substrata(center_equal)
    positive = substrata(+mapped_delta)
    negative = substrata(-mapped_delta)
    return (all_counts, center_counts, positive, negative)


def unions(atoms):
    result = [0] * (FULL + 1)
    for mask in range(1, FULL + 1):
        one = mask & -mask
        result[mask] = result[mask ^ one] | atoms[one.bit_length() - 1]
    return result


def edge_route(records, pupils, frames, p):
    rows_by_leg = [[] for _ in range(18)]
    unique = {}
    for name, source, target in records:
        rows_by_leg[int(name[1:]) - 1].append((source, target))
        unique.setdefault(tuple(sorted((source, target))), (source, target))

    distinct = list(unique.values())
    all_blocked, center_blocked, training_keys = [], [], []
    both_center = lambda pair: all(pupils[panel][cell][-1] == 0 for panel, cell in pair)
    centers = [pair for pair in distinct if both_center(pair)]
    center_ids = {pair: j for j, pair in enumerate(centers)}
    equal_edges = sum(1 << i for i, (a, b) in enumerate(distinct) if a[1] % p == b[1] % p)
    equal_centers = sum(1 << i for i, (a, b) in enumerate(centers) if a[1] % p == b[1] % p)
    key_centers = defaultdict(int)
    for i, (a, b) in enumerate(centers):
        key_centers[chart_key(p, a, b, frames[a[0]][a[1]])] |= 1 << i
    for rows in rows_by_leg:
        cells = set().union(*rows)
        all_blocked.append(sum(1 << i for i, (a, b) in enumerate(distinct) if a in cells or b in cells))
        center_blocked.append(sum(1 << i for i, (a, b) in enumerate(centers) if a in cells or b in cells))
        allowed = 0
        for a, b in rows:
            if (a, b) in center_ids:
                allowed |= key_centers[chart_key(p, a, b, frames[a[0]][a[1]])]
        training_keys.append(allowed)
    return equal_edges, equal_centers, unions(all_blocked), unions(center_blocked), unions(training_keys)


def literal_witness(records, frames, pupils, period, mask):
    train = {tuple(sorted((a, b))): (a, b) for leg, a, b in records if leg_bit(leg) & mask}
    occupied = {cell for a, b in train.values() for cell in (a, b)}
    held = {tuple(sorted((a, b))): (a, b) for leg, a, b in records
            if not leg_bit(leg) & mask and a not in occupied and b not in occupied}
    assert all(occupied.isdisjoint(pair) for pair in held.values())
    both_center = lambda edge: all(pupils[i][j][-1] == 0 for i, j in edge)
    key = lambda a, b: (a[1] % period, b[1] % period, frames[a[0]][a[1]])
    learned = {key(a, b) for a, b in train.values() if both_center((a, b))}
    diagonal = [pair for pair in held.values() if pair[0][1] % period == pair[1][1] % period]
    center_diagonal = [pair for pair in diagonal if both_center(pair)]
    mapped = [pair for pair in held.values() if both_center(pair) and key(*pair) in learned]
    return {"training_legs": [f"P{i + 1:02}" for i in range(18) if mask & (1 << i)],
            "training_pairs": len(train), "held_pairs": len(held),
            "counts": [len(diagonal), len(center_diagonal), len(mapped)],
            "center_diagonal_examples": center_diagonal[:8], "mapped_examples": mapped[:8]}


def count_period(records, frames, pupils, period):
    tick = time.monotonic()
    all_counts, center_counts, positive, negative = zeta_route(records, frames, period)
    zeta_seconds = time.monotonic() - tick
    tick = time.monotonic()
    d_all, d_center, blocks_all, blocks_center, trained = edge_route(records, pupils, frames, period)
    route_setup_seconds = time.monotonic() - tick
    maxima = [(-1, None)] * 3
    best = (-1, -1), None
    qualifies = Counter()
    by_size = Counter()
    original = None
    for training in range(1, FULL):
        excluded = FULL ^ training
        result = all_counts[excluded], center_counts[excluded], positive[excluded] - negative[excluded]
        available = ~blocks_center[training]
        other = size(d_all & ~blocks_all[training]), size(d_center & available), size(trained[training] & available)
        assert result == other
        if training == ORIGINAL:
            original = result
        for j, value in enumerate(result):
            if value > maxima[j][0]:
                maxima[j] = value, training
        raw, diagonal, mapped = result
        joint = min(diagonal, mapped), diagonal + mapped
        if joint > best[0]:
            best = joint, training
        qualifies["all_diagonal"] += raw >= FLOOR
        qualifies["center_diagonal"] += diagonal >= FLOOR
        qualifies["optimistic_mapped"] += mapped >= FLOOR
        qualifies["both_center_floors"] += min(diagonal, mapped) >= FLOOR
        if min(diagonal, mapped) >= FLOOR:
            by_size[size(training)] += 1
        if training % 16384 == 0 and time.monotonic() - tick > 180:
            raise TimeoutError("split census exceeded the frozen budget")
    assert original is not None and time.monotonic() - tick <= 180 and zeta_seconds <= 180
    route_and_comparison_seconds = time.monotonic() - tick
    witnesses = {}
    for j, (field, (expected, mask)) in enumerate(zip(("all_diagonal", "center_diagonal", "optimistic_mapped"), maxima)):
        witness = literal_witness(records, frames, pupils, period, mask)
        assert witness["counts"][j] == expected
        witnesses[field] = witness
    witness = literal_witness(records, frames, pupils, period, best[1])
    assert (min(witness["counts"][1:]), sum(witness["counts"][1:])) == best[0]
    witnesses["best_joint"] = witness
    return {"frozen_split_counts": original, "maxima": [val for val, _ in maxima], "number_at_floor": dict(qualifies),
            "both_floors_by_training_leg_count": dict(sorted(by_size.items())),
            "witnesses": witnesses, "zeta_seconds": zeta_seconds, "edge_setup_seconds": route_setup_seconds,
            "direct_and_comparison_seconds": route_and_comparison_seconds}


def main():
    started, tick = utc(), time.monotonic()
    records = eye_records()
    frames, pupils = physical_bodies()
    (train, train_info), (held, held_info) = geometry(records, 9)
    original = literal_witness(records, frames, pupils, 3, ORIGINAL)
    assert [original["training_pairs"], original["held_pairs"]] == [len(train), len(held)]
    assert (train_info["unique"], held_info["unique"]) == (len(train), len(held))
    periods = {p: count_period(records, frames, pupils, p) for p in PERIODS}
    output = {"started": started, "atlas_sha256": sha(ATLAS), "splits_per_period": FULL - 1,
              "periods": periods, "checked_metric_cells": 3 * len(periods) * (FULL - 1),
              "finished": utc(), "seconds": time.monotonic() - tick}
    (OUT / "exposure.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({p: {k: row[k] for k in ("maxima", "number_at_floor")} for p, row in periods.items()}))


if __name__ == "__main__":
    main()
