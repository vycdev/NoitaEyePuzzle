"""Bound how many fixed-clock cells must lie outside short phase intervals."""

import json
import random
import time
from itertools import chain, combinations, product

from cardinality import regenerate_plant
from replay import occupied
from screen import (
    CAPS, PALETTE, PERIODS, RESULTS, inputs, matched_packet, set_cpu_limit, utc,
    write_receipt,
)

BUDGET = 450
SEED = 202612053545


def phase_counts(tapes, period, cap, palette):
    result = []
    for tape in tapes:
        rows = []
        for residue in range(period):
            histogram = [0] * palette
            for rank in tape[residue::period]:
                histogram[rank] += 1
            total = sum(histogram[:cap])
            windows = [total]
            for start in range(1, palette - cap + 1):
                total += histogram[start + cap - 1] - histogram[start - 1]
                windows.append(total)
            rows.append(windows)
        result.append(rows)
    return result


def evaluate_counts(counts, period, origins):
    retained = 0
    windows = []
    for phase in range(period):
        pooled = [rows[(phase - start) % period] for rows, start in zip(counts, origins)]
        keep, start = max((keep, -start) for start, keep in enumerate(map(sum, zip(*pooled))))
        retained += keep
        windows.append(-start)
    return retained, windows


def sorted_rows(tapes, period):
    return [[tape[phase::period] for phase in range(period)] for tape in tapes]


def sliding_peak(ranks, cap):
    left = peak = 0
    for right, value in enumerate(ranks):
        while value - ranks[left] >= cap:
            left += 1
        peak = max(peak, right - left + 1)
    return peak


def replay_count(rows, period, cap, origins):
    retained = 0
    for phase in range(period):
        pooled = sorted(chain.from_iterable(
            row[(phase - start) % period] for row, start in zip(rows, origins)
        ))
        retained += sliding_peak(pooled, cap)
    return retained


def exact_subset(counts, physical, period, cap):
    best = -1
    settings = 0
    for suffix in product(range(period), repeat=len(counts) - 1):
        origins = (0, *suffix)
        score, _ = evaluate_counts(counts, period, origins)
        assert replay_count(physical, period, cap, origins) == score
        if score > best:
            best = score
            optimum = origins
        settings += 1
    return best, optimum, settings


def triple_partitions(triples):
    panels = frozenset(range(9))
    for a in triples:
        if a[0] != 0:
            break
        remaining = sorted(panels.difference(a))
        for b_tail in combinations(remaining[1:], 2):
            b = (remaining[0], *b_tail)
            c = tuple(sorted(panels.difference(a).difference(b)))
            yield a, b, c


def validate_partitions(triples):
    primary = tuple(triple_partitions(triples))
    bits = {group: sum(1 << panel for panel in group) for group in triples}
    replay = {groups for groups in combinations(triples, 3)
              if bits[groups[0]] | bits[groups[1]] | bits[groups[2]] == (1 << 9) - 1}
    assert len(primary) == len(replay) == 280 and set(primary) == replay
    return primary, replay


def raw_window_exceptions(tapes, cap, period, origins, starts):
    missed = [0] * len(tapes)
    for start, phase in zip(starts, occupied(tapes, period, origins)):
        assert 0 <= start <= PALETTE - cap
        for rank, panel, _ in phase:
            missed[panel] += not start <= rank < start + cap
    return missed


def scan(tapes, physical, partitions, replay_partitions):
    sizes = list(map(len, tapes))
    total = sum(sizes)
    table = []
    for period in PERIODS:
        raw = sorted_rows(physical, period)
        for cap in CAPS:
            counts = phase_counts(tapes, period, cap, PALETTE)
            zero = (0,) * len(tapes)
            aligned, windows = evaluate_counts(counts, period, zero)
            common = total - aligned
            assert replay_count(raw, period, cap, zero) == aligned
            assert sum(raw_window_exceptions(physical, cap, period, zero, windows)) == common

            local = []
            for count, phases, size in zip(counts, raw, sizes):
                keep, _ = evaluate_counts([count], period, (0,))
                assert replay_count([phases], period, cap, (0,)) == keep
                local.append(size - keep)

            triples = {}
            for trio in combinations(range(len(tapes)), 3):
                count_subset = [counts[panel] for panel in trio]
                raw_subset = [raw[panel] for panel in trio]
                keep, origins, checked = exact_subset(count_subset, raw_subset, period, cap)
                assert checked == period ** 2
                triples[trio] = (sum(sizes[panel] for panel in trio) - keep, origins)

            lower, partition = min(
                (-sum(triples[group][0] for group in groups), groups) for groups in partitions
            )
            lower = -lower
            assert lower == max(sum(triples[group][0] for group in groups)
                                for groups in replay_partitions)
            assert lower >= sum(local)

            winner, starts, upper = zero, windows, common
            for rotations in product(range(period), repeat=2):
                origins = [0] * len(tapes)
                for trio, rotation in zip(partition, (0, *rotations)):
                    for panel, start in zip(trio, triples[trio][1]):
                        origins[panel] = (start + rotation) % period
                assert origins[0] == 0
                retained, chosen = evaluate_counts(counts, period, origins)
                if total - retained < upper:
                    upper, winner, starts = total - retained, origins, chosen
            assert replay_count(raw, period, cap, winner) == total - upper
            missed = raw_window_exceptions(physical, cap, period, winner, starts)
            assert sum(missed) == upper and sum(local) <= lower <= upper <= common
            table.append({
                "period": period, "cap": cap, "common_exceptions": common, "local_exceptions": local,
                "shared_free_lower": lower, "shared_free_upper": upper,
                "partition": [{"panels": trio, "min_exceptions": triples[trio][0],
                               "starts": triples[trio][1]} for trio in partition],
                "tuple_replays": len(triples) * period ** 2,
                "upper_witness": {"origins": winner, "interval_starts": starts,
                                  "exceptions_by_panel": missed},
            })
    return table


def qualify_tiny(rng):
    tuples = 0
    for _ in range(192):
        palette = rng.randrange(3, 8)
        tapes = [tuple(rng.randrange(palette) for _ in range(rng.randrange(1, 8)))
                 for _ in range(rng.randrange(2, 5))]
        period = rng.randrange(2, 5)
        cap = rng.randrange(1, palette + 1)
        raw, counts = sorted_rows(tapes, period), phase_counts(tapes, period, cap, palette)
        for suffix in product(range(period), repeat=len(tapes) - 1):
            origins = (0, *suffix)
            phases = occupied(tapes, period, origins)
            expected = sum(max(sum(start <= entry[0] < start + cap for entry in phase)
                               for start in range(palette - cap + 1)) for phase in phases)
            result, _ = evaluate_counts(counts, period, origins)
            assert result == expected == replay_count(raw, period, cap, origins)
            tuples += 1
    assert sliding_peak([0, 29], 30) == 2 and sliding_peak([0, 30], 30) == 1
    return tuples


def qualify_plants(receipt):
    fitted = []
    for plant in receipt["plants"]:
        if plant["kind"] != "unwrapped":
            continue
        tapes = regenerate_plant(plant)
        period, cap, origins = plant["period"], plant["width"], plant["planted_origins"]
        counts = phase_counts(tapes, period, cap, PALETTE)
        total, starts = evaluate_counts(counts, period, origins)
        assert total == sum(map(len, tapes))
        assert replay_count(sorted_rows(tapes, period), period, cap, origins) == total
        assert sum(raw_window_exceptions(tapes, cap, period, origins, starts)) == 0
        fitted.append({"period": period, "cap": cap, "exceptions": 0})
    return fitted


def main():
    started = utc()
    cpu_start = time.process_time()
    wall_start = time.monotonic()
    set_cpu_limit(BUDGET)
    rng = random.Random(SEED)
    partitions, replay_partitions = validate_partitions(tuple(combinations(range(9), 3)))
    tiny = qualify_tiny(rng)
    receipt = json.loads((RESULTS / "main.json").read_text())
    plants = qualify_plants(receipt)
    print(f"{utc()} exception tests qualified on {tiny} tiny tuples and {len(plants)} plants",
          flush=True)

    tapes, physical, _, hashes, _ = inputs()
    assert hashes == receipt["inputs"]
    controls = []
    for _ in range(2):
        seed = rng.getrandbits(64)
        sample, attempts = matched_packet("histogram", tapes, seed)
        result = scan(sample, sample, partitions, replay_partitions)
        controls.append({"seed": seed, "attempts": attempts, "table": result})
    eye = scan(tapes, physical, partitions, replay_partitions)
    result = {
        "started_utc": started, "finished_utc": utc(),
        "cpu_seconds": time.process_time() - cpu_start,
        "wall_seconds": time.monotonic() - wall_start,
        "seed": SEED, "budget_cpu": BUDGET, "tiny_cases": 192,
        "literal_tiny_tuples": tiny, "plants": plants, "partition_count": len(partitions),
        "histogram_controls": controls, "eye": eye,
    }
    print(write_receipt("exceptions.json", result), flush=True)
    for row in eye:
        print(row["period"], row["cap"], row["common_exceptions"], sum(row["local_exceptions"]),
              [row["shared_free_lower"], row["shared_free_upper"]])
    print(f"{result['cpu_seconds']:.3f} CPU s / {result['wall_seconds']:.3f} wall s")


if __name__ == "__main__":
    main()
