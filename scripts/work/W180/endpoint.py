"""Close the long-period endpoint and verify smaller interval obstructions."""

import json
import resource
import sys
import time
from itertools import combinations
from pathlib import Path
from random import Random

from clock import prefix_shuffle
from replay import all_starts, verify_grid
from screen import (
    ARMS, NOTE, PERIODS, PRODUCTS, ROOT, SCALES, WIDTH, digest, plant_packet,
    read_inputs, scan, summarize, utc, write_receipt,
)

SEED = 20262673180
COVER_SCALES = range(1, 42)
ALL_CLASSES = (1 << len(COVER_SCALES)) - 1
OLD_83 = [31, 32, 38, 33, 40, 39, 39, 38]


def distance_class(a, b):
    d = (a - b) % 83
    return min(d, 83 - d)


def lag_classes(body, period):
    classes = {}
    for first in range(len(body)):
        for second in range(first + period, len(body), period):
            distance = distance_class(body[first], body[second])
            if distance:
                classes.setdefault(distance, (first, second))
    return classes


def pair_widths(classes):
    return [1 + max((distance_class(scale * d, 0) for d in classes), default=0)
            for scale in SCALES]


def cover_table():
    return {d: sum(1 << (scale - 1) for scale in COVER_SCALES
                   if distance_class(scale * d, 0) >= WIDTH)
            for d in COVER_SCALES}


def shortest_cover(classes_list, coverage):
    checked = 0
    # Each nonzero difference rejects just 12 of the 41 reflected scale classes.
    assert all(bin(mask).count("1") == 12 for mask in coverage.values())
    for count in range(4, 7):
        for body_index, classes in enumerate(classes_list):
            for subset in combinations(sorted(classes), count):
                checked += 1
                union = 0
                for d in subset:
                    union |= coverage[d]
                if union == ALL_CLASSES:
                    return body_index, subset, checked
    return None, (), checked


def pair_certificates(bodies, physical, frame_data):
    coverage = cover_table()
    rows = []
    for period, true_matrix in zip(PERIODS, frame_data["local_by_period_scale_body"]):
        classes = [lag_classes(body, period) for body in bodies]
        pair_matrix = list(zip(*(pair_widths(table) for table in classes)))
        assert all(pair <= true for pairs, true_row in zip(pair_matrix, true_matrix)
                   for pair, true in zip(pairs, true_row))
        changes = sum(pair < true for pairs, true_row in zip(pair_matrix, true_matrix)
                      for pair, true in zip(pairs, true_row))
        triple_only = sum(pair <= WIDTH < true for pairs, true_row in zip(pair_matrix, true_matrix)
                          for pair, true in zip(pairs, true_row))
        body_index, subset, checked = shortest_cover(classes, coverage)
        pairs = [] if body_index is None else [classes[body_index][d] for d in subset]
        replayed = 0
        if pairs:
            stream = physical[body_index]
            assert all((j - i) % period == 0 and distance_class(stream[i], stream[j]) == d
                       for (i, j), d in zip(pairs, subset))
            for scale in SCALES:
                decisions = [not all_starts([scale * stream[i] % 83, scale * stream[j] % 83],
                                            WIDTH, 83) for i, j in pairs]
                assert any(decisions)
                replayed += len(decisions)
        rows.append({
            "period": period, "body_pair_width_minima": list(map(min, zip(*pair_matrix))),
            "joint_common_pair_width_minimum": min(map(max, pair_matrix)),
            "body_pair_allowed_scales": [sum(width <= WIDTH for width in column)
                                         for column in zip(*pair_matrix)],
            "changed_widths": changes, "triple_only_rejections": triple_only,
            "smallest_pair_cert_body_index": body_index,
            "certificate_pairs_zero_based": pairs, "difference_classes": subset,
            "candidate_subsets_checked": checked, "literal_pair_replays": replayed,
        })
    return rows


def sliding_removals(values):
    values = sorted(values)
    count = len(values)
    if count <= 1:
        return 0
    extended = values + [value + 83 for value in values]
    end, best = 0, 0
    for start, lower in enumerate(values):
        while end < start + count and extended[end] - lower < WIDTH:
            end += 1
        best = max(best, end - start)
    return count - best


def literal_removals(values):
    if len(values) <= 1:
        return 0
    return min(sum((value - start) % 83 >= WIDTH for value in values) for start in range(83))


def loss_groups(groups, reference, scale):
    conversion = PRODUCTS[scale]
    losses = 0
    for phase, direct_phase in zip(groups, reference):
        expected = sliding_removals(conversion[value] for value in phase)
        actual = literal_removals(tuple(scale * value % 83 for value in direct_phase))
        assert expected == actual
        losses += expected
    return losses


def removals(bodies, physical):
    rows = []
    for period in PERIODS:
        groups = [[body[phase::period] for phase in range(period)] for body in bodies]
        direct = [[[] for _ in range(period)] for _ in bodies]
        for body, phases in zip(physical, direct):
            for at, value in enumerate(body):
                phases[at % period].append(value)
        pool = [[value for phase in pile for value in phase] for pile in zip(*groups)]
        pool_direct = [[value for phase in pile for value in phase] for pile in zip(*direct)]
        local = [[loss_groups(phase_rows, others, scale)
                  for phase_rows, others in zip(groups, direct)] for scale in SCALES]
        shared = [loss_groups(pool, pool_direct, scale) for scale in SCALES]
        per_body = list(map(min, zip(*local)))
        minima = [sum(per_body), min(map(sum, local)), min(shared)]
        assert minima == sorted(minima)
        rows.append({"period": period, "body_minima": per_body, "min_deletions": minima})
    return rows


def framed_scan(packet, endpoint):
    outcomes = {}
    for frame, trim in ARMS.items():
        framed = [body[trim:] for body in packet]
        period_menu = range(83, max(map(len, framed)) + 1) if endpoint else PERIODS
        local, pooled = scan(framed, period_menu)
        table = summarize(local, pooled, period_menu)
        outcomes[frame] = [row["minima"] for row in table]
    return outcomes


def shuffle_controls(bodies, rng):
    controls = {}
    for label, amount, endpoint in (("endpoint", 9, True), ("original", 39, False)):
        controls[label] = []
        for case in range(amount):
            seed = rng.getrandbits(64)
            packet, proposal = prefix_shuffle(bodies, 24, seed)
            row = {"case": case, "seed": seed, **proposal, "frames": framed_scan(packet, endpoint)}
            controls[label].append(row)
            if (case + 1) % 10 == 0 or case + 1 == amount:
                print(f"Finished {case + 1}/{amount} opening-matched {label} controls", flush=True)
    return controls


def planted_controls(lengths, rng):
    plants = []
    for period in (83, 102, 136):
        for arm in ("shared", "independent"):
            seed = rng.getrandbits(64)
            bodies, scales = plant_packet(period, arm, lengths, seed)
            rows = {}
            for frame, trim in ARMS.items():
                framed = [body[trim:] for body in bodies]
                local, pooled = scan(framed, (period,))
                verify_grid(framed, (period,), local, pooled)
                assert all(local[0][scale - 1][body] <= WIDTH for body, scale in enumerate(scales))
                if arm == "shared":
                    assert pooled[0][scales[0] - 1] <= WIDTH
                if period >= max(map(len, framed)):
                    assert all(width == 1 for scale in local[0] for width in scale)
                rows[frame] = summarize(local, pooled, (period,))[0]["minima"]
            plants.append({"period": period, "arm": arm, "seed": seed, "scope_minima": rows})
    return plants


def endpoint_report(bodies, physical):
    periods = range(83, max(map(len, bodies)) + 1)
    local, pooled = scan(bodies, periods)
    proof = verify_grid(physical, periods, local, pooled)
    assert all(width == 1 for scale in local[-1] for width in scale)
    # Check the saturation quotient even past the maximum physical row length.
    # This intentionally uses a direct nonperiodic construction.
    columns = [[body[position] for body in physical if position < len(body)]
               for position in range(max(map(len, physical)))]
    for scale, endpoint_width in zip(SCALES, pooled[-1]):
        scaled = [[scale * value % 83 for value in column] for column in columns]
        assert all(all_starts(column, endpoint_width, 83) for column in scaled)
        assert any(not all_starts(column, endpoint_width - 1, 83) for column in scaled)
    return {"summary": summarize(local, pooled, periods),
            "local_by_period_scale_body": local, "pooled_by_period_scale": pooled,
            "independent": proof}


def main():
    _, hard = resource.getrlimit(resource.RLIMIT_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (1200, hard))
    start, clock = utc(), time.perf_counter()
    protocol = NOTE.read_text().split("### Follow-up — long-period endpoint", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    rng = Random(SEED)
    bodies, physical, _, provenance = read_inputs()
    controls = shuffle_controls(bodies, rng)
    plants = planted_controls(list(map(len, bodies)), rng)
    prior_result = ROOT / "results/work/W180/intervals.json"
    baseline_bytes = prior_result.read_bytes()
    baseline = json.loads(baseline_bytes)
    frames = {}
    for frame, trim in ARMS.items():
        packet = [body[trim:] for body in bodies]
        replay = [body[trim:] for body in physical]
        endpoints = endpoint_report(packet, replay)
        if trim == 0:
            assert endpoints["summary"][0]["body_minima"][:8] == OLD_83
        frames[frame] = {"endpoint": endpoints,
                         "pairs": pair_certificates(packet, replay, baseline["eye"][frame]),
                         "erasure": removals(packet, replay)}
        print(f"Finished endpoint and both original-menu certificates for {frame}", flush=True)

    paths = (Path(__file__), Path(__file__).with_name("screen.py"),
             Path(__file__).with_name("replay.py"), Path(__file__).with_name("clock.py"))
    receipt = {"start_utc": start, "end_utc": utc(), "seed": SEED, "inputs": provenance,
               "python": sys.version.split()[0], "baseline_sha256": digest(baseline_bytes),
               "protocol_sha256": digest(protocol.strip().encode()),
               "sources_sha256": {path.name: digest(path.read_bytes()) for path in paths},
               "wall_seconds": round(time.perf_counter() - clock, 3),
               "cpu_seconds": round(time.process_time(), 3),
               "nulls": controls, "plants": plants, "eye": frames}
    print(f"Receipt bytes: {write_receipt('endpoint.json', receipt)}")


if __name__ == "__main__":
    main()
