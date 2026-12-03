"""Classify exact training-chart alternatives by their observable disagreement."""

import itertools
from collections import Counter
from time import perf_counter

import common as c
from grade import packed_profiles


def changed(a, b):
    return sum(x != y for pa, pb in zip(a, b) for x, y in zip(pa, pb))


def swap(chart):
    return tuple(x if x == 2 else 1 - x for x in chart)


def main():
    started, wall = c.utc(), perf_counter()
    all_census = c.load(c.receipt("limits", "audit"))["packets"]
    outcomes, records = {}, {}
    for cohort, packets in all_census.items():
        training = c.load(c.datafile(cohort, "training"))
        holdout = c.load(c.datafile(cohort, "holdout"))
        answers = c.load(c.datafile(cohort, "answers"))
        count, rows = Counter(), {}
        outcomes[cohort], records[cohort] = count, rows
        for key, packet in packets.items():
            train, test = training[key], holdout[key]["plant"]
            truth = answers[key]
            oracle = c.prior.canonical(truth["chart"])
            observed = set(itertools.chain.from_iterable(train))
            phase = truth["phase"]
            training_reference = packed_profiles(train, phase, oracle)
            testing_reference = packed_profiles(test, phase, oracle)
            rows[key] = {}
            for text in packet["charts"]:
                alt = tuple(map(int, text))
                if alt == oracle:
                    continue
                both = alt, swap(alt)
                label_changes = min(sum(chart[i] != oracle[i] for i in observed) for chart in both)
                train_changes = min(changed(packed_profiles(train, phase, chart), training_reference) for chart in both)
                test_changes = min(changed(packed_profiles(test, phase, chart), testing_reference) for chart in both)
                category = ("only_unseen_names" if label_changes == 0 else
                            "train_profiles_equal" if train_changes == 0 else "train_profiles_changed")
                row = {"category": category, "observed_labels_changed": label_changes,
                       "train_profiles_changed": train_changes, "holdout_profiles_changed": test_changes}
                rows[key][text] = row
                count[category] += 1
                count[f"{category}_holdout_differs"] += test_changes > 0
    c.save(c.receipt("audit", "chart_aliases"), {
        "started_utc": started, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "counts": {cohort: dict(value) for cohort, value in outcomes.items()}, "packets": records,
    })
    print({cohort: dict(value) for cohort, value in outcomes.items()}, flush=True)


if __name__ == "__main__":
    main()
