"""Assess how much the matched triplet premise helps within-key comparisons."""
import argparse
from collections import Counter
from itertools import permutations
from random import Random

from dose import KEYS, SPLIT
from main import TRIPLET
from model import BULK, RESULTS, digest, get, put, utc

ORDERS = tuple(permutations(TRIPLET))


def strict_order(values):
    if len(set(values)) < len(values):
        return None
    return tuple(sorted(range(len(values)), key=values.__getitem__))


def select():
    path = BULK / "dose_train.json"
    train = get(path)
    group = {(row["draw"], row["k"]): row["values"] for row in train}
    settings = {}
    for i, key in enumerate(KEYS):
        winners = Counter()
        ties = 0
        for draw in range(SPLIT):
            order = strict_order([group[draw, k][i] for k in TRIPLET])
            if order is None:
                ties += 1
            else:
                winners[tuple(TRIPLET[j] for j in order)] += 1
        best = min(ORDERS, key=lambda permutation: (-winners[permutation], permutation))
        settings[key] = {"selected_order": best, "training_ties": ties,
                         "training_correct": winners[best]}
    target = RESULTS / "rank_seal.json"
    put(target, {"utc": utc(), "training_sha256": digest(path), "settings": settings})
    print(f"Sealed {len(settings)} rank settings. SHA-256 {digest(target)}")


def assignment(selected_order, observed_order):
    if observed_order is None:
        return None
    inferred = [None] * len(TRIPLET)
    for position, rank in zip(observed_order, selected_order):
        inferred[position] = rank
    return tuple(inferred)


def judge(checksum):
    training = BULK / "dose_train.json"
    answer_file = BULK / "dose_answers.json"
    observation_file = BULK / "dose_observations.json"
    seal_path = RESULTS / "rank_seal.json"
    generation = get(RESULTS / "dose_generation.json")
    assert generation["sha256"]["answers"] == digest(answer_file)
    assert generation["sha256"]["observations"] == digest(observation_file)
    assert checksum == digest(seal_path)
    seal = get(seal_path)
    assert seal["training_sha256"] == digest(training)
    answers = {row["id"]: row["k"] for row in get(answer_file)}
    observations = {(row["draw"], answers[row["id"]]): row["values"] for row in get(observation_file)}
    guesses = {}
    output = {}
    for i, key in enumerate(KEYS):
        order = seal["settings"][key]["selected_order"]
        assignments = [
            assignment(order, strict_order([observations[draw, k][i] for k in TRIPLET]))
            for draw in range(SPLIT, 2 * SPLIT)
        ]
        guesses[key] = [(d, prediction) for d, prediction in enumerate(assignments) if prediction]
        output[key] = {"correct": assignments.count(TRIPLET), "abstained_ties": assignments.count(None)}
    histogram = Counter()
    rng = Random("W210/dose/rank-null")
    for _ in range(1999):
        labels = rng.choices(ORDERS, k=SPLIT)
        maximum = max(sum(labels[d] == prediction for d, prediction in assignments)
                      for assignments in guesses.values())
        histogram[maximum] += 1
    for row in output.values():
        n = row["correct"]
        row["adjusted_tail"] = (1 + sum(count for threshold, count in histogram.items() if threshold >= n)) / 2000
    put(RESULTS / "rank_results.json", {
        "utc": utc(), "sealed_sha256": checksum, "by_score": output,
        "max_null_histogram": dict(histogram),
    })
    print("Maximum correct rank triplets:", max(row["correct"] for row in output.values()), "of", SPLIT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("select", "judge"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.stage == "select":
        select()
    else:
        judge(args.seal)
