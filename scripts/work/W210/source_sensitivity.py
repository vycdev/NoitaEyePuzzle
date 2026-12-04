"""Recompute the few dose episodes affected by the printed end marker."""
import argparse
from collections import Counter

from audit import order_statistic
from dose import DOSES, KEYS, SPLIT, build_matching, build_panels, episode
from main import TRIPLET
from model import (
    BULK, RESULTS, SWAP_COUNTS, draw_base, draw_swaps, get, pull_tables, put,
    read_runes, utc,
)
from rank_control import ORDERS, strict_order


def changes():
    runes = read_runes()
    name, text = runes[-1]
    assert name == "L" and text.endswith("THEEND")
    clean = [*runes[:-1], (name, text[:-6])]
    flagged = get(RESULTS / "source_audit.json")["panels"]["dose"]["changes"]
    replacements = []
    for case in flagged:
        bank, index = divmod(case["source_draw"], DOSES[-1])
        orig = build_panels(runes, bank)[index]
        corrected = build_panels(clean, bank)[index]
        base = draw_base("dose", bank)
        deltas = {}
        for k in SWAP_COUNTS:
            swaps, _ = draw_swaps(base, "dose", bank, k)
            tables = pull_tables(base, swaps)
            a = episode(base, swaps, tables, orig, True, Counter())
            b = episode(base, swaps, tables, corrected, True, Counter())
            increments = [fixed - value for value, fixed in zip(a, b)]
            deltas[k] = [change if limit > index else 0 for limit in DOSES for change in increments]
        replacements.append({"bank": bank, "index": index, "deltas": deltas})
    target = RESULTS / "source_dose_deltas.json"
    put(target, {"utc": utc(), "replacements": replacements})
    print("Nonzero metric changes:", sum(bool(x) for row in replacements
                                        for delta in row["deltas"].values() for x in delta))


def classify(train, holdout, keyed_ids):
    intervals = []
    for i in range(len(KEYS)):
        intervals.append([
            [order_statistic([row["values"][i] for row in train if row["k"] == k], rank)
             for rank in (7, 122)]
            for k in SWAP_COUNTS
        ])
    predictions = {
        row["id"]: [
            sum(1 << k for k, (low, high) in enumerate(bands) if low <= value <= high)
            for value, bands in zip(row["values"], intervals)
        ]
        for row in holdout
    }
    matching, _ = build_matching(keyed_ids, predictions)
    scores = {
        f"{mode}/{key}": sum(TRIPLET in allowable for allowable in candidates.values())
        for (mode, key), candidates in matching.items()
    }
    return intervals, predictions, scores


def rank_triplets(train, holdout, keyed_ids):
    reference = {(row["draw"], row["k"]): row["values"] for row in train}
    tests = {row["id"]: row["values"] for row in holdout}
    chosen, results = {}, {}
    for i, key in enumerate(KEYS):
        profiles = Counter(
            strict_order([reference[draw, k][i] for k in TRIPLET]) for draw in range(SPLIT)
        )
        best = min(ORDERS, key=lambda permutation: (
            -profiles[tuple(TRIPLET.index(k) for k in permutation)], permutation
        ))
        target = tuple(TRIPLET.index(k) for k in best)
        chosen[key] = best
        results[key] = sum(strict_order([tests[row][i] for row in group]) == target for group in keyed_ids)
    return chosen, results


def judge():
    corrections = get(RESULTS / "source_dose_deltas.json")["replacements"]
    train = get(BULK / "dose_train.json")
    holdout = get(BULK / "dose_observations.json")
    answers = {row["id"]: row["k"] for row in get(BULK / "dose_answers.json")}
    keyed = {(row["draw"], answers[row["id"]]): row["id"] for row in holdout}
    bank_order = sorted({row["draw"] for row in holdout})
    assert bank_order == list(range(SPLIT, 2 * SPLIT))
    ids = [[keyed[draw, k] for k in TRIPLET] for draw in bank_order]
    old = classify(train, holdout, ids)
    old_rank = rank_triplets(train, holdout, ids)
    original_seal = get(RESULTS / "dose_seal.json")
    outcome = get(RESULTS / "dose_results.json")
    assert old[0] == original_seal["intervals"] and old[1] == original_seal["predictions"]
    assert old[2] == outcome["triplet_successes"]
    rank_seal = get(RESULTS / "rank_seal.json")
    rank_outcome = get(RESULTS / "rank_results.json")
    for key in KEYS:
        assert list(old_rank[0][key]) == rank_seal["settings"][key]["selected_order"]
        assert old_rank[1][key] == rank_outcome["by_score"][key]["correct"]
    shifts = {row["bank"]: row["deltas"] for row in corrections}
    amended = Counter()
    for row in train + holdout:
        if row["draw"] not in shifts:
            continue
        k = row["k"] if "k" in row else answers[row["id"]]
        delta = shifts[row["draw"]][str(k)]
        amended["changed_scores"] += sum(bool(x) for x in delta)
        row["values"] = [old + value for old, value in zip(row["values"], delta)]
    new = classify(train, holdout, ids)
    new_rank = rank_triplets(train, holdout, ids)
    amended["changed_interval_endpoints"] = sum(
        a != b for old_bands, new_bands in zip(old[0], new[0])
        for old_band, new_band in zip(old_bands, new_bands)
        for a, b in zip(old_band, new_band)
    )
    amended["changed_prediction_sets"] = sum(
        x != y for key in old[1] for x, y in zip(old[1][key], new[1][key])
    )
    amended["changed_power_decisions"] = sum(
        (old[2][key] >= 96) != (new[2][key] >= 96) for key in old[2]
    )
    amended["changed_rank_orders"] = sum(old_rank[0][key] != new_rank[0][key] for key in KEYS)
    amended["changed_rank_power_decisions"] = sum(
        (old_rank[1][key] >= 96) != (new_rank[1][key] >= 96) for key in KEYS
    )
    outcome = {
        "utc": utc(),
        "counts": dict(amended),
        "changed_successes": {
            key: [old[2][key], score] for key, score in new[2].items() if old[2][key] != score
        },
        "changed_rank_successes": {
            key: [old_rank[1][key], score] for key, score in new_rank[1].items() if old_rank[1][key] != score
        },
    }
    put(RESULTS / "source_sensitivity.json", outcome)
    print(outcome)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("changes", "judge"))
    if parser.parse_args().stage == "changes":
        changes()
    else:
        judge()
