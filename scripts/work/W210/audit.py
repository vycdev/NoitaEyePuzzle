"""Audit sealed intervals, class maps and test statistics from compact receipts."""
import argparse
from collections import Counter
from itertools import permutations
import math
from random import Random

from model import BULK, RESULTS, digest, get, put, utc

TRIPLET = (1, 3, 4)
LABEL_ORDERS = tuple(permutations(TRIPLET))
METRICS = ("rejoins", "donor_gap", "outside_gap")


def order_statistic(scores, rank):
    for score, count in sorted(Counter(scores).items()):
        rank -= count
        if rank <= 0:
            return score
    raise AssertionError("Training sample shorter than expected")


def read_stage(stage):
    prefix = "" if stage == "main" else f"{stage}_"
    inputs = {part: BULK / f"{prefix}{part}.json" for part in ("train", "observations", "answers")}
    generation = get(RESULTS / f"{stage}_generation.json")
    seal_path = RESULTS / f"{stage}_seal.json"
    seal = get(seal_path)
    outcome = get(RESULTS / f"{stage}_results.json")
    assert outcome["sealed_sha256"] == digest(seal_path)
    for part, file in inputs.items():
        assert generation["sha256"][part] == digest(file)
        if part in seal["input_sha256"]:
            assert seal["input_sha256"][part] == digest(file)
    data = {part: get(path) for part, path in inputs.items()}
    class_by_id = {row["id"]: row["k"] for row in data["answers"]}
    training = data["train"]
    testing = data["observations"]
    assert {row["id"] for row in testing} == class_by_id.keys()
    for row in training + testing:
        bank, group = map(int, row["id"].split("-"))
        assert row["draw"] == bank
        order = list(range(5))
        Random(f"W210/{stage}/order/{bank}").shuffle(order)
        calibrated_class = row.get("k", class_by_id.get(row["id"]))
        assert order[group] == calibrated_class
    return seal, outcome, training, testing, class_by_id


def remap_stage(stage, seal, outcome, training, testing):
    if stage == "main":
        names = [f"{arm}/{metric}" for arm in seal["intervals"] for metric in METRICS]

        def metric(row, name):
            arm, measure = name.split("/")
            return row["arms"][arm][measure]

        def band(name):
            arm, measure = name.split("/")
            return seal["intervals"][arm][measure]

        def predictions(row, name):
            arm, measure = name.split("/")
            return seal["predictions"][row["id"]][arm][measure]

        fold, ranks = 32, (2, 31)
    elif stage == "phase":
        names = list(seal["intervals"])

        def metric(row, name):
            return row["metrics"][name]

        def band(name):
            return seal["intervals"][name]

        def predictions(row, name):
            return seal["predictions"][row["id"]][name]

        fold, ranks = 64, (4, 61)
    else:
        names = seal["keys"]
        column = {name: index for index, name in enumerate(names)}

        def metric(row, name):
            return row["values"][column[name]]

        def band(name):
            return seal["intervals"][column[name]]

        def predictions(row, name):
            bits = seal["predictions"][row["id"]][column[name]]
            return [k for k in range(5) if bits & (1 << k)]

        fold, ranks = 128, (7, 122)
    sets = {}
    for name in names:
        bands = []
        for k in range(5):
            values = [metric(row, name) for row in training if row["k"] == k]
            assert len(values) == fold and all(score is not None for score in values)
            bands.append([order_statistic(values, rank) for rank in ranks])
        assert band(name) == bands
        sets[name] = {}
        for row in testing:
            score = metric(row, name)
            expected = [k for k, (low, high) in enumerate(bands) if low <= score <= high]
            assert expected == predictions(row, name)
            sets[name][row["id"]] = set(expected)
    return sets, fold


def equal_after_mapping(classes, guess, pooled):
    accepted = {k if not pooled or k == 1 else 34 for k in guess & set(TRIPLET)}
    want = classes if not pooled or classes == 1 else 34
    return accepted == {want}


def performance(stage, outcome, guesses, fold, class_by_id):
    keys = {(int(id.split("-")[0]), k): id for id, k in class_by_id.items()}
    patterns = {}
    scores = {}
    for name, sets in guesses.items():
        for pooled in ((False, True) if stage == "dose" else (False,)):
            per_draw = []
            true_total = 0
            for draw in range(fold, 2 * fold):
                decisions = [sets[keys[draw, k]] for k in TRIPLET]
                pass_orders = [
                    i for i, labels in enumerate(LABEL_ORDERS)
                    if all(equal_after_mapping(k, guess, pooled) for k, guess in zip(labels, decisions))
                ]
                if pass_orders:
                    per_draw.append((draw - fold, pass_orders))
                true_total += 0 in pass_orders
            patterns[name, pooled] = per_draw
            if stage == "main":
                arm, metric = name.split("/")
                observed = outcome["arms"][arm]["triplet_successes"][metric]
            elif stage == "phase":
                observed = outcome["triplet_successes"][name]
            else:
                mode = "pooled" if pooled else "full"
                observed = outcome["triplet_successes"][f"{mode}/{name}"]
            assert observed == true_total
            scores[name, pooled] = true_total

    rng = Random("W210/main/null" if stage == "main" else f"W210/{stage}/label-null")
    histogram = Counter()
    for _ in range(1999):
        labels = [math.floor(6 * rng.random()) for _ in range(fold)]
        maximum = max(sum(labels[draw] in pass_orders for draw, pass_orders in profiles)
                      for profiles in patterns.values())
        histogram[str(maximum)] += 1
    field = "max_null_histogram" if stage == "main" else "label_null_max_histogram"
    assert histogram == outcome[field]
    for (name, pooled), score in scores.items():
        adjusted = (1 + sum(n for largest, n in histogram.items() if int(largest) >= score)) / 2000
        if stage == "main":
            arm, metric = name.split("/")
            expected = outcome["arms"][arm]["adjusted_tail"][metric]
        elif stage == "phase":
            expected = outcome["label_adjusted_tails"][name]
        else:
            mode = "pooled" if pooled else "full"
            expected = outcome["adjusted_tail"][f"{mode}/{name}"]
        assert adjusted == expected
    return {"score_rules": len(scores), "shuffles": sum(histogram.values()),
            "max_nonzero_triplets": max(scores.values())}


def phase_audit(outcome, testing, class_by_id):
    keys = {(row["draw"], class_by_id[row["id"]]): row["metrics"] for row in testing}
    contrasts = {}
    for setting in outcome["phase_contrasts"]:
        metric, k = setting.split("/")
        contrasts[setting] = [
            keys[draw, int(k)][f"copy_original_flank/0/{metric}"]
            - keys[draw, int(k)][f"copy_original_flank/16/{metric}"]
            for draw in range(64, 128)
        ]
    rng = Random("W210/phase/phase-null")
    maxima = Counter()
    for _ in range(3999):
        keep = {i for i in range(64) if rng.random() >= .5}
        stats = [
            abs(2 * sum(delta[i] for i in keep) - sum(delta)) for delta in contrasts.values()
        ]
        maxima[str(max(stats))] += 1
    assert maxima == outcome["phase_null_max_histogram"]
    for setting, data in contrasts.items():
        summary = outcome["phase_contrasts"][setting]
        actual = sum(data)
        assert summary["mean_0_minus_16"] == actual / 64
        assert summary["adjusted_tail"] == (
            1 + sum(n for value, n in maxima.items() if int(value) >= abs(actual))
        ) / 4000
    return len(contrasts)


def rank_audit(dose_seal, training, testing, classes):
    rank_file = RESULTS / "rank_seal.json"
    seal = get(rank_file)
    findings = get(RESULTS / "rank_results.json")
    assert findings["sealed_sha256"] == digest(rank_file)
    assert seal["training_sha256"] == digest(BULK / "dose_train.json")
    trained = {(row["draw"], row["k"]): row["values"] for row in training}
    tested = {(row["draw"], classes[row["id"]]): row["values"] for row in testing}

    def increasing(row, order):
        left, middle, right = (row[TRIPLET.index(k)] for k in order)
        return left < middle < right

    accepted_positions = {}
    for i, key in enumerate(dose_seal["keys"]):
        reference = [[trained[d, k][i] for k in TRIPLET] for d in range(128)]
        choices = {order: sum(increasing(row, order) for row in reference) for order in LABEL_ORDERS}
        best_score = max(choices.values())
        best = next(order for order in LABEL_ORDERS if choices[order] == best_score)
        assert list(best) == seal["settings"][key]["selected_order"]
        assert best_score == seal["settings"][key]["training_correct"]
        alternatives = []
        testing_rows = [[tested[d, k][i] for k in TRIPLET] for d in range(128, 256)]
        for d, row in enumerate(testing_rows):
            for j, order in enumerate(LABEL_ORDERS):
                # Translate the selected ascending class order into sample IDs.
                sample_order = tuple(TRIPLET[order.index(k)] for k in best)
                if increasing(row, sample_order):
                    alternatives.append((d, j))
        assert findings["by_score"][key]["correct"] == sum(j == 0 for _, j in alternatives)
        assert findings["by_score"][key]["abstained_ties"] == 128 - len(alternatives)
        accepted_positions[key] = alternatives

    histogram = Counter()
    rng = Random("W210/dose/rank-null")
    for _ in range(1999):
        labels = [math.floor(6 * rng.random()) for _ in range(128)]
        maximum = max(sum(labels[d] == j for d, j in choices) for choices in accepted_positions.values())
        histogram[str(maximum)] += 1
    assert findings["max_null_histogram"] == histogram
    for outcome in findings["by_score"].values():
        assert outcome["adjusted_tail"] == (
            1 + sum(n for largest, n in histogram.items() if int(largest) >= outcome["correct"])
        ) / 2000
    return len(accepted_positions)


def main(stages):
    results = {}
    for stage in stages:
        seal, outcome, train, test, classes = read_stage(stage)
        guesses, fold = remap_stage(stage, seal, outcome, train, test)
        checks = performance(stage, outcome, guesses, fold, classes)
        checks["heldout_acceptance_sets"] = len(guesses) * len(test)
        if stage == "phase":
            checks["phase_contrasts"] = phase_audit(outcome, test, classes)
        if stage == "dose":
            checks["matched_rank_settings"] = rank_audit(seal, train, test, classes)
        results[stage] = checks
    put(RESULTS / ("dose_audit.json" if stages == ["dose"] else "main_phase_audit.json"),
        {"utc": utc(), "audits": results})
    print(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope", choices=("early", "dose"))
    args = parser.parse_args()
    main(["main", "phase"] if args.scope == "early" else ["dose"])
