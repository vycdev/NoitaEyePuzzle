#!/usr/bin/env python3
"""Cost abrupt atlas boundaries with the core map fixed and two conditional nulls."""

import json
import random
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations

from replay import BODY_ORDER, digest, read_atlas_columns, read_json_sequences, write_json
from screen import has_double, optimal_deletions


WIDTH = 8
PREFIX = 24
REPLICATES = 399
SHUFFLE_LIMIT = 10000


def chart(left, right, omit=()):
    forward = {}
    inverse = {}
    for cell, (source, target) in enumerate(zip(left, right)):
        if cell in omit:
            continue
        if forward.setdefault(source, target) != target or inverse.setdefault(target, source) != source:
            return None
    return forward, inverse


def flank_cost(left, right, forward, inverse):
    free_left, free_right = [], []
    forced = []
    for cell, (source, target) in enumerate(zip(left, right)):
        if source in forward or target in inverse:
            if forward.get(source) != target:
                forced.append(cell)
        else:
            free_left.append(source)
            free_right.append(target)
    return len(forced) + len(optimal_deletions(free_left, free_right)[0]), forced


def brute_flank(left, right, core_left, core_right):
    # Read the retained flank first, then append the entire protected core.
    # A full pairwise bijection is the only criterion for each candidate subset.
    for count in range(len(left) + 1):
        for removed in combinations(range(len(left)), count):
            if chart(left + core_left, right + core_right, removed) is not None:
                return count
    raise AssertionError("deleting the entire flank must leave the exact core")


def check_controls():
    core_left = [0, 1, 0, 2, 1, 2]
    core_right = [9, 8, 9, 7, 8, 7]
    left = [0, 1, 3, 0, 2, 3, 1, 2]
    controls = [
        ("clean", [9, 8, 6, 9, 7, 6, 8, 7], 0),
        ("single", [6, 8, 6, 9, 7, 6, 8, 7], 1),
        ("multiple", [6, 7, 6, 9, 7, 8, 7, 8], 5),
        # A match for a new-to-new arrow can tie another arrow, so four
        # independent new-label cells are not guaranteed compatible.
        ("new_label_collision", [9, 8, 6, 9, 7, 5, 8, 7], 1),
    ]
    report = {}
    for name, right, expected in controls:
        cost, _ = flank_cost(left, right, *chart(core_left, core_right))
        brute = brute_flank(left, right, core_left, core_right)
        assert cost == brute == expected
        report[name] = cost
    return report


def geometry(bodies, entries):
    protected = {body: set(range(PREFIX)) for body in BODY_ORDER}
    for _, source, target in entries:
        for name, lo, hi in (source, target):
            protected[name].update(range(lo, hi))

    refs = []
    for id_, source, target in entries:
        left_body, left_lo, left_hi = source
        right_body, right_lo, right_hi = target
        src, dst = bodies[left_body], bodies[right_body]
        left_core, right_core = src[left_lo:left_hi], dst[right_lo:right_hi]
        map_ = chart(left_core, right_core)
        assert map_ is not None
        sides = [
            ("left", left_lo - 1, right_lo - 1, left_lo - WIDTH, right_lo - WIDTH),
            ("right", left_hi, right_hi, left_hi, right_hi),
        ]
        for side, boundary_l, boundary_r, start_l, start_r in sides:
            if 0 <= boundary_l < len(src) and 0 <= boundary_r < len(dst):
                protected[left_body].add(boundary_l)
                protected[right_body].add(boundary_r)
                assert chart(left_core + [src[boundary_l]], right_core + [dst[boundary_r]]) is None
            available = (
                0 <= start_l <= len(src) - WIDTH and 0 <= start_r <= len(dst) - WIDTH
            )
            refs.append({
                "id": id_,
                "side": side,
                "left": [left_body, start_l, start_l + WIDTH],
                "right": [right_body, start_r, start_r + WIDTH],
                "left_core": left_core,
                "right_core": right_core,
                "map": map_,
                "in_body": available,
            })
    return protected, refs


def shift_options(values, before, after):
    legal = []
    for offset in range(len(values)):
        rotated = values[offset:] + values[:offset]
        if not has_double(before + rotated + after):
            legal.append((offset, rotated))
    assert legal and legal[0][0] == 0
    return legal


def free_runs(bodies, protected):
    runs = []
    movable = {body: set() for body in BODY_ORDER}
    for name in BODY_ORDER:
        seq = bodies[name]
        fences = [-1] + sorted(protected[name]) + [len(seq)]
        for before, after in zip(fences, fences[1:]):
            lo, hi = before + 1, after
            if hi <= lo:
                continue
            values = seq[lo:hi]
            start_join = seq[before:lo] if before >= 0 else []
            end_join = seq[after:after + 1]
            options = shift_options(values, start_join, end_join)
            for _, shifted in options:
                movable[name].update(lo + cell for cell, pair in enumerate(zip(values, shifted))
                                     if pair[0] != pair[1])
            runs.append({
                "name": name, "lo": lo, "hi": hi, "values": values,
                "before": start_join, "after": end_join, "rotations": options,
            })
    return runs, movable


def eligible_flank(ref, movable):
    if not ref["in_body"]:
        return "out_of_body"
    for name, lo, hi in (ref["left"], ref["right"]):
        if not movable[name].isdisjoint(range(lo, hi)):
            return "eligible"
    return "invariant"


def set_flank_status(refs, movable):
    for ref in refs:
        ref["status"] = eligible_flank(ref, movable)


def shuffled_run(run, rng):
    values = run["values"].copy()
    for attempt in range(1, SHUFFLE_LIMIT + 1):
        rng.shuffle(values)
        if not has_double(run["before"] + values + run["after"]):
            return attempt, values
    raise RuntimeError(f"shuffle cap for {run['name']} [{run['lo']},{run['hi']})")


def draw(bodies, protected, runs, mode, rng):
    packet = {name: seq.copy() for name, seq in bodies.items()}
    attempts = []
    for run in runs:
        name, lo, hi = run["name"], run["lo"], run["hi"]
        if mode == "rotation":
            _, values = rng.choice(run["rotations"])
        else:
            attempt, values = shuffled_run(run, rng)
            attempts.append(attempt)
        assert Counter(values) == Counter(run["values"])
        packet[name][lo:hi] = values
    for name in BODY_ORDER:
        assert all(packet[name][pos] == bodies[name][pos] for pos in protected[name])
        assert all(a != b for a, b in zip(packet[name], packet[name][1:]))
    return packet, attempts


def score(packet, refs, keep_rows=False):
    counts = Counter()
    hits = set()
    records = []
    for ref in refs:
        if ref["status"] == "out_of_body":
            continue
        left_name, left_lo, left_hi = ref["left"]
        right_name, right_lo, right_hi = ref["right"]
        left = packet[left_name][left_lo:left_hi]
        right = packet[right_name][right_lo:right_hi]
        cost, forced = flank_cost(left, right, *ref["map"])
        assert brute_flank(left, right, ref["left_core"], ref["right_core"]) == cost
        outermost = len(left) - 1 if ref["side"] == "left" else 0
        assert outermost in forced
        if ref["status"] == "eligible":
            counts[cost] += 1
            if cost == 1:
                hits.add((left_name, right_name))
        if keep_rows:
            records.append({key: ref[key] for key in ("id", "side", "left", "right", "status")}
                           | {"cost": cost, "forced_deletions": forced})
    result = {"costs": counts, "hits": counts[1], "hit_pairs": sorted(hits)}
    if keep_rows:
        result["rows"] = records
    return result


def compare_nulls(bodies, protected, runs, refs, observed):
    refs = [ref for ref in refs if ref["status"] == "eligible"]
    output = {}
    for mode, seed in (("rotation", 74022026), ("shuffle", 74032026)):
        rng = random.Random(seed)
        all_attempts = []
        samples = []
        for _ in range(REPLICATES):
            packet, attempts = draw(bodies, protected, runs, mode, rng)
            all_attempts.extend(attempts)
            samples.append({"packet_sha256": digest(packet), **score(packet, refs)})
        exceed = sum(row["hits"] >= observed["hits"] for row in samples)
        output[mode] = {
            "seed": seed,
            "draws": samples,
            "exceedances": exceed,
            "tail": str(Fraction(exceed + 1, REPLICATES + 1)),
            "attempts": dict(sorted(Counter(all_attempts).items())),
        }
    return output


def main():
    started = time.perf_counter()
    controls = check_controls()
    bodies = {body: seq[1:] for body, seq in read_json_sequences().items()}
    entries = read_atlas_columns()
    protected, refs = geometry(bodies, entries)
    runs, movable = free_runs(bodies, protected)
    set_flank_status(refs, movable)
    observed = score(bodies, refs, keep_rows=True)
    nulls = compare_nulls(bodies, protected, runs, refs, observed)
    verdict = "NOTHING"
    if observed["hits"]:
        enough_pairs = len(observed["hit_pairs"]) >= 2
        both_pass = all(Fraction(null["tail"]) <= Fraction(1, 20) for null in nulls.values())
        verdict = "SIGNAL" if enough_pairs and both_pass else "UNCLEAR"
    report = {
        "width": WIDTH,
        "controls": controls,
        "dispositions": Counter(ref["status"] for ref in refs),
        "protected_cells": {name: len(cells) for name, cells in protected.items()},
        "free_runs": len(runs),
        "nonconstant_rotation_runs": sum(len(run["rotations"]) > 1 for run in runs),
        "observed": observed,
        "nulls": nulls,
        "verdict": verdict,
        "wall_seconds": round(time.perf_counter() - started, 6),
    }
    write_json("flanks.json", report)
    print(json.dumps({key: value for key, value in report.items() if key not in ("observed", "nulls")}))
    print(json.dumps({key: value for key, value in observed.items() if key != "rows"}))
    print(json.dumps({mode: result["tail"] for mode, result in nulls.items()}))


if __name__ == "__main__":
    main()
