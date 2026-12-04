"""Independently verify frozen transfer rankings and the corpus-marker sensitivity."""
import argparse
from collections import Counter
import math
from itertools import permutations
from random import Random

from main import TRIPLET
from model import (
    BULK, RESULTS, digest, draw_base, draw_swaps, get, pull_tables, put, read_runes, utc,
)
from source_audit import read_coordinates
from transfer import (
    DOSES, KEYS, N_BASES, PHASES, RANK_ORDERS, episode, source_panels,
)

ORDERS = tuple(permutations(TRIPLET))


def make_corrections():
    runes = read_runes()
    name, text = runes[-1]
    assert name == "L" and text.endswith("THEEND")
    clean = [*runes[:-1], (name, text[:-6])]
    cases = []
    for draw in range(N_BASES * DOSES[-1]):
        original = read_coordinates(runes, "transfer", draw)
        amended = read_coordinates(clean, "transfer", draw)
        affected = [j for j, (a, b) in enumerate(zip(original, amended)) if a[2] != b[2]]
        if not affected:
            continue
        bank, index = divmod(draw, DOSES[-1])
        deltas = {}
        if any(j in (6, 7, 9) for j in affected):
            left = source_panels(runes, bank)[index]
            right = source_panels(clean, bank)[index]
            base = draw_base("transfer", bank)
            for k in TRIPLET:
                swaps, _ = draw_swaps(base, "transfer", bank, k)
                actions = pull_tables(base, swaps)
                a = episode(base, swaps, actions, left, True, Counter())
                b = episode(base, swaps, actions, right, True, Counter())
                deltas[k] = [change if limit > index else 0
                             for limit in DOSES for change in (y - x for x, y in zip(a, b))]
        cases.append({
            "bank": bank, "source_index": index, "affected_tracts": affected, "deltas": deltas,
            "marker_in_frozen": any(rune == 49 and start + len(sample) > len(text) - 6
                                    for rune, start, sample in original),
        })
    put(RESULTS / "transfer_source_deltas.json", {"utc": utc(), "source_cases": cases})
    print("Transfer source cases affected:", len(cases))


def expected_guesses(data):
    predictions = {}
    for i, key in enumerate(KEYS):
        target = RANK_ORDERS[key.endswith("gap_xor")]
        output = []
        for bank in range(N_BASES):
            scores = {group: data[bank, group][i] for group in range(len(TRIPLET))}
            group_order = sorted(scores, key=scores.__getitem__)
            a, b, c = (scores[group] for group in group_order)
            by_group = dict(zip(group_order, target))
            output.append([by_group[group] for group in scores] if a < b < c else None)
        predictions[key] = output
    return predictions


def verify():
    receipt = get(RESULTS / "transfer_results.json")
    seal_path = RESULTS / "transfer_seal.json"
    assert receipt["seal_sha256"] == digest(seal_path)
    seal = get(seal_path)
    input_path = BULK / "transfer_observations.json"
    assert seal["scores_sha256"] == digest(input_path)
    values = get(input_path)
    data = {(row["bank"], int(row["id"].split("-")[1])): row["values"] for row in values}
    labels = {(int(row["id"].split("-")[0]), int(row["id"].split("-")[1])): row["class"]
              for row in get(BULK / "transfer_answers.json")}
    true = []
    for bank in range(N_BASES):
        order = list(TRIPLET)
        Random(f"W210/transfer/order/{bank}").shuffle(order)
        assert [labels[bank, i] for i in range(len(TRIPLET))] == order
        true.append(order)

    before = expected_guesses(data)
    assert seal["predictions"] == before
    for key, guesses in before.items():
        assert receipt["triplets"][key] == sum(actual == pred for actual, pred in zip(true, guesses))
    compact = {
        key: [(i, ORDERS.index(tuple(pred))) for i, pred in enumerate(guesses) if pred is not None]
        for key, guesses in before.items()
    }
    rng = Random("W210/transfer/rank-null")
    maxima = Counter()
    for _ in range(1999):
        labels_draw = [math.floor(6 * rng.random()) for _ in range(N_BASES)]
        maximum = max(sum(labels_draw[i] == position for i, position in guesses)
                      for guesses in compact.values())
        maxima[str(maximum)] += 1
    assert receipt["label_null_max_histogram"] == maxima
    for key, score in receipt["triplets"].items():
        assert receipt["adjusted_tail"][key] == (
            1 + sum(n for largest, n in maxima.items() if int(largest) >= score)
        ) / 2000

    changed = 0
    cases = get(RESULTS / "transfer_source_deltas.json")["source_cases"]
    for row in cases:
        bank = row["bank"]
        for group in range(len(TRIPLET)):
            k = labels[bank, group]
            delta = row["deltas"].get(str(k))
            if delta is not None:
                changed += sum(value != 0 for value in delta)
                data[bank, group] = [a + b for a, b in zip(data[bank, group], delta)]
    after = expected_guesses(data)
    amended = {key: sum(a == b for a, b in zip(guesses, true)) for key, guesses in after.items()}
    revised = {key: [previous, amended[key]] for key, previous in receipt["triplets"].items()
               if previous != amended[key]}
    changed_decisions = sum((old >= 96) != (new >= 96) for old, new in revised.values())
    joint = {}
    for dose in DOSES:
        gap = f"{dose}/gap_xor"
        for phase in PHASES:
            hit = f"{dose}/{phase}/rejoins"
            if min(amended[gap], amended[hit]) >= 96:
                outcome = Counter()
                for a, b, target in zip(after[hit], after[gap], true):
                    kind = "abstained" if a is None or b is None else (
                        "different_orders" if a != b else ("both_correct" if a == target else "same_wrong")
                    )
                    outcome[kind] += 1
                joint[hit] = dict(outcome)
    put(RESULTS / "transfer_audit.json", {
        "utc": utc(), "rank_rules": len(KEYS), "matched_triplets": N_BASES,
        "null_replays": 1999, "source_draws_affected": len(cases), "source_scores_changed": changed,
        "changed_successes": revised, "changed_power_decisions": changed_decisions,
        "amended_joint_comparisons_changed": joint != receipt["powered_comparisons"],
    })
    print("Transfer source sensitivity changed triplet scores:", revised)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("sources", "verify"))
    args = parser.parse_args()
    if args.stage == "sources":
        make_corrections()
    else:
        verify()
