"""Screen the same ordered names at the four later published forks."""

import argparse
import random
from collections import Counter
from time import perf_counter

from scripts.work.W143 import plants, replay, run, screen


STARTS = (3, 6, 10, 21, 25)
SEPARATION = 22
SUFFIX_START = 25
CONTROL_SEED = 202612031432
SUFFIX_SEED = 202612031433
SUFFIX_DRAWS = 399
PROPOSAL_CAP = 128
CONTROLS = screen.RESULTS / "fork_controls.json"
SEALED = screen.RESULTS / "fork_predictions.json"
REPORT = screen.RESULTS / "fork_sweep.json"


def prepare(bodies):
    return {str(start): screen.prepare_menu(bodies, start, start + SEPARATION) for start in STARTS}


def grade(bodies, pairs, prepared):
    return {str(start): screen.grade_menu(bodies, pairs, prepared[str(start)], start, start + SEPARATION)
            for start in STARTS}


def verifier(bodies, prepared):
    checks = {str(start): replay.verifier(bodies, prepared[str(start)], start, start + SEPARATION)
              for start in STARTS}

    def verify(pairs, result):
        for start, verify_start in checks.items():
            verify_start(pairs, result[start])

    return verify


def maximum(menu, cap):
    return max(screen.max_score(arm, cap) for arm in menu.values())


def totals(menu, cap):
    return {start: screen.menu_totals(row, cap) for start, row in menu.items()}


def controls():
    clock = perf_counter()
    rng = random.Random(CONTROL_SEED)
    receipts = []
    for start in STARTS[1:]:
        end = start + SEPARATION
        for index, pair in enumerate(screen.PAIRS):
            chart = plants.chart_draw(rng)
            original, text = plants.positive(pair, chart, rng, subject_start=start, confirmer_start=end)
            replacement, unrelated_text = plants.unrelated(original, text, chart, rng, confirmer_start=end)
            switched, changed_chart = plants.switched(original, chart, rng, confirmer_start=end)
            arms = (
                ("positive", original, text, None),
                ("unrelated", replacement, unrelated_text, None),
                ("chart_switch", switched, text, changed_chart),
            )
            result = {"subject_start": start, "confirmer_start": end, "pair": index + 1}
            for name, bodies, actual, alternate in arms:
                physical = plants.audited_bodies(bodies, actual, chart, alternate, confirmer_start=end)
                prepared = prepare(bodies)
                menu = grade(bodies, screen.PAIRS, prepared)
                verifier(physical, prepared)(screen.PAIRS, menu)
                result[name] = {
                    "nominated_score": menu[str(start)]["3"][index]["score"],
                    "whole_menu_maximum": maximum(menu, 3),
                }
            receipts.append(result)
    passed = all(
        result["positive"]["nominated_score"] >= 2
        and result["unrelated"]["whole_menu_maximum"] < 2
        and result["chart_switch"]["whole_menu_maximum"] < 2
        for result in receipts
    )
    screen.write_json(CONTROLS, {
        "seed": CONTROL_SEED, "passed": passed, "cases": receipts,
        "audited_body_cells": len(receipts) * 3 * sum(screen.LENGTHS), "seconds": perf_counter() - clock,
    })
    print(f"Later-fork controls passed: {passed}")
    assert passed


def seal_eye():
    assert screen.read_json(CONTROLS)["passed"]
    bodies = screen.eye_bodies()
    seal = prepare(bodies)
    assert seal[str(screen.SUBJECT)] == screen.read_json(run.SEALED)
    print("Sealed", screen.write_json(SEALED, seal))


def suffix_shuffle(bodies, rng):
    result = []
    max_used = 0
    for body in bodies:
        kept = body[:SUFFIX_START]
        original = body[SUFFIX_START:]
        for attempt in range(1, PROPOSAL_CAP + 1):
            suffix = list(original)
            rng.shuffle(suffix)
            if suffix[0] != kept[-1] and all(x != y for x, y in zip(suffix, suffix[1:])):
                result.append(kept + tuple(suffix))
                max_used = max(max_used, attempt)
                break
        else:
            return None, PROPOSAL_CAP
    return tuple(result), max_used


def suffix_null(bodies, histograms, reference_forks, rng):
    candidate, used = suffix_shuffle(bodies, rng)
    if candidate is None:
        return None, used
    physical = []
    for index, record in enumerate(candidate):
        raw = (index,) + record
        restored = replay.physical_trigrams(plants.materialize_rows(raw))[1:]
        assert restored == record
        assert record[:SUFFIX_START] == bodies[index][:SUFFIX_START]
        assert Counter(restored) == histograms[index]
        assert not any(left == right for left, right in zip(restored, restored[1:]))
        physical.append(restored)
    assert screen.verify_openings(physical) == reference_forks
    return tuple(physical), used


def observed_totals(menu):
    return {str(cap): totals(menu, cap) for cap in screen.CAPS}


def collect_score(scores, result):
    for key in scores:
        scores[key][maximum(result, int(key))] += 1


def tails(scores, observed, draws):
    return {
        key: {
            "histogram": dict(histogram),
            "inclusive_tail_count": sum(count for score, count in histogram.items() if score >= observed[key]),
            "p": (1 + sum(count for score, count in histogram.items() if score >= observed[key])) / (draws + 1)
            if sum(histogram.values()) == draws else None,
        }
        for key, histogram in scores.items()
    }


def grade_eye():
    clock = perf_counter()
    assert screen.read_json(CONTROLS)["passed"]
    bodies = screen.eye_bodies()
    independent = replay.physical_eye()
    assert independent == bodies
    prepared = screen.read_json(SEALED)
    independent_verify = verifier(independent, prepared)
    observed_menu = grade(bodies, screen.PAIRS, prepared)
    independent_verify(screen.PAIRS, observed_menu)
    observed = {str(cap): maximum(observed_menu, cap) for cap in screen.CAPS}
    permutation_scores = {key: Counter() for key in observed}
    for pairs in screen.null_pairs():
        result = grade(bodies, pairs, prepared)
        independent_verify(pairs, result)
        collect_score(permutation_scores, result)
    permutation_tails = tails(permutation_scores, observed, screen.DRAWS)

    shuffle_scores = {key: Counter() for key in observed}
    rng = random.Random(SUFFIX_SEED)
    histograms = [Counter(body) for body in independent]
    reference_forks = screen.verify_openings(independent)
    highest_proposal_count = 0
    valid_draws = 0
    for _ in range(SUFFIX_DRAWS):
        physical, used = suffix_null(bodies, histograms, reference_forks, rng)
        highest_proposal_count = max(highest_proposal_count, used)
        if physical is None:
            break
        null_prepared = prepare(physical)
        result = grade(physical, screen.PAIRS, null_prepared)
        verifier(physical, null_prepared)(screen.PAIRS, result)
        collect_score(shuffle_scores, result)
        valid_draws += 1
    shuffle_tails = tails(shuffle_scores, observed, SUFFIX_DRAWS)

    later_max = max(screen.max_score(observed_menu[str(start)], 3) for start in STARTS[1:])
    later_joint = sum(totals(observed_menu, 3)[str(start)]["joint_with_training"] for start in STARTS[1:])
    if valid_draws != SUFFIX_DRAWS:
        verdict = "UNCLEAR"
    elif later_max >= 2 and max(permutation_tails["3"]["p"], shuffle_tails["3"]["p"]) <= 0.05:
        verdict = "SIGNAL"
    elif later_joint:
        verdict = "UNCLEAR"
    else:
        verdict = "NOTHING"
    report = {
        "verdict": verdict,
        "predictions_sha256": screen.file_hash(SEALED),
        "menu_subject_starts": STARTS,
        "separation": SEPARATION,
        "training_legal_pairs": {
            start: {cap: sum(case["training"]["chart"] is not None for case in arm)
                    for cap, arm in row.items()}
            for start, row in prepared.items()
        },
        "observed_maximums": observed,
        "observed_counts": observed_totals(observed_menu),
        "observed_menu": observed_menu,
        "permutation_null": {"draws": screen.DRAWS, "seed": screen.SEED, "tails": permutation_tails},
        "suffix_null": {"completed_draws": valid_draws, "draw_cap": SUFFIX_DRAWS, "seed": SUFFIX_SEED,
                        "highest_proposal_count": highest_proposal_count, "tails": shuffle_tails},
        "seconds": perf_counter() - clock,
    }
    screen.write_json(REPORT, report)
    print(f"Later-fork {verdict}: score {later_max}, {later_joint} legal held-out cases, "
          f"{valid_draws} suffix draws, {report['seconds']:.3f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "seal-eye", "grade-eye"))
    stage = parser.parse_args().stage
    {"controls": controls, "seal-eye": seal_eye, "grade-eye": grade_eye}[stage]()


if __name__ == "__main__":
    main()
