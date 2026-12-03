"""Quantify sensitivity to sparse edits and shared windows in the reference law."""

import itertools
import json
import math
import random
import time

from no_double import (
    SEED, SOURCES, mask_count, position_masks, read_verse, start_masks,
)
from screen import LENGTHS, MODULUS, RESULTS, pin, write_json
from support import SCHEDULES

SKIP = 24
EDIT_BUDGET = 2
RANK_CONTROLS = 3


def cover_masks(positions, eligible, steps, phase, sign, first_edge):
    alive = [eligible[min(eligible)], 0, 0]
    chosen_before = 0
    counts = {}
    for t in range(first_edge, max(eligible) - 1):
        diff = sign * steps[(phase + t) % len(steps)] % MODULUS
        bad = positions[diff] >> t
        choose = bad & ~chosen_before
        for k in range(EDIT_BUDGET, 0, -1):
            alive[k] = (alive[k] & ~choose) | (alive[k - 1] & choose)
        alive[0] &= ~choose
        chosen_before = choose
        if t + 2 in eligible:
            eligible_here = eligible[t + 2]
            counts[t + 2] = [eligible_here & alive[0],
                             eligible_here & (alive[0] | alive[1]),
                             eligible_here & (alive[0] | alive[1] | alive[2])]
    return counts


def literal_cover(window, steps, phase, sign, skip):
    coordinates = []
    shift = 0
    for t, rank in enumerate(window):
        coordinates.append((rank + shift) % MODULUS)
        shift += sign * steps[(t + phase) % len(steps)]
    collisions = (coordinates[t] == coordinates[t + 1] for t in range(skip, len(window) - 1))
    return sum((len(list(group)) + 1) // 2 for bad, group in itertools.groupby(collisions) if bad)


def exhaustive_tiny():
    checks = 0
    candidates = list(itertools.product(range(4), repeat=4))
    steps = (1, 2)
    for sign, phase, skip in itertools.product((1, -1), (0, 1), (0, 1)):
        allowable = [row for row in candidates if literal_cover(row, steps, phase, sign, skip) == 0]
        for row in candidates:
            expected = min(sum(a != b for a, b in zip(row, repair)) for repair in allowable)
            assert literal_cover(row, steps, phase, sign, skip) == expected
            packed = cover_masks(position_masks(row), {4: 1}, steps, phase, sign, skip)[4]
            assert list(map(bool, packed)) == [expected <= k for k in range(EDIT_BUDGET + 1)]
            checks += 1
    return checks


def bound(counts, denominators, indices):
    denominator = math.prod(denominators[i] for i in indices)
    products = [math.prod(row[i] for i in indices) for row in counts]
    return max(products) / denominator, min(denominator, sum(products)) / denominator


def copy_profiles(counts, denominators):
    longest = LENGTHS.index(max(LENGTHS))
    shorter = [i for i in range(len(LENGTHS)) if i != longest]
    profiles = []
    for size in range(len(LENGTHS)):
        variants = [bound(counts, denominators, (longest, *subset))
                    for subset in itertools.combinations(shorter, size)]
        profiles.append({"independent_roots": size + 1, "length_profiles": len(variants),
                         "largest_lower": max(r[0] for r in variants),
                         "largest_upper": max(r[1] for r in variants)})
    return profiles


def check_copy_profiles():
    partitions = [()]
    for length in LENGTHS:
        extended = []
        for maxima in partitions:
            extended.append((*maxima, length))
            for i, current in enumerate(maxima):
                extended.append((*maxima[:i], max(current, length), *maxima[i + 1:]))
        partitions = extended
    expected = {tuple(sorted(maxima)) for maxima in partitions}
    largest = max(LENGTHS)
    remaining = sorted(length for length in LENGTHS if length != largest)
    profiles = {(*members, largest) for k in range(len(LENGTHS))
                for members in itertools.combinations(remaining, k)}
    assert len(partitions) == 21_147 and len(profiles) == 256 and profiles == expected
    return len(partitions)


def run_windows(stream, eligible, samples=None):
    all_counts = [[], [], []]
    demos = 0
    positions = position_masks(stream)
    for (name, steps), sign in itertools.product(SCHEDULES.items(), (1, -1)):
        for phase in range(len(steps)):
            by_length = cover_masks(positions, eligible, steps, phase, sign, SKIP)
            for k, table in enumerate(all_counts):
                counts = [mask_count(by_length[length][k]) for length in LENGTHS]
                table.append([name, sign, phase, counts])
            if samples:
                for length in LENGTHS:
                    for start in samples[length]:
                        expected = literal_cover(stream[start:start + length], steps, phase, sign, SKIP)
                        observed = [bool((word >> start) & 1) for word in by_length[length]]
                        assert observed == [expected <= k for k in range(EDIT_BUDGET + 1)]
                        demos += 1
    return all_counts, demos


def main():
    start = time.perf_counter()
    tiny = exhaustive_tiny()
    partitions = check_copy_profiles()
    source_result = RESULTS / "no_double.json"
    previous = json.loads(source_result.read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    ranks = [bytes(rng.sample(range(MODULUS), MODULUS)) for _ in range(RANK_CONTROLS)]
    records = []
    for arm in previous["arms"]:
        language, with_spaces = arm["language"], arm["with_spaces"]
        segments = read_verse(SOURCES[language], language, with_spaces)
        source = b"".join(segments)
        eligible = start_masks(LENGTHS, segments)
        assert [mask_count(eligible[n]) for n in LENGTHS] == arm["eligible_windows"]
        samples = {int(n): selected for n, selected in arm["validation_starts"].items()}
        all_counts, samples_replayed = run_windows(source, eligible, samples)
        baseline = arm["probability_intervals"][str(SKIP)]["shared_phase"]
        assert all_counts[0] == baseline["menu"]
        eligible_counts = arm["eligible_windows"]
        body_indices = range(len(LENGTHS))
        intervals = [bound([row[-1] for row in choices], eligible_counts, body_indices)
                     for choices in all_counts]
        shuffle_control = []
        for i, rank_map in enumerate(ranks):
            translation = bytes.maketrans(bytes(range(MODULUS)), rank_map)
            shuffled, _ = run_windows(source.translate(translation), eligible)
            shuffled_bounds = [
                bound([row[-1] for row in choices], eligible_counts, body_indices)
                for choices in shuffled
            ]
            earlier = arm["shuffled_rank_intervals"][i][str(SKIP)]["shared_phase"]
            assert shuffled_bounds[0] == (earlier["lower"], earlier["upper"])
            shuffle_control.append(shuffled_bounds)
        record = {"language": language, "with_spaces": with_spaces,
                  "per_body_edit_budgets": list(range(EDIT_BUDGET + 1)), "intervals": intervals,
                  "rank_permutation_intervals": shuffle_control, "sample_windows_replayed": samples_replayed,
                  "copy_profiles": copy_profiles([row[-1] for row in all_counts[0]], eligible_counts)}
        records.append(record)
        print(language, with_spaces, intervals, flush=True)
    result = {
        "command": "python3 -B scripts/work/W066/source_pressure.py",
        "prior_receipt": pin(source_result),
        "menu_size": previous["shared_settings"],
        "prefix_skipped_edges": SKIP, "number_of_rank_controls": RANK_CONTROLS,
        "exhaustive_tiny_cases": tiny, "partitions_used_for_replay": partitions,
        "arms": records, "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "source_pressure.json", result)


if __name__ == "__main__":
    main()
