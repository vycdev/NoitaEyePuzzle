"""Generate, seal, and evaluate the frozen W210 main comparison."""
import argparse
import statistics
import time
from itertools import permutations
from random import Random

from model import (
    BOOK, BULK, E4, LENGTHS, RESULTS, STARTS, SWAP_COUNTS, W4, WIDTH,
    copy_donor, digest, draw_base, draw_sources, draw_swaps, encode, get, pull_tables,
    put, read_runes, utc,
)
from observe import (
    METRICS, hand_checks, observe, physical_check, replay_observations, validate_key,
)

TRIPLET = (1, 3, 4)
ARMS = ("copy", "no_copy")
NULL_TRIALS = 1999
N_DRAWS = 64
N_TRAIN = N_DRAWS // 2


def copy_relabeling(ciphertext):
    x = ciphertext[E4][STARTS[0]:STARTS[0] + WIDTH]
    y = ciphertext[W4][STARTS[1]:STARTS[1] + WIDTH]
    assert len(set(zip(x, y))) == len(set(x)) == len(set(y))


def generate():
    start = time.perf_counter()
    hand_checks()
    runes = read_runes()
    paths = {part: [] for part in ("train", "observations", "answers")}
    counters = dict(messages=0, characters=0, copies_relabelled=0, no_double_checks=0,
                    observation_replays=0, k0_power_characters=0, maximum_attempts=0)
    for draw in range(N_DRAWS):
        unedited, donor, coords = draw_sources(runes, "main", draw)
        sources = dict(zip(ARMS, (copy_donor(unedited, donor), unedited)))
        base = draw_base("main", draw)
        order = list(SWAP_COUNTS)
        Random(f"W210/main/order/{draw}").shuffle(order)
        for group, k in enumerate(order):
            swaps, attempts = draw_swaps(base, "main", draw, k)
            counters["maximum_attempts"] = max(counters["maximum_attempts"], attempts)
            counters["no_double_checks"] += validate_key(base, swaps, k)
            tables = pull_tables(base, swaps)
            arms = {}
            for arm, plain in sources.items():
                ciphertext = tuple(encode(base, tables, row) for row in plain)
                assert tuple(map(len, plain)) == LENGTHS
                for text, cipher in zip(plain, ciphertext):
                    physical_check(base, swaps, text, cipher, power_check=k == 0)
                    counters["messages"] += 1
                    counters["characters"] += len(text)
                    if k == 0:
                        counters["k0_power_characters"] += len(text)
                measures = observe(plain, ciphertext)
                assert measures == replay_observations(plain, ciphertext)
                counters["observation_replays"] += 1
                rejoin, inside, outside = measures
                if arm == "copy":
                    copy_relabeling(ciphertext)
                    assert inside[0] == 0 and inside[1][0] == inside[1][1]
                    assert inside[2][0] == inside[2][1]
                    counters["copies_relabelled"] += 1
                arms[arm] = {"rejoins": rejoin[0], "opportunities": rejoin[1],
                             "donor_gap": inside[0], "outside_gap": outside[0],
                             "donor_details": inside[1:], "outside_details": outside[1:]}
            opaque = f"{draw:02d}-{group}"
            row = {"id": opaque, "draw": draw, "arms": arms}
            if draw < N_TRAIN:
                paths["train"].append({**row, "k": k})
            else:
                paths["observations"].append(row)
                paths["answers"].append({"id": opaque, "k": k})
        assert len({rune for rune, _, _ in coords}) == len(coords) == 10
    for part, rows in paths.items():
        put(BULK / f"{part}.json", rows)
    receipt = {
        "utc": utc(),
        "seconds": time.perf_counter() - start,
        "public_book_sha256": digest(BOOK),
        "counters": counters,
        "partition_rows": {part: len(rows) for part, rows in paths.items()},
        "sha256": {part: digest(BULK / f"{part}.json") for part in paths},
    }
    put(RESULTS / "main_generation.json", receipt)
    print("Generated both arms and passed replay checks.")


def empirical_interval(scores):
    ordered = sorted(score for score in scores if score is not None)
    if len(ordered) != N_TRAIN:
        return None
    return ordered[1], ordered[30]


def calibrate():
    started = time.perf_counter()
    train = get(BULK / "train.json")
    holdout = get(BULK / "observations.json")
    intervals = {
        arm: {
            metric: [
                empirical_interval([row["arms"][arm][metric] for row in train if row["k"] == k])
                for k in SWAP_COUNTS
            ]
            for metric in METRICS
        }
        for arm in ARMS
    }
    predictions = {}
    for row in holdout:
        predicted = {}
        for arm in ARMS:
            predicted[arm] = {}
            for metric in METRICS:
                v = row["arms"][arm][metric]
                predicted[arm][metric] = [
                    k for k, band in enumerate(intervals[arm][metric])
                    if v is not None and band is not None and band[0] <= v <= band[1]
                ]
        predictions[row["id"]] = predicted
    sealed = {"utc": utc(), "intervals": intervals, "predictions": predictions,
              "input_sha256": {part: digest(BULK / f"{part}.json") for part in ("train", "observations")},
              "seconds": time.perf_counter() - started}
    target = RESULTS / "main_seal.json"
    put(target, sealed)
    print(f"Sealed {len(predictions)} prediction rows. SHA-256 {digest(target)}")


def metric_summary(rows, key, arm, metric, predictions):
    scores = [row["arms"][arm][metric] for row in rows]
    values = [value for value in scores if value is not None]
    accepted = [predictions[row["id"]][arm][metric] for row in rows]
    return {
        "observed": len(values),
        "min": min(values, default=None),
        "median": statistics.median(values) if values else None,
        "max": max(values, default=None),
        "mean": statistics.mean(values) if values else None,
        "true_covered": sum(key in counts for counts in accepted),
        "singleton_correct": sum(counts == [key] for counts in accepted),
        "empty": accepted.count([]),
    }


def compare_sets(rows, arm, predictions):
    frequencies = dict(same=0, overlap=0, disjoint=0, empty=0)
    for row in rows:
        a = set(predictions[row["id"]][arm]["rejoins"])
        b = set(predictions[row["id"]][arm]["donor_gap"])
        if not (a and b):
            frequencies["empty"] += 1
        elif a == b:
            frequencies["same"] += 1
        elif a & b:
            frequencies["overlap"] += 1
        else:
            frequencies["disjoint"] += 1
    return frequencies


def match_triplet(inferred, assignment):
    return all(prediction == [true] for prediction, true in zip(inferred, assignment))


def evaluate(expected_seal):
    start = time.perf_counter()
    sealed_path = RESULTS / "main_seal.json"
    assert digest(sealed_path) == expected_seal
    seal = get(sealed_path)
    for part, digest_expected in seal["input_sha256"].items():
        assert digest(BULK / f"{part}.json") == digest_expected
    generation = get(RESULTS / "main_generation.json")
    assert generation["sha256"]["answers"] == digest(BULK / "answers.json")
    holdout = get(BULK / "observations.json")
    answer_key = {row["id"]: row["k"] for row in get(BULK / "answers.json")}
    inferred = seal["predictions"]
    keyed = {(row["draw"], answer_key[row["id"]]): row for row in holdout}
    draws = range(N_TRAIN, N_DRAWS)
    classifiers = [(arm, metric) for arm in ARMS for metric in METRICS]
    triplet_predictions = {
        (arm, metric): [
            [[guess for guess in inferred[keyed[draw, k]["id"]][arm][metric] if guess in TRIPLET]
             for k in TRIPLET]
            for draw in draws
        ]
        for arm, metric in classifiers
    }
    score = {
        (arm, metric): sum(match_triplet(row, TRIPLET) for row in triplet_predictions[arm, metric])
        for arm, metric in classifiers
    }
    assignments = tuple(permutations(TRIPLET))
    rng = Random("W210/main/null")
    null_maxima = []
    for _ in range(NULL_TRIALS):
        shuffled = rng.choices(assignments, k=len(draws))
        null_maxima.append(max(
            sum(match_triplet(observed, shuffled_assignment)
                for observed, shuffled_assignment in zip(triplet_predictions[arm, metric], shuffled))
            for arm, metric in classifiers
        ))

    output = {"sealed_sha256": expected_seal, "utc": utc(),
              "max_null_histogram": {i: null_maxima.count(i) for i in sorted(set(null_maxima))},
              "arms": {}}
    for arm in ARMS:
        passed = {metric: score[arm, metric] >= 24 for metric in METRICS}
        output["arms"][arm] = {
            "triplet_successes": {metric: score[arm, metric] for metric in METRICS},
            "adjusted_tail": {
                metric: (1 + sum(null >= score[arm, metric] for null in null_maxima)) / (1 + NULL_TRIALS)
                for metric in METRICS
            },
            "both_powered_set_comparison": (
                compare_sets([keyed[draw, k] for draw in draws for k in TRIPLET], arm, inferred)
                if passed["rejoins"] and passed["donor_gap"] else None
            ),
            "all_opportunity_counts": {
                n: sum(row["arms"][arm]["opportunities"] == n for row in holdout)
                for n in sorted({row["arms"][arm]["opportunities"] for row in holdout})
            },
            "by_k": {
                k: {
                    metric: metric_summary(
                        [keyed[draw, k] for draw in draws], k, arm, metric, inferred
                    )
                    for metric in METRICS
                }
                for k in SWAP_COUNTS
            },
        }
    output["seconds"] = time.perf_counter() - start
    put(RESULTS / "main_results.json", output)
    print({arm: output["arms"][arm]["triplet_successes"] for arm in ARMS})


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
