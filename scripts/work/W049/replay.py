"""Independently replay W049 using only the two compact run receipts."""

import json
from pathlib import Path
from time import perf_counter


RESULTS = Path(__file__).resolve().parents[3] / "results/work/W049"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def read_json(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


def frame(classes, phase):
    triplet_count = (len(classes) - phase) // 3
    stop = phase + 3 * triplet_count
    return list(zip(range(phase, stop, 3), zip(
        classes[phase:stop:3], classes[phase + 1:stop:3], classes[phase + 2:stop:3]
    )))


def replay_split(traces, phase):
    result = {"phase": phase, "class_violations": 0, "recurrence_violations": 0,
              "link_count": 0, "bodies": []}
    for classes in traces:
        triplets = frame(classes, phase)
        imperfect = []
        invalid = []
        for start, triple in triplets:
            low, middle, high = sorted(triple)
            if low == high:
                invalid.append(start)
            elif middle == low or middle == high:
                imperfect.append((start, middle, 3 - low - high))
        links = [
            [before, after, missing, doubled]
            for (before, _, missing), (after, doubled, _) in zip(imperfect, imperfect[1:])
        ]
        result["class_violations"] += len(invalid)
        result["recurrence_violations"] += len([link for link in links if link[2] != link[3]])
        result["link_count"] += len(links)
        result["bodies"].append({"triplets": len(triplets), "invalid": invalid, "links": links})
    return result


def replay_scores(traces, receipt):
    winner = None
    best_cost = float("inf")
    assert len(receipt["training"]) == 3
    for phase, scored in enumerate(receipt["training"]):
        replayed = replay_split(traces[:6], phase)
        assert replayed == scored, ("training", phase)
        cost = replayed["class_violations"] + replayed["recurrence_violations"]
        if cost < best_cost:
            winner, best_cost = phase, cost
    holdout = replay_split(traces[6:], winner)
    assert holdout == receipt["holdout"], ("holdout", winner)
    passed = (
        holdout["class_violations"] == holdout["recurrence_violations"] == 0
        and holdout["link_count"] >= 8
    )
    assert passed == receipt["passed"], "holdout decision"
    return winner, passed


def recover_classes(arm, groups):
    assert tuple(map(len, arm["bodies"])) == LENGTHS
    traces = []
    for body in arm["bodies"]:
        assert all(left != right for left, right in zip(body, body[1:])), "adjacent label repeat"
        traces.append([next(c for c, group in enumerate(groups) if label in group) for label in body])
    assert traces == arm["classes"], "emitted labels do not replay the entire trace"
    return traces


def audit_matching(plant, null, phase):
    complete_triplets = imperfect_triplets = changed_imperfect_triplets = 0
    for planted, shuffled in zip(plant, null):
        plant_frame = frame(planted, phase)
        null_frame = frame(shuffled, phase)
        assert len(plant_frame) == len(null_frame)
        stop = phase + 3 * len(plant_frame)
        assert planted[:phase] == shuffled[:phase] and planted[stop:] == shuffled[stop:]
        for (start, a), (null_start, b) in zip(plant_frame, null_frame):
            complete_triplets += 1
            coincidences = [(0, 1), (0, 2), (1, 2)]
            repeats = [a[i] == a[j] for i, j in coincidences]
            assert start == null_start and repeats == [b[i] == b[j] for i, j in coincidences]
            if any(repeats):
                assert sum(repeats) == 1, ("invalid plant", start, a)
                imperfect_triplets += 1
                changed_imperfect_triplets += a != b
            else:
                assert a == b, ("perfect triplet changed", start, a, b)
    return {
        "complete_triplets": complete_triplets,
        "imperfect_triplets": imperfect_triplets,
        "changed_imperfect_triplets": changed_imperfect_triplets,
    }


def audit_case(pair, receipt, index):
    assert pair["index"] == receipt["index"] == index
    assert pair["seed"] == {
        "plant_trace": 4900100 + index, "plant_labels": 4900200 + index,
        "null_trace": 4900300 + index, "null_labels": 4900400 + index,
    }
    chart = pair["chart"]
    assert len(chart) == 83
    groups = [set(i for i, entry in enumerate(chart) if entry == c) for c in range(3)]
    assert tuple(map(len, groups)) == (28, 28, 27)
    phase = pair["phase"]
    assert phase in (0, 1, 2)
    traces = {arm: recover_classes(pair[arm], groups) for arm in ("plant", "null")}
    matching = audit_matching(traces["plant"], traces["null"], phase)
    full_plant = replay_split(traces["plant"], phase)
    assert full_plant["class_violations"] == full_plant["recurrence_violations"] == 0
    full_null = replay_split(traces["null"], phase)
    assert full_null["class_violations"] == 0
    assert full_null["link_count"] == full_plant["link_count"]
    case = {"index": index, "generating_phase": phase, **matching}
    for arm in ("plant", "null"):
        selected, passed = replay_scores(traces[arm], receipt[arm])
        holdout = receipt[arm]["holdout"]
        true_holdout = replay_split(traces[arm][6:], phase)
        case[arm] = {
            "selected_phase": selected,
            "training_costs": [score["class_violations"] + score["recurrence_violations"]
                               for score in receipt[arm]["training"]],
            "holdout_class_violations": holdout["class_violations"],
            "holdout_recurrence_violations": holdout["recurrence_violations"],
            "holdout_links": holdout["link_count"],
            "true_phase_holdout_links": true_holdout["link_count"],
            "true_phase_holdout_recurrence_violations": true_holdout["recurrence_violations"],
            "passed": passed,
        }
    case["plant_true_phase_full_links"] = full_plant["link_count"]
    case["plant_links_over_perfect_triplets"] = sum(
        after - before > 3 for body in full_plant["bodies"] for before, after, _, _ in body["links"]
    )
    return case


def main():
    start = perf_counter()
    pairs, scores = read_json("packets.json"), read_json("scores.json")
    assert len(pairs) == len(scores) == 8
    cases = [audit_case(pair, score, i) for i, (pair, score) in enumerate(zip(pairs, scores))]
    plant_passes = sum(case["plant"]["passed"] for case in cases)
    null_passes = sum(case["null"]["passed"] for case in cases)
    plants_with_coverage = sum(case["plant"]["true_phase_holdout_links"] >= 8 for case in cases)
    if null_passes > 1 or plants_with_coverage < 7:
        verdict = "UNCLEAR"
    else:
        verdict = "SIGNAL" if plant_passes >= 7 else "NOTHING"
    summary = {
        "plant_passes": plant_passes,
        "null_passes": null_passes,
        "plants_with_coverage": plants_with_coverage,
        "verdict": verdict,
        "replayed_class_cells": len(cases) * 2 * sum(LENGTHS),
        "replayed_training_phases": len(cases) * 2 * 3,
        "replayed_selected_holdouts": len(cases) * 2,
        "cases": cases,
    }
    (RESULTS / "replay.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Replayed {summary['replayed_class_cells']} class cells in {perf_counter() - start:.6f} seconds")
    print(f"{verdict}: plants {plant_passes}/8, nulls {null_passes}/8")


if __name__ == "__main__":
    main()
