"""Fresh phase and right-edge intervention for the W210 diagnostics."""
import argparse
from collections import Counter
from itertools import combinations, permutations
from random import Random
import time

from main import TRIPLET, match_triplet
from model import (
    BULK, E4, RESULTS, SLOTS, SWAP_COUNTS, W4, WIDTH, copy_donor, digest,
    draw_base, draw_sources, draw_swaps, encode, get, pull_tables, put,
    read_runes, replace, utc,
)
from observe import GAPS, physical_check, rejoin_proxy, validate_key

SHIFTS = (0, 8, 16, 24, 32)
ARMS = ("copy_original_flank", "copy_common_flank", "no_copy")
METRICS = ("rejoins", "crossing_xor")
HALF = 64
DRAWS = range(2 * HALF)
MAX_GAP = max(GAPS)
CROSSINGS = tuple(
    (offset, offset + gap)
    for offset in range(WIDTH)
    for gap in GAPS
    if offset + gap >= WIDTH
)
KEYS = tuple(f"{arm}/{shift}/{metric}" for arm in ARMS for shift in SHIFTS for metric in METRICS)


def extended_returns(x, y):
    crossing_xor = sum((x[t] == x[u]) != (y[t] == y[u]) for t, u in CROSSINGS)
    first_gaps = [
        [next((d for d in GAPS if row[t] == row[t + d]), 0) for t in range(WIDTH)]
        for row in (x, y)
    ]
    discordant_first = sum(a != b for a, b in zip(*first_gaps) if a and b)
    return crossing_xor, discordant_first


def replay_extended(x, y):
    def events(profile):
        equality_pairs = []
        first = {}
        for glyph in set(profile):
            positions = [t for t, element in enumerate(profile) if glyph == element]
            for t, u in combinations(positions, 2):
                distance = u - t
                if t >= WIDTH or distance not in GAPS:
                    continue
                if u >= WIDTH:
                    equality_pairs.append((t, u))
                first[t] = min(distance, first.get(t, MAX_GAP + 1))
        return set(equality_pairs), first

    a, left = events(x)
    b, right = events(y)
    return len(a ^ b), sum(left[t] != right[t] for t in left.keys() & right.keys())


def powers_of_shuffle(shuffle):
    powers = [SLOTS]
    for _ in range(max(SHIFTS)):
        powers.append(tuple(shuffle[p] for p in powers[-1]))
    return powers


def k0_check(base, powers, plain, ciphertext, starts, phase):
    for carrier, start in zip((E4, W4), starts):
        for t in range(start, start + WIDTH):
            left = base.readers[plain[carrier][t]]
            for d in GAPS:
                right = base.readers[plain[carrier][t + d]]
                expected = left == powers[d][right]
                assert expected == (ciphertext[carrier][t] == ciphertext[carrier][t + d])
    for i, j in zip(range(starts[0], starts[0] + WIDTH), range(starts[1], starts[1] + WIDTH)):
        left, right = base.readers[plain[E4][i]], base.readers[plain[W4][j]]
        assert (left == powers[phase][right]) == (ciphertext[E4][i] == ciphertext[W4][j])


def source_arms(plain, donor, starts):
    copied = copy_donor(plain, donor, starts)
    shared_flank = list(copied)
    e4_end, w4_end = (start + WIDTH for start in starts)
    flank = copied[E4][e4_end:e4_end + MAX_GAP]
    shared_flank[W4] = replace(copied[W4], w4_end, flank)
    return copied, tuple(shared_flank), plain


def generate():
    start = time.perf_counter()
    assert len(CROSSINGS) == 77
    assert extended_returns(tuple(range(42)), tuple(range(42))) == (0, 0)
    x, y = list(range(42)), list(range(42))
    x[31] = 29
    y[32] = 29
    assert extended_returns(x, y) == replay_extended(x, y) == (2, 1)
    runes = read_runes()
    paths = {part: [] for part in ("train", "observations", "answers")}
    counters = Counter()
    for draw in DRAWS:
        plain, donor, _ = draw_sources(runes, "phase", draw)
        arms_by_shift = {
            shift: source_arms(plain, donor, (40, 40 + shift)) for shift in SHIFTS
        }
        base = draw_base("phase", draw)
        powers = powers_of_shuffle(base.shuffle)
        order = list(SWAP_COUNTS)
        Random(f"W210/phase/order/{draw}").shuffle(order)
        for group, k in enumerate(order):
            swaps, attempts = draw_swaps(base, "phase", draw, k)
            counters["maximum_attempts"] = max(counters["maximum_attempts"], attempts)
            counters["no_double_checks"] += validate_key(base, swaps, k)
            tables = pull_tables(base, swaps)
            cache = {}
            measures = {}
            for shift, all_arms in arms_by_shift.items():
                starts = (40, 40 + shift)
                for arm, source in zip(ARMS, all_arms):
                    for body in source:
                        if body not in cache:
                            cipher = encode(base, tables, body)
                            physical_check(base, swaps, body, cipher)
                            cache[body] = cipher
                            counters["encoded_unique_bodies"] += 1
                            counters["unique_body_characters"] += len(body)
                    ciphertext = tuple(cache[body] for body in source)
                    rejoin, opportunities = rejoin_proxy(source, ciphertext, starts)
                    x = ciphertext[E4][starts[0]:starts[0] + WIDTH + MAX_GAP]
                    y = ciphertext[W4][starts[1]:starts[1] + WIDTH + MAX_GAP]
                    crossing, first = extended_returns(x, y)
                    assert (crossing, first) == replay_extended(x, y)
                    if arm == "copy_common_flank":
                        assert (crossing, first) == (0, 0)
                        assert measures[f"copy_original_flank/{shift}/rejoins"] == rejoin
                        counters["equal_flank_controls"] += 1
                    if k == 0:
                        k0_check(base, powers, source, ciphertext, starts, shift)
                        counters["k0_analytic_cases"] += 1
                    measures[f"{arm}/{shift}/rejoins"] = rejoin
                    measures[f"{arm}/{shift}/crossing_xor"] = crossing
                    measures[f"{arm}/{shift}/first_difference"] = first
                    measures[f"{arm}/{shift}/opportunities"] = opportunities
                    counters["observations"] += 1
            opaque = f"{draw:03d}-{group}"
            row = {"id": opaque, "draw": draw, "metrics": measures}
            if draw < HALF:
                paths["train"].append({**row, "k": k})
            else:
                paths["observations"].append(row)
                paths["answers"].append({"id": opaque, "k": k})
    for part, rows in paths.items():
        put(BULK / f"phase_{part}.json", rows)
    put(RESULTS / "phase_generation.json", {
        "utc": utc(),
        "seconds": time.perf_counter() - start,
        "counters": dict(counters),
        "partition_rows": {part: len(rows) for part, rows in paths.items()},
        "sha256": {part: digest(BULK / f"phase_{part}.json") for part in paths},
    })
    print("Generated all phase observations and passed replay checks.")


def calibrate():
    started = time.perf_counter()
    train = get(BULK / "phase_train.json")
    holdout = get(BULK / "phase_observations.json")
    intervals = {}
    for key in KEYS:
        intervals[key] = []
        for k in SWAP_COUNTS:
            scores = [row["metrics"][key] for row in train if row["k"] == k]
            ordered = sorted(value for value in scores if value is not None)
            intervals[key].append((ordered[3], ordered[60]) if len(ordered) == HALF else None)

    predicted = {}
    for row in holdout:
        predicted[row["id"]] = {
            key: [
                k for k, band in enumerate(intervals[key])
                if row["metrics"][key] is not None and band is not None
                and band[0] <= row["metrics"][key] <= band[1]
            ]
            for key in KEYS
        }
    target = RESULTS / "phase_seal.json"
    put(target, {"intervals": intervals, "predictions": predicted,
                 "input_sha256": {p: digest(BULK / f"phase_{p}.json") for p in ("train", "observations")},
                 "utc": utc(), "seconds": time.perf_counter() - started})
    print(f"Sealed {len(predicted)} phase prediction rows. SHA-256 {digest(target)}")


def label_null(inferred_triplets):
    assignment_order = tuple(permutations(TRIPLET))
    # Every sample needs a singleton and every class must be selected exactly once.
    possible_orders = {}
    for key, predictions in inferred_triplets.items():
        candidates = []
        for draw, row in enumerate(predictions):
            for ordering in assignment_order:
                if match_triplet(row, ordering):
                    candidates.append((draw, ordering))
        possible_orders[key] = candidates
    rng = Random("W210/phase/label-null")
    histogram = Counter()
    for _ in range(1999):
        labels = rng.choices(assignment_order, k=HALF)
        maximum = max(sum(labels[draw] == candidate for draw, candidate in rows)
                      for rows in possible_orders.values())
        histogram[maximum] += 1
    return dict(histogram)


def phase_null(keyed):
    labels = [(metric, k) for metric in METRICS for k in SWAP_COUNTS]
    differences = [
        [keyed[draw, k]["metrics"][f"{ARMS[0]}/0/{metric}"]
         - keyed[draw, k]["metrics"][f"{ARMS[0]}/16/{metric}"]
         for draw in range(HALF, 2 * HALF)]
        for metric, k in labels
    ]
    signed_sums = [sum(column) for column in differences]
    rng = Random("W210/phase/phase-null")
    maxima = Counter()
    for _ in range(3999):
        signs = rng.choices((-1, 1), k=HALF)
        maxima[max(abs(sum(d * s for d, s in zip(column, signs))) for column in differences)] += 1
    rows = {
        f"{metric}/{k}": {
            "mean_0_minus_16": total / HALF,
            "adjusted_tail": (1 + sum(n for largest, n in maxima.items() if largest >= abs(total))) / 4000,
        }
        for (metric, k), total in zip(labels, signed_sums)
    }
    return rows, dict(maxima)


def compare_powered(arm, shift, triplet_ids, predictions):
    result = Counter()
    for opaque in triplet_ids:
        a, b = (set(predictions[opaque][f"{arm}/{shift}/{metric}"]) for metric in METRICS)
        if not (a and b):
            result["empty"] += 1
        elif a == b:
            result["same"] += 1
        elif a & b:
            result["overlap"] += 1
        else:
            result["disjoint"] += 1
    return dict(result)


def evaluate(checksum):
    start = time.perf_counter()
    sealed_path = RESULTS / "phase_seal.json"
    assert digest(sealed_path) == checksum
    sealed = get(sealed_path)
    for part, expected in sealed["input_sha256"].items():
        assert digest(BULK / f"phase_{part}.json") == expected
    generation = get(RESULTS / "phase_generation.json")
    assert generation["sha256"]["answers"] == digest(BULK / "phase_answers.json")
    klass = {row["id"]: row["k"] for row in get(BULK / "phase_answers.json")}
    keyed = {(row["draw"], klass[row["id"]]): row for row in get(BULK / "phase_observations.json")}
    draws = range(HALF, 2 * HALF)
    inferred = sealed["predictions"]
    triplet_ids = [[keyed[draw, k]["id"] for k in TRIPLET] for draw in draws]
    predicted = {
        key: [[[guess for guess in inferred[opaque][key] if guess in TRIPLET] for opaque in triplet]
              for triplet in triplet_ids]
        for key in KEYS
    }
    report = {
        "utc": utc(),
        "sealed_sha256": checksum,
        "label_null_max_histogram": label_null(predicted),
        "triplet_successes": {
            key: sum(match_triplet(row, TRIPLET) for row in predicted[key]) for key in KEYS
        },
        "heldout_scores": {
            key: {
                k: dict(Counter(keyed[draw, k]["metrics"][key] for draw in draws))
                for k in SWAP_COUNTS
            }
            for key in KEYS
        },
    }
    report["label_adjusted_tails"] = {
        key: (1 + sum(n for largest, n in report["label_null_max_histogram"].items() if largest >= score)) / 2000
        for key, score in report["triplet_successes"].items()
    }
    report["powered_range_comparisons"] = {
        f"{arm}/{shift}": compare_powered(arm, shift, [i for triplet in triplet_ids for i in triplet], inferred)
        for arm in ARMS
        for shift in SHIFTS
        if all(report["triplet_successes"][f"{arm}/{shift}/{metric}"] >= 48 for metric in METRICS)
    }
    report["phase_contrasts"], report["phase_null_max_histogram"] = phase_null(keyed)
    report["seconds"] = time.perf_counter() - start
    put(RESULTS / "phase_results.json", report)
    print("Maximum correct triplets:", max(report["triplet_successes"].values()), "of", HALF)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "calibrate", "evaluate"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.stage == "generate":
        generate()
    elif args.stage == "calibrate":
        calibrate()
    else:
        evaluate(args.seal)
